"""Second probe: spiny mouse techniques, award numbers, ages, mixed sex, fulltext (live API)."""
from collections import Counter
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


sp = recs(q("specimen", "species", "spiny"))
print("spiny techniques:", Counter(r["Dataset"][0]["technique"] for r in sp))
sai = recs(q("specimen", "species", "saimiri"))
print("saimiri award numbers:", Counter(f["award_number"] for r in sai for f in r["Funders"]))
print("saimiri techniques:", Counter(r["Dataset"][0]["technique"] for r in sai))
ce = recs(q("specimen", "species", "crab-eating"))
print("crab-eating techniques:", Counter(r["Dataset"][0]["technique"] for r in ce))
hu = recs(q("specimen", "species", "human") | q("specimen", "species", "homo sapiens"))
print("human datasets:", len(hu))
print("human ageunits:", Counter(s.get("ageunit") for r in hu for s in r["Specimen"]))
print("human ages sample:", Counter(s.get("age") for r in hu for s in r["Specimen"]).most_common(12))
mixed = [r for r in hu if len({str(s.get("sex")).lower() for s in r["Specimen"]}) > 1]
print("human datasets with >1 sex:", len(mixed))
for words in ["cortex", "hippocampus", "hippocampus cortex"]:
    print(f"fulltext {words!r}:", len(q("fulltext", "text", words)))
