"""Submission-to-acceptance times from Crossref 'assertion' dates (Springer and Wiley deposit received/accepted).
Articles published 2025-01-01 .. 2026-09-30. Usage: python Tools/journal_speed_crossref.py"""
import json
import statistics as st
import sys
import urllib.parse
import urllib.request
from datetime import datetime

JOURNALS = {
    "Internet Technology Letters (Wiley)": "2476-1508",
    "Trans Emerging Telecomm Technologies (Wiley)": "2161-3915",
    "Int J Communication Systems (Wiley)": "1074-5351",
    "IET Wireless Sensor Systems (Wiley/IET)": "2043-6386",
    "Concurrency & Computation (Wiley)": "1532-0626",
    "Wireless Personal Communications (Springer)": "0929-6212",
    "J Ambient Intell Humaniz Comput (Springer)": "1868-5137",
    "Wireless Networks (Springer)": "1022-0038",
    "Mobile Networks and Applications (Springer)": "1383-469X",
    "Peer-to-Peer Netw Appl (Springer)": "1936-6442",
    "Int J Distributed Sensor Networks (SAGE)": "1550-1477",
    "Sādhanā (Springer)": "0973-7677",
    "Health and Technology (Springer)": "2190-7188",
    "J Medical Systems (Springer, check)": "0148-5598",
}
FORMATS = ["%d %B %Y", "%B %d, %Y", "%Y-%m-%d", "%d %b %Y", "%B %Y", "%d.%m.%Y"]


def parse(s):
    s = str(s).strip()
    for f in FORMATS:
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def fetch(issn):
    out, cursor = [], "*"
    for _ in range(4):
        q = urllib.parse.urlencode({"filter": "from-pub-date:2025-01-01,until-pub-date:2026-09-30,type:journal-article", "rows": 500,
                                    "select": "DOI,assertion,accepted,issued,title", "cursor": cursor, "mailto": "research@example.org"})
        with urllib.request.urlopen(f"https://api.crossref.org/journals/{issn}/works?{q}", timeout=90) as r:
            d = json.load(r)["message"]
        out += d["items"]
        cursor = d.get("next-cursor")
        if len(d["items"]) < 500:
            break
    return out


for name, issn in JOURNALS.items():
    try:
        items = fetch(issn)
    except Exception as e:
        print(name, "ERROR", str(e)[:80], flush=True)
        continue
    ra, rp = [], []
    for it in items:
        a = {x.get("name", "").lower(): parse(x.get("value", "")) for x in it.get("assertion", []) or []}
        rec, acc = a.get("received"), a.get("accepted")
        if rec and acc and acc >= rec:
            ra.append((acc - rec).days)
            fo = a.get("first_online") or a.get("published")
            if fo and fo >= acc:
                rp.append((fo - acc).days)
    med = st.median(ra) if ra else None
    iqr = (sorted(ra)[len(ra) // 4], sorted(ra)[(3 * len(ra)) // 4]) if ra else None
    print(f"{name:48} works {len(items):4} with dates {len(ra):4}  recv->acc median {med}  IQR {iqr}  acc->online median {st.median(rp) if rp else None}", flush=True)
