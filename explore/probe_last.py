"""Last probe: Gradinaru lab mouse datasets, female house-mouse exact count (live API)."""
import httpx

API = "https://api.brainimagelibrary.org"
c = httpx.Client(timeout=120)


def q(endpoint, field, value):
    r = c.get(f"{API}/query/{endpoint}", params={field: value})
    if r.status_code == 404:
        return set()
    r.raise_for_status()
    return set(r.json()["bildids"])


spiny = q("specimen", "species", "spiny")
house = q("specimen", "species", "mouse") - spiny
grad = q("contributors", "contributorname", "Gradinaru")
print("Gradinaru total:", len(grad), "| ∩ house mouse:", len(grad & house), "| ∩ spiny:", len(grad & spiny))

cand = sorted(q("specimen", "sex", "Female") & house)
keep = set()
for i in range(0, len(cand), 200):
    for r in c.post(f"{API}/retrieve", json={"bildids": cand[i:i + 200]}).json().get("retjson") or []:
        if any(str(s.get("sex", "")).strip().lower() == "female" for s in r["Specimen"]):
            keep.add(r["Assets"][0]["bildid"])
print("female house mouse, exact:", len(keep), "of", len(cand), "candidates")
