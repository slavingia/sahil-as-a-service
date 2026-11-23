#!/usr/bin/env python3
"""Scrape web search results from Brave's HTML endpoint with a plain UA.
usage: brave_search.py 'query' [n]
Rate limits after ~4-6 queries; prints NO PARSED RESULTS when blocked/empty."""
import sys, re, html, urllib.parse, urllib.request
q = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
req = urllib.request.Request("https://search.brave.com/search?q=" + urllib.parse.quote(q),
                             headers={"User-Agent": "Mozilla/5.0"})
try:
    page = urllib.request.urlopen(req, timeout=20).read().decode("utf8", "ignore")
except Exception as e:
    sys.exit(f"fetch failed: {e}")
hits = re.findall(r'<a href="(https?://[^"]+)"[^>]*>.*?<div class="title[^"]*"[^>]*>(.*?)</div>', page, re.S)
out = 0
for url, title in hits:
    if "brave.com" in url: continue
    print(html.unescape(re.sub("<[^>]+>", "", title)).strip(), "\n ", url); out += 1
    if out >= n: break
if not out: print("NO PARSED RESULTS (blocked, rate-limited, or markup changed)")
