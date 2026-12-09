"""Real submission-to-acceptance and acceptance-to-online times of candidate journals, from PubMed history dates
(received / accepted / pubmed entry) of articles published 2025-01-01 .. 2026-09-30. Uses NCBI E-utilities only.
Right-censoring: papers still in review are not yet published, which flatters all journals about equally.
Usage: python Tools/journal_speed.py"""
import csv
import statistics as st
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date

JOURNALS = {
    "J Med Syst (Springer)": ["0148-5598", "1573-689X"],
    "J Healthc Inform Res (Springer)": ["2509-4971", "2509-498X"],
    "Health Care Manag Sci (Springer)": ["1386-9620", "1572-9389"],
    "Comput Methods Programs Biomed (Elsevier)": ["0169-2607", "1872-7565"],
    "Int J Med Inform (Elsevier)": ["1386-5056", "1872-8243"],
    "J Biomed Inform (Elsevier)": ["1532-0464", "1532-0480"],
    "Artif Intell Med (Elsevier)": ["0933-3657", "1873-2860"],
    "Inform Health Soc Care (T&F)": ["1753-8157", "1753-8165"],
    "Methods Inf Med (Thieme)": ["0026-1270", "2511-705X"],
    "Healthc Inform Res (KOSMI)": ["2093-3681", "2093-369X"],
    "IEEE J Biomed Health Inform": ["2168-2194", "2168-2208"],
    "Healthc Technol Lett (Wiley/IET)": ["2053-3713"],
    "Health Informatics J (SAGE)": ["1460-4582", "1741-2811"],
    "Sensors (MDPI, paid)": ["1424-8220"],
}
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception:
            time.sleep(2 + attempt * 2)
    raise RuntimeError("request failed: " + url[:120])


def pmids(issns, retmax):
    term = "(" + " OR ".join(f'"{i}"[ISSN]' for i in issns) + ') AND ("2025/01/01"[dp] : "2026/09/30"[dp])'
    q = urllib.parse.urlencode({"db": "pubmed", "term": term, "retmax": retmax, "retmode": "xml", "sort": "pub date"})
    root = ET.fromstring(get(BASE + "esearch.fcgi?" + q))
    return [e.text for e in root.findall(".//Id")], int(root.findtext("Count"))


def history(ids):
    out = []
    for k in range(0, len(ids), 100):
        q = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids[k:k + 100]), "retmode": "xml"})
        root = ET.fromstring(get(BASE + "efetch.fcgi?" + q))
        for art in root.findall(".//PubmedArticle"):
            h = {}
            for d in art.findall(".//PubmedData/History/PubMedPubDate"):
                try:
                    h[d.get("PubStatus")] = date(int(d.findtext("Year")), int(d.findtext("Month")), int(d.findtext("Day")))
                except (TypeError, ValueError):
                    pass
            out.append(h)
        time.sleep(0.4)
    return out


rows = []
for name, issns in JOURNALS.items():
    ids, total = pmids(issns, 400)
    time.sleep(0.4)
    hs = history(ids) if ids else []
    ra = [(h["accepted"] - h["received"]).days for h in hs if "received" in h and "accepted" in h and h["accepted"] >= h["received"]]
    ap = [(h["pubmed"] - h["accepted"]).days for h in hs if "accepted" in h and "pubmed" in h and h["pubmed"] >= h["accepted"]]
    rp = [(h["pubmed"] - h["received"]).days for h in hs if "received" in h and "pubmed" in h and h["pubmed"] >= h["received"]]
    q = lambda v, p: sorted(v)[int(p * (len(v) - 1))] if v else None
    row = dict(journal=name, articles=total, with_dates=len(ra),
               median_recv_to_acc=st.median(ra) if ra else None, q25=q(ra, .25), q75=q(ra, .75),
               median_acc_to_online=st.median(ap) if ap else None,
               median_recv_to_online=st.median(rp) if rp else None)
    rows.append(row)
    print(row, flush=True)
with open("Docs/venues/journal_speed.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
