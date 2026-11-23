---
name: cli-web-research
description: Web research from the terminal with curl and small parsers — which search/fact endpoints actually work, how to detect silent blocks, rate limits. Use when browser tools are unavailable or overkill, or when you need to verify a claim from primary sources.
---

# CLI web research (no browser needed)

## When to use
- A browser tool is missing/broken, or you only need facts, not interaction.
- You must verify a claim (launch date, rename, spec wording, app-store numbers) before quoting it.
- A page blocks curl and you need a fallback.

## Steps
1. **Pick the endpoint by question type** (most reliable first):
   - Facts/dates/renames: Wikipedia API (no auth).
     `curl -s "https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=QUERY&format=json"`
     Intro text, batch titles with `%7C`: `...&prop=extracts&explaintext=1&exintro=1&titles=A%7CB&format=json`
   - App-store ground truth (name, seller, rating, rating count, release date):
     `curl -s "https://itunes.apple.com/search?term=QUERY&entity=software&limit=5&country=us"`; by id: `.../lookup?id=<id>`.
   - General web search: `python3 scripts/brave_search.py 'query'` (HTML scrape, plain UA). It rate-limits after ~4–6 queries and then prints `NO PARSED RESULTS`. Sleep 20–45 s between batches and interleave with direct fetches.
   - Social posts: `x.com` blocks curl. Use a mirror: `curl -sL -A Mozilla/5.0 https://api.fxtwitter.com/<user>/status/<id>` (text, media URLs). With only an id: `https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a`. Walk `in_reply_to_status_id_str` upward to reconstruct a thread.
   - Vendor API docs rendered by JS: look for a JSON twin (Apple: `developer.apple.com/tutorials/data/documentation/<framework>/<symbol>.json`, join every `{"type":"text"}` node). Android docs come back as big HTML: strip tags and slice around the symbol.
2. **Go to the primary source once you have a URL.** Fetch with a browser UA, strip tags, then window around a keyword:
   ```python
   t=re.sub('<script.*?</script>','',t,flags=re.S); t=re.sub('<style.*?</style>','',t,flags=re.S)
   txt=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t)))
   i=txt.find('keyword'); print(txt[i-300:i+1500])
   ```
   Article dates: `re.search(r'datePublished"?:"?([0-9T:-]+)',t)`.
3. **PDFs/specs**: `curl -o x.pdf URL && pdftotext -layout x.pdf - | grep -n "phrase"`; quote exact lines with page numbers. When a spec states a negative ("not required", "do not process"), that is usually the answer to "why can't X do Y" — grep for those words before theorizing.
4. **Blocked by a WAF (403 / tiny "Access Denied" page)**: fetch the archived original bytes: `https://web.archive.org/web/<YYYY>id_/<original-url>` (the `id_` suffix skips the archive UI), then `file x.pdf`. If this year's file is not archived, try last year's and say so.
5. **Standards, regulations, legal text**: use the official publisher's HTML, strip tags, regex to the section header, print ~4k chars, quote operative subsections verbatim, and state what the text does *not* settle. Never present remembered law as checked.
6. **Deliver** a sources file: facts table, exact quotes, URLs, and an UNVERIFIED list phrased as questions to ask. Commit it next to whatever consumed it.

## Pitfalls
- DuckDuckGo HTML/lite serves a JS/anomaly challenge to curl: HTTP 200, non-empty, zero results. Bing HTML has no result blocks either. Don't burn time parsing them.
- **Silent empty output is not an error.** Blocks return 200. Always `wc -c` the file and grep for a result marker (`result__a`, `snippet`) before concluding "no results".
- Navigation chrome repeats phrases on every page; search for a phrase only the body would contain, or your window lands in the menu.
- Sites return a ~5 KB "Page Not Found" with HTTP 200 — check before quoting.
- Reddit `search.json` 403s curl. Search-engine `site:reddit.com` queries give titles/URLs only: label them "found, not reviewed", publish no excerpts, and log queries + the limitation.
- Wikipedia can lag rules that changed; the authority's own page wins.
- Batch independent curls in parallel; serialize only the rate-limited search engine.

## Verify
- Every quoted claim has either two independent confirmations or is marked single-sourced/uncertain.
- Each fetched file was size-checked and contains the expected marker.
- The final answer lists what you did not check.
