"""GET-only id counts for candidate benchmark filters (live BIL API)."""
import sys
import httpx

API = "https://api.brainimagelibrary.org"
c = httpx.Client(timeout=120)


def q(endpoint, field, value):
    r = c.get(f"{API}/query/{endpoint}", params={field: value})
    if r.status_code == 404:
        return set()
    r.raise_for_status()
    return set(r.json()["bildids"])


CANDIDATES = [
    ("specimen", "species", "mouse"),
    ("specimen", "species", "spiny"),
    ("specimen", "species", "acomys"),
    ("specimen", "species", "cynomolgus"),
    ("specimen", "species", "crab-eating"),
    ("specimen", "species", "fascicularis"),
    ("specimen", "species", "squirrel monkey"),
    ("specimen", "species", "saimiri"),
    ("specimen", "species", "zebrafish"),
    ("specimen", "species", "ciona"),
    ("specimen", "species", "axolotl"),
    ("specimen", "species", "rat"),
    ("specimen", "species", "spider"),
    ("specimen", "species", "ant"),
    ("specimen", "ncbitaxonomy", "brain"),
    ("specimen", "sex", "Female"),
    ("specimen", "sex", "Male"),
    ("specimen", "sex", "Unknown"),
    ("dataset", "technique", "FISH"),
    ("dataset", "technique", "smFISH"),
    ("dataset", "technique", "MERFISH"),
    ("dataset", "technique", "Patch-seq"),
    ("dataset", "technique", "fMOST"),
    ("dataset", "technique", "light sheet"),
    ("dataset", "technique", "lightsheet"),
    ("dataset", "generalmodality", "spatial transcriptomics"),
    ("dataset", "generalmodality", "#N/A"),
    ("submission", "consortium", "ASAP"),
    ("submission", "consortium", "SSPsyGene"),
    ("submission", "consortium", "BICAN"),
    ("submission", "bildate", "2025"),
    ("specimen", "organname", "spinal"),
    ("specimen", "genotype", "Cre"),
    ("specimen", "ageunit", "Years"),
]
for ep, f, v in CANDIDATES:
    print(f"{ep:10} {f:16} {v!r:28} {len(q(ep, f, v)):6}", flush=True)
