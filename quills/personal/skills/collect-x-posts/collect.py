"""Plan a single recent search. Network access requires explicit opt-in."""
import argparse
import csv
import json
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from http.client import HTTPSConnection, HTTPException
from pathlib import Path
from urllib.parse import urlencode


def fetch(params):
    token = os.environ.get("X_BEARER_TOKEN")
    if not token:
        raise SystemExit("Set X_BEARER_TOKEN privately first. No request sent.")
    conn = HTTPSConnection("api.x.com", timeout=25)
    try:
        conn.request("GET", "/2/tweets/search/recent?" + urlencode(params),
                     headers={"Authorization": "Bearer " + token})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        return json.loads(response.read(8_000_000))
    finally:
        conn.close()


def convert(page):
    posts = page.get("data", [])
    meta = page["meta"]
    if page.get("errors") or not isinstance(posts, list) or meta["result_count"] != len(posts):
        raise ValueError("Incomplete response")
    rows, authors = {}, {}
    for post in posts:
        key, author = post["id"], post["author_id"]
        links = post.get("referenced_tweets", post.get("referenced_posts", []))
        parent = next((ref["id"] for ref in links if ref["type"] == "replied_to"), "")
        alias = authors.setdefault(author, f"speaker-{len(authors)+1}")
        text = post.get("note_tweet", post.get("note_post", {})).get("text") or post["text"]
        row = ["x", key, post["created_at"], alias, post["conversation_id"],
               parent, text, f"https://x.com/i/status/{key}", ""]
        if not all(row[:5]) or not text or not author or (key in rows and rows[key] != row):
            raise ValueError("Ambiguous or empty post")
        rows[key] = row
    return list(rows.values()), bool(meta.get("next_token"))


def money(value):
    try:
        n = Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("Give a dollar amount")
    if not n.is_finite() or not Decimal("0.000001") <= n <= 10000:
        raise argparse.ArgumentTypeError("Use a positive amount from 0.000001 to 10000")
    return n


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--query", required=True)
    parser.add_argument("--hours", type=int, default=24, help="Look back 1 to 167 hours")
    parser.add_argument("--posts", type=int, default=10, help="10 to 100")
    parser.add_argument("--usd-per-post", type=money, required=True)
    parser.add_argument("--budget-usd", type=money, required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args(argv)
    if not args.query.strip() or not 1 <= args.hours <= 167 or not 10 <= args.posts <= 100:
        parser.error("Supply a query, 1 to 167 hours and 10 to 100 posts")
    end = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(minutes=1)
    start = end - timedelta(hours=args.hours)
    estimate = args.usd_per_post * args.posts
    print(f"One recent search from {start} to {end}, up to {args.posts} posts.")
    print(f"Estimated maximum at your quoted rate: USD {estimate:f}.")
    if estimate > args.budget_usd:
        parser.error("Estimate exceeds budget. No request sent.")
    if not args.live:
        print("Plan only. No request sent.")
        return
    if not args.out or args.out.exists() or args.out.is_symlink() or not args.out.parent.is_dir():
        parser.error("Choose a new --out file in an existing private directory")
    params = {"query": args.query, "max_results": args.posts, "sort_order": "recency",
              "start_time": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "end_time": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "tweet.fields": "created_at,author_id,conversation_id,referenced_tweets,note_tweet"}
    rows, more = convert(fetch(params))
    if len(rows) > args.posts:
        raise ValueError("Unexpected page size")
    with open(args.out, "x", encoding="utf-8", newline="",
              opener=lambda path, flags: os.open(path, flags, 0o600)) as target:
        writer = csv.writer(target)
        writer.writerow("source,id,date,author,thread,parent,text,url,context".split(","))
        writer.writerows(rows)
    print(f"Sample: {len(rows)} unique posts. More pages signalled: {more}.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, HTTPException, LookupError, AttributeError, TypeError) as exc:
        # Never include the raw URL, response body or credentials in the failure message.
        status = type(exc).__name__
        if str(exc).startswith("HTTP ") and str(exc)[5:].isdigit():
            status = str(exc)
        raise SystemExit(f"Could not finish ({status}). Discard any partial file. Check usage before retrying.")
