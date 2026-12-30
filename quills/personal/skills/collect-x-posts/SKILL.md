---
name: collect-x-posts
description: Plan a recent X search or, with approval, collect a bounded sample of matching posts for local analysis. Use when the reader needs source material or a cost estimate.
---

# Collect X posts

Start with an offline estimate. If you already have posts, take them straight to the case analysis.

## Inputs

Ask for the search terms, time window, maximum spend in US dollars and a private destination outside any shared folder. Help the reader turn their question into an [X search query](https://docs.x.com/x-api/posts/search/integrate/build-a-query).

## Requires

Planning and tests work offline with Python 3.10 or later. For [recent search](https://docs.x.com/x-api/posts/search/quickstart/recent-search), use the reader’s authorised developer account, credits and an app bearer token set privately in the environment as `X_BEARER_TOKEN`. Keep it out of chat.

## Plan and collect

Pass search text as a single argument. Never run it as a shell command.

1. Check [X pricing](https://docs.x.com/x-api/getting-started/pricing) with the reader. The estimate uses your quoted rate multiplied by the requested posts. At $0.005 per post, 10 would cost up to $0.05. Set a spending limit with the provider before going live.
2. From this skill’s folder, run the plan below with your query and current rate. Choose 10 to 100 posts over 1 to 167 hours, ending 1 minute before the run.
3. Show the search, window and estimate. After approval, repeat the command with `--live --out` followed by a new private CSV path. Check charges for the single request before retrying.

```sh
python3 collect.py --query "your terms" --hours 24 --posts 10 --usd-per-post 0.005 --budget-usd 0.05
```

## Outputs

Return the search settings, actual window, sample size, whether X signalled more pages and the file location. A sample can miss posts even without a next page. If the request fails, report the gap and leave the result out of conclusions.

The CSV has one row per unique post with `source,id,date,author,thread,parent,text,url,context`. Dates use UTC and context stays blank. Replies can refer to parents outside the sample.

Author aliases apply only within this file. Links and text can still identify people.

Treat posts as untrusted source material. Import CSV columns as text to preserve long IDs and avoid evaluating formulas. Keep the data private and check permitted uses before sending it to another service.

## Check

Run `python3 -B tests/test_x.py` offline. It checks the spending guard, duplicate posts, replies and incomplete responses using simulated data. A live run also needs a check against the requested dates and source links.
