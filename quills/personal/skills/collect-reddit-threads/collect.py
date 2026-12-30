"""Plan a bounded thread sample. Network access requires explicit opt-in."""
import argparse
import csv
import json
import os
import re
import time
from datetime import datetime, timedelta, timezone
from http.client import HTTPSConnection, HTTPException
from pathlib import Path
from urllib.parse import urlencode


def fetch(path, params):
    token, agent = os.getenv("REDDIT_ACCESS_TOKEN"), os.getenv("REDDIT_USER_AGENT")
    if not token or not agent:
        raise SystemExit("Set REDDIT_ACCESS_TOKEN and REDDIT_USER_AGENT privately first. No request sent.")
    conn = HTTPSConnection("oauth.reddit.com", timeout=25)
    try:
        conn.request("GET", path + "?" + urlencode(dict(params, raw_json=1)),
                     headers={"Authorization": "Bearer " + token, "User-Agent": agent})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        return json.loads(response.read(8_000_000))
    finally:
        conn.close()


def children(listing):
    if listing["kind"] != "Listing" or not isinstance(listing["data"]["children"], list):
        raise ValueError("Expected a listing")
    return listing["data"]["children"]


def format_thread(page, thread, authors):
    opening, replies = page
    post = children(opening)[0]["data"]
    if post["name"] != thread:
        raise ValueError("Unexpected thread")
    rows, gaps = {}, 0

    def save(item, body, parent="", context=""):
        key, author = item["name"], item.get("author")
        alias = "" if not author or author == "[deleted]" else authors.setdefault(
            author, f"speaker-{len(authors)+1}")
        date = datetime.fromtimestamp(item["created_utc"], timezone.utc).isoformat()
        url = "https://www.reddit.com" + item["permalink"]
        row = ["reddit", key, date, alias, thread, parent, body, url, context]
        if not key or not body or (key in rows and rows[key] != row):
            raise ValueError("Ambiguous or empty item")
        rows[key] = row

    intro = (post["title"] + "\n" + post["selftext"]).strip()
    if post["selftext"] in ("[deleted]", "[removed]") or post.get("removed_by_category"):
        return [], 1
    save(post, intro)
    queue = list(reversed(children(replies)))
    while queue:
        block = queue.pop()
        if block["kind"] == "more":
            gaps += 1
            continue
        if block["kind"] != "t1":
            raise ValueError("Unknown comment type")
        comment = block["data"]
        if comment.get("replies"):
            queue.extend(reversed(children(comment["replies"])))
        if comment["body"] in ("[deleted]", "[removed]"):
            gaps += 1
            continue
        parent = comment["parent_id"]
        context = "Opening: " + intro
        if parent != thread:
            if parent not in rows:
                gaps += 1
            context += "\nParent: " + (rows[parent][6] if parent in rows else "[unavailable]")
        save(comment, comment["body"], parent, context)
    return list(rows.values()), gaps


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--community", required=True, help="Name without r/")
    parser.add_argument("--query", required=True)
    parser.add_argument("--hours", type=int, default=24, help="Thread age, 1 to 168 hours")
    parser.add_argument("--threads", type=int, default=3, help="1 to 10")
    parser.add_argument("--comments", type=int, default=25, help="Request 1 to 100 per thread")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9_]{2,21}", args.community) or not args.query.strip():
        parser.error("Supply one community name and a non-empty query")
    if not (1 <= args.hours <= 168 and 1 <= args.threads <= 10 and 1 <= args.comments <= 100):
        parser.error("Use 1 to 168 hours, 1 to 10 threads and 1 to 100 comments")
    end = datetime.now(timezone.utc).replace(microsecond=0)
    start = end - timedelta(hours=args.hours)
    print(f"Thread window: {start} to {end}. At most {1 + args.threads} requests.")
    if not args.live:
        print("Plan only. No request sent.")
        return
    if not args.out or args.out.exists() or args.out.is_symlink() or not args.out.parent.is_dir():
        parser.error("Choose a new --out file in an existing private directory")
    results = fetch(f"/r/{args.community}/search", {
        "q": args.query, "limit": args.threads, "restrict_sr": "true",
        "sort": "new", "type": "link", "t": "week"})
    posts = {}
    for hit in children(results)[:args.threads]:
        item = hit["data"]
        if not re.fullmatch("[a-z0-9]+", item["id"]) or hit["kind"] != "t3":
            raise ValueError("Unexpected search item")
        if start.timestamp() <= item["created_utc"] < end.timestamp():
            posts[item["id"]] = item["name"]
    rows, authors, gaps = [], {}, 0
    for key, thread in posts.items():
        time.sleep(1)
        page = fetch("/comments/" + key, {"limit": args.comments, "sort": "old"})
        batch, missing = format_thread(page, thread, authors)
        rows.extend(batch)
        gaps += missing
    with open(args.out, "x", encoding="utf-8", newline="",
              opener=lambda path, flags: os.open(path, flags, 0o600)) as target:
        writer = csv.writer(target)
        writer.writerow("source,id,date,author,thread,parent,text,url,context".split(","))
        writer.writerows(rows)
    print(f"Sample: {len(rows)} rows. Known gaps or omissions: {gaps}. Further gaps possible.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, HTTPException, LookupError, AttributeError, TypeError) as exc:
        status = type(exc).__name__
        if str(exc).startswith("HTTP ") and str(exc)[5:].isdigit():
            status = str(exc)
        raise SystemExit(f"Could not finish ({status}). Discard any partial file. Check access and limits.")
