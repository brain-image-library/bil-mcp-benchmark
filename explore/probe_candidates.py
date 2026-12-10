"""Rough answer sizes for the 20 proposed benchmark questions (live API).

Approximate: the final ground truth is computed by make_tasks.py.
"""
from collections import Counter
import re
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
    out = {}
    ids = sorted(ids)
    for i in range(0, len(ids), 200):
        for r in c.post(f"{API}/retrieve", json={"bildids": ids[i:i + 200]}).json().get("retjson") or []:
            out[r["Assets"][0]["bildid"]] = r
    return out


def sex_is(rs, value):
    return {i for i, r in rs.items() if any(str(s.get("sex", "")).strip().lower() == value for s in r["Specimen"])}


human = q("specimen", "species", "human") | q("specimen", "species", "homo sapiens")
marmoset = q("specimen", "species", "marmoset") | q("specimen", "species", "callithrix")
spiny = q("specimen", "species", "spiny")
mouse_sub = q("specimen", "species", "mouse")

sp = recs(spiny)
print("spiny bildate years:", Counter(r["Submission"]["bildate"][:4] for r in sp.values()))
print("spiny modality:", Counter(r["Dataset"][0]["generalmodality"] for r in sp.values()))
print("spiny contributors:", Counter(x["contributorname"] for r in sp.values() for x in r["Contributors"]).most_common(4))

merf = q("dataset", "technique", "MERFISH")
hm = recs(human & merf)
print("female human MERFISH:", len(sex_is(hm, "female")), "of", len(hm))

fm = q("specimen", "sex", "Female") & (mouse_sub - spiny)
print("female(substring) house mouse candidates:", len(fm))

print("SSPsyGene:", len(q("submission", "consortium", "SSPsyGene")))
print("award MH130981:", len(q("funders", "award_number", "MH130981")))
print("award title as written:", len(q("funders", "award_title", "Functionally guided adult whole brain cell atlas")),
      "| reordered 'human and NHP whole brain cell atlas':", len(q("funders", "award_title", "human and NHP whole brain cell atlas")))
zeng = q("contributors", "contributorname", "Zeng, Hongkui")
print("Zeng ∩ MERFISH:", len(zeng & merf), "| 'Hongkui Zeng' ∩ MERFISH:", len(q("contributors", "contributorname", "Hongkui Zeng") & merf))
rat = q("specimen", "species", "rat")
print("rat ∩ light sheet:", len(rat & q("dataset", "technique", "light sheet")), "| rat ∩ lightsheet:", len(rat & q("dataset", "technique", "lightsheet")))
print("fulltext hippocampus ∩ cortex:", len(q("fulltext", "text", "hippocampus") & q("fulltext", "text", "cortex")))
print("marmoset ∩ bildate 2025:", len(marmoset & q("submission", "bildate", "2025")))

hu = recs(human)
old = set()
for i, r in hu.items():
    for s in r["Specimen"]:
        unit = str(s.get("ageunit", "")).strip().lower()
        try:
            age = float(s.get("age"))
        except (TypeError, ValueError):
            continue
        if unit.startswith("year") and age >= 60:
            old.add(i)
print("human, any donor >= 60 years:", len(old))
