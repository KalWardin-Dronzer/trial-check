"""Fetch an abstract from PubMed, with a note if the paper has been retracted. Kept in a local cache, not in the repo."""
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CACHE = Path(__file__).parent.parent / "cache"
URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id="


def parse(xml):
    a = ET.fromstring(xml).find(".//PubmedArticle")
    if a is None:
        raise ValueError("no such PubMed record")
    parts = ["".join(e.itertext()) for e in a.findall(".//Abstract/AbstractText")]
    kinds = [t.text for t in a.findall(".//PublicationType")]
    return {"title": "".join(a.find(".//ArticleTitle").itertext()), "abstract": re.sub(r"\s+", " ", " ".join(parts)).strip(),
            "retracted": "Retracted Publication" in kinds or a.find(".//CommentsCorrections[@RefType='RetractionIn']") is not None}


def fetch(pmid):
    pmid = str(pmid)
    if not pmid.isdigit():
        raise ValueError("a PubMed ID is all digits")
    path = CACHE / f"{pmid}.json"
    if not path.exists():
        req = urllib.request.Request(URL + pmid, headers={"User-Agent": "Mozilla/5.0"})
        CACHE.mkdir(exist_ok=True)
        path.write_text(json.dumps(parse(urllib.request.urlopen(req, timeout=60).read())), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))
