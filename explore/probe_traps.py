"""Probe specific BIL traps for candidate benchmark questions (live API)."""
import httpx

API = "https://api.brainimagelibrary.org"
c = httpx.Client(timeout=120)


def q(endpoint, field, value):
    r = c.get(f"{API}/query/{endpoint}", params={field: value})
    if r.status_code == 404:
        return set()
    r.raise_for_status()
    return set(r.json()["bildids"])


def recs(ids):
    out = []
    ids = sorted(ids)
    for i in range(0, len(ids), 200):
        out += c.post(f"{API}/retrieve", json={"bildids": ids[i:i + 200]}).json().get("retjson") or []
    return out


spiny = q("specimen", "species", "spiny")
mouse = q("specimen", "species", "mouse")
for tech in ["MERFISH", "Patch-seq", "fMOST", "light sheet", "smFISH"]:
    t = q("dataset", "technique", tech)
    print(f"mouse∩{tech}: {len(mouse & t)}  of which spiny: {len(spiny & t)}")

print("contributor 'Zeng, Hongkui':", len(q("contributors", "contributorname", "Zeng, Hongkui")),
      "| 'Hongkui Zeng':", len(q("contributors", "contributorname", "Hongkui Zeng")))
for v in ["light sheet", "light-sheet", "lightsheet", "Light Sheet"]:
    print(f"technique {v!r}:", len(q("dataset", "technique", v)))
print("fulltext 'dentate gyrus':", len(q("fulltext", "text", "dentate gyrus")),
      "| title 'dentate gyrus':", len(q("dataset", "title", "dentate gyrus")),
      "| abstract 'dentate gyrus':", len(q("dataset", "abstract", "dentate gyrus")))
z = q("specimen", "species", "zebrafish")
print("zebrafish:", len(z), "| ncbitaxonomy 7955:", len(q("specimen", "ncbitaxonomy", "7955")),
      "| ncbitaxonomy 'brain':", len(q("specimen", "ncbitaxonomy", "brain")))
sai = recs(q("specimen", "species", "saimiri"))
print("saimiri funders:", {(f.get("awardnumber"), f.get("award_title") or f.get("awardtitle")) for r in sai for f in r["Funders"]})
print("saimiri funder keys:", list(sai[0]["Funders"][0]))
print("specimen keys:", list(sai[0]["Specimen"][0]))
