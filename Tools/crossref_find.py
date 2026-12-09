"""Looks up candidate references in Crossref and prints the top matches (title, first author, year, venue, DOI).
Usage: python crossref_find.py "query" ..."""
import json
import sys
import time
import urllib.parse
import urllib.request

for q in sys.argv[1:]:
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": q, "rows": 3, "select": "DOI,title,issued,container-title,author", "mailto": "research@example.org"})
    items = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                items = json.load(r)["message"]["items"]
            break
        except Exception as e:
            time.sleep(5 + 5 * attempt)
    time.sleep(2)
    if items is None:
        print("Q:", q, "ERROR"); continue
    print("Q:", q)
    for it in items:
        au = (it.get("author") or [{}])[0].get("family", "")
        print("  ", (it.get("title") or [""])[0][:90], "|", au, "|", (it.get("issued", {}).get("date-parts") or [[None]])[0][0], "|", (it.get("container-title") or [""])[0][:36], "|", it["DOI"])
