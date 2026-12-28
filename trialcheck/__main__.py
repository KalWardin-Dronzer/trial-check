import sys

from . import check, fetch

if len(sys.argv) != 3:
    sys.exit('python -m trialcheck PUBMED_ID "One sentence about the trial."')
sys.stdout.reconfigure(encoding="utf-8")
paper = fetch(sys.argv[1])
if paper["retracted"]:
    sys.exit(f"RETRACTED: {paper['title']}")
if not paper["abstract"]:
    sys.exit("PubMed has no abstract for this paper")
ok, why = check(sys.argv[2], paper["abstract"])
print(f"{'supported' if ok else 'NOT SUPPORTED'}: {why}\n{paper['title']}")
sys.exit(not ok)
