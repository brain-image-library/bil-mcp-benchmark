"""Compute the correct answers for questions.yaml from the live BIL API.

Independent of bil-mcp: plain GET/POST calls and explicit checks, so the answer key does not copy
the server's behaviour.

Writes:
    answers/<id>.json   the answer, plus every step that produced it (for tests and for curators)
    ANSWERS.md          the same, readable: method, counts at each step, what was excluded and why

Run:
    uv run python build_answers.py
"""

import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

import httpx
import yaml

API = "https://api.brainimagelibrary.org"
DOWNLOAD = "https://download.brainimagelibrary.org"
HERE = Path(__file__).parent
OUT = HERE / "answers"

client = httpx.Client(timeout=120)
_query_cache: dict[tuple, set[str]] = {}
_records: dict[str, dict] = {}


# ---------- BIL access ----------

def query(endpoint: str, field: str, value: str) -> set[str]:
    """GET /query/<endpoint>?<field>=<value> -> ids. BIL answers 'no hits' with 404 + JSON."""
    key = (endpoint, field, value)
    if key not in _query_cache:
        r = client.get(f"{API}/query/{endpoint}", params={field: value})
        if r.status_code == 404 and "no entry found" in r.text.lower():
            ids = set()
        else:
            r.raise_for_status()
            ids = set(r.json()["bildids"])
        _query_cache[key] = ids
    return _query_cache[key]


def url(endpoint: str, field: str, value: str) -> str:
    return f"{API}/query/{endpoint}?{urlencode({field: value})}"


def records(ids) -> dict[str, dict]:
    """POST /retrieve in batches of 200; cached across questions."""
    missing = sorted(set(ids) - set(_records))
    for i in range(0, len(missing), 200):
        data = client.post(f"{API}/retrieve", json={"bildids": missing[i:i + 200]}).json()
        for rec in data.get("retjson") or []:
            _records[rec["Assets"][0]["bildid"]] = rec
    return {i: _records[i] for i in ids if i in _records}


def norm(v) -> str:
    return str(v or "").strip().lower()


# ---------- criteria ----------

def candidates(crit: dict, species_sets: dict, steps: list) -> set[str]:
    """Step 1: one GET (or a union of GETs) per criterion, then intersect."""
    sets = []
    for key, val in crit.items():
        if key == "species":
            strings = species_sets[val]
            ids = set()
            for s in strings:
                got = query("specimen", "species", s)
                steps.append(f"GET {url('specimen', 'species', s)} -> {len(got)}")
                ids |= got
            if not strings:
                steps.append(f"species set '{val}' holds no BIL species string -> 0 (no query sent)")
            sets.append(ids)
        elif key in ("sex", "sex_all"):
            got = query("specimen", "sex", val)
            steps.append(f"GET {url('specimen', 'sex', val)} -> {len(got)} (substring: also Female for Male)")
            sets.append(got)
        elif key == "technique":
            got = query("dataset", "technique", val)
            steps.append(f"GET {url('dataset', 'technique', val)} -> {len(got)} (substring, case-insensitive)")
            sets.append(got)
        elif key == "consortium":
            got = query("submission", "consortium", val)
            steps.append(f"GET {url('submission', 'consortium', val)} -> {len(got)}")
            sets.append(got)
        elif key == "contributors":
            ids = set()
            for name in val:
                got = query("contributors", "contributorname", name.strip())
                steps.append(f"GET {url('contributors', 'contributorname', name.strip())} -> {len(got)}")
                ids |= got
            sets.append(ids)
        elif key == "bildate_year":
            got = query("submission", "bildate", val)
            steps.append(f"GET {url('submission', 'bildate', val)} -> {len(got)}")
            sets.append(got)
        elif key == "ncbitaxonomy":
            got = query("specimen", "ncbitaxonomy", val)
            steps.append(f"GET {url('specimen', 'ncbitaxonomy', val)} -> {len(got)}")
            sets.append(got)
        elif key == "fulltext_all":
            for w in val:
                got = query("fulltext", "text", w)
                steps.append(f"GET {url('fulltext', 'text', w)} -> {len(got)}")
                sets.append(got)
        elif key == "record_regex_all":
            got = query("submission", "bildate", "-")
            steps.append(f"GET {url('submission', 'bildate', '-')} -> {len(got)} (every dataset; all records are read)")
            sets.append(got)
        elif key == "words_in_fields":
            first = val["words"][0]
            ids = set()
            for f in val["fields"]:
                got = query("dataset", f, first)
                steps.append(f"GET {url('dataset', f, first)} -> {len(got)}")
                ids |= got
            sets.append(ids)
        else:
            raise ValueError(f"unknown criterion {key}")
    result = set.intersection(*sets) if sets else set()
    steps.append(f"intersection of the above -> {len(result)} candidates")
    return result


def check(rec: dict, crit: dict, species_sets: dict) -> list[str]:
    """Step 2: exact checks on the record. Returns the reasons it fails (empty = keep)."""
    fails = []
    specimens = rec.get("Specimen") or []
    for key, val in crit.items():
        if key == "species":
            allowed = {norm(s) for s in species_sets[val]}
            seen = sorted({norm(s.get("species")) for s in specimens})
            if not any(s in allowed for s in seen):
                fails.append(f"species {seen} not in set '{val}'")
        elif key == "sex":
            seen = sorted({norm(s.get("sex")) for s in specimens})
            if norm(val) not in seen:
                fails.append(f"no specimen with sex exactly '{val}' (has {seen})")
        elif key == "sex_all":
            seen = sorted({norm(s.get("sex")) for s in specimens})
            if seen != [norm(val)]:
                fails.append(f"not every specimen is '{val}' (has {seen})")
        elif key == "technique":
            seen = sorted({norm(d.get("technique")) for d in rec.get("Dataset") or []})
            if norm(val) not in seen:
                fails.append(f"technique {seen} is not exactly '{val}'")
        elif key == "consortium":
            c = norm((rec.get("Submission") or {}).get("consortium"))
            if norm(val) not in c:
                fails.append(f"consortium '{c}'")
        elif key == "contributors":
            names = {norm(n) for n in val}
            seen = sorted({norm(x.get("contributorname")) for x in rec.get("Contributors") or []})
            if not any(n in names for n in seen):
                fails.append("no listed contributor name matches exactly")
        elif key == "bildate_year":
            d = str((rec.get("Submission") or {}).get("bildate", ""))
            if not d.startswith(val):
                fails.append(f"bildate '{d}'")
        elif key == "ncbitaxonomy":
            seen = sorted({norm(s.get("ncbitaxonomy")) for s in specimens})
            if not any(norm(val) in s for s in seen):
                fails.append(f"ncbitaxonomy {seen}")
        elif key == "words_in_fields":
            text = " ".join(norm(d.get(f)) for d in rec.get("Dataset") or [] for f in val["fields"])
            missing = [w for w in val["words"] if norm(w) not in text]
            if missing:
                fails.append(f"{missing} not in {val['fields']}")
        elif key == "record_regex_all":
            text = json.dumps(rec)
            missing = [rx for rx in val if not re.search(rx, text, re.I)]
            if missing:
                fails.append(f"no match for {missing}")
        # fulltext_all: no record check (see questions.yaml)
    return fails


def evaluate(crit: dict, species_sets: dict) -> dict:
    steps: list[str] = []
    cand = candidates(crit, species_sets, steps)
    needs_records = any(k != "fulltext_all" for k in crit)
    if not needs_records:
        steps.append("no record check for fulltext_all; answer = candidates")
        words = crit["fulltext_all"]
        where = Counter()
        for rec in records(cand).values():
            for section, val in rec.items():
                text = json.dumps(val).lower()
                if all(norm(w) in text for w in words):
                    where[section] += 1
        steps.append(f"for curators: record sections holding all of {words}, datasets per section: {dict(where.most_common())}")
        return {"ids": sorted(cand), "steps": steps, "excluded": {}}
    recs = records(cand)
    if len(recs) < len(cand):
        steps.append(f"{len(cand) - len(recs)} candidate ids could not be retrieved; left out")
    keep, excluded = [], defaultdict(list)
    for i, rec in sorted(recs.items()):
        fails = check(rec, crit, species_sets)
        if fails:
            excluded["; ".join(fails)].append(i)
        else:
            keep.append(i)
    steps.append(f"exact record checks: kept {len(keep)}, excluded {len(cand) - len(keep)}")
    for rx in crit.get("record_regex_all") or []:
        forms = Counter()
        for i in keep:
            forms.update({m.group(0).lower() for m in re.finditer(r"\w*" + rx + r"\w*", json.dumps(recs[i]), re.I)})
        steps.append(f"for curators: word forms matching '{rx}' in the answer, datasets per form: {dict(forms.most_common())}")
    return {"ids": keep, "steps": steps, "excluded": dict(excluded)}


# ---------- answer types ----------

def breakdown(ids: list[str], field: str) -> tuple[dict, list[str]]:
    """Count datasets per value; case/whitespace variants merged, spellings kept for curators."""
    counts, spellings = Counter(), defaultdict(Counter)
    for i in ids:
        vals = {str(d.get(field) or "").strip() for d in _records[i].get("Dataset") or []}
        for v in vals:
            k = v.lower() or "(missing)"
            counts[k] += 1
            spellings[k][v or "(missing)"] += 1
    labels = {k: spellings[k].most_common(1)[0][0] for k in counts}
    answer = {labels[k]: n for k, n in counts.most_common()}
    notes = [f"'{labels[k]}' merges spellings {dict(spellings[k])}" for k in counts if len(spellings[k]) > 1]
    return answer, notes


def download_url(bildid: str) -> tuple[dict, list[str]]:
    rec = records([bildid])[bildid]
    dirs = [d.get("bildirectory") for d in rec.get("Dataset") or []]
    steps = [f"POST {API}/retrieve {{'bildids': ['{bildid}']}} -> Dataset.bildirectory = {dirs}"]
    urls = []
    for d in dirs:
        m = re.match(r"^/bil/data/(.+?)/?$", d or "")
        if m:
            urls.append(f"{DOWNLOAD}/{m.group(1)}/")
    steps.append("rule: /bil/data/<path> -> https://download.brainimagelibrary.org/<path>/")
    shared = query("dataset", "bildirectory", dirs[0]) if dirs and dirs[0] else set()
    steps.append(f"GET {url('dataset', 'bildirectory', dirs[0])} -> {len(shared)} datasets use a path containing this one")
    try:
        r = client.head(urls[0], timeout=15, follow_redirects=True)
        steps.append(f"HEAD {urls[0]} -> HTTP {r.status_code}")
    except httpx.HTTPError as e:
        steps.append(f"HEAD {urls[0]} -> failed ({type(e).__name__}); not reachable from where this script ran, "
                     "so the URL is derived, not confirmed")
    return {"urls": urls, "bildirectory": dirs, "datasets_sharing_path": sorted(shared)}, steps


# ---------- report ----------

def main() -> None:
    spec = yaml.safe_load((HERE / "questions.yaml").read_text())
    sets = spec["species_sets"]
    OUT.mkdir(exist_ok=True)
    today = date.today().isoformat()

    stats = client.get(f"{API}/stats", params={"type": "all"}).json()
    all_species = {norm(s["name"]) for s in stats["species"]}
    assigned = {norm(s) for v in sets.values() for s in v}
    md = [f"# Benchmark answers ({today})", "",
          "Computed from the live BIL API by `build_answers.py` from the definitions in `questions.yaml`.",
          "No bil-mcp code is used. For each question: the method, the count at each step, and every",
          "dataset the exact checks excluded, with the reason. Open decisions are listed with the",
          "alternative answers, so curators can judge them.", "",
          f"BIL holds {stats['dataset_count']} datasets. Species strings in BIL (from `/stats`) that no "
          f"species set uses: {sorted(all_species - assigned)}", ""]

    for qd in spec["questions"]:
        res: dict = {"id": qd["id"], "question": qd["question"], "answer_type": qd["answer_type"],
                     "computed": today, "definition": qd.get("criteria"), "traps": qd.get("traps"),
                     "decision": qd.get("decision"), "decided": qd.get("decided")}
        md += [f"## {qd['id']}", "", f"**Question:** {qd['question']}", ""]
        if qd["answer_type"] == "download_url":
            ans, steps = download_url(qd["bildid"])
            res.update(answer=ans, steps=steps)
            md += [f"**Answer:** {ans['urls']}", ""]
        else:
            ev = evaluate(qd["criteria"], sets)
            res.update(steps=ev["steps"], excluded=ev["excluded"])
            if qd["answer_type"] == "breakdown":
                ans, notes = breakdown(ev["ids"], qd["breakdown_field"])
                res.update(answer=ans, n_datasets=len(ev["ids"]), merge_notes=notes)
                md += [f"**Answer:** {len(ev['ids'])} datasets; " + ", ".join(f"{k}: {v}" for k, v in ans.items()), ""]
                if notes:
                    md += ["**Merged spellings:**", *[f"- {n}" for n in notes], ""]
            else:
                res.update(answer=ev["ids"], n=len(ev["ids"]))
                md += [f"**Answer:** {len(ev['ids'])} datasets (ids in `answers/{qd['id']}.json`)", ""]
        md += [f"**Definition:** `{json.dumps(qd.get('criteria') or {'bildid': qd.get('bildid')})}`", "",
               f"**Traps:** {qd.get('traps')}", "", "**How it was found:**",
               *[f"1. {s}" for s in res["steps"]], ""]
        if res.get("excluded"):
            md += ["**Excluded by the exact checks:**"]
            for reason, ids in sorted(res["excluded"].items(), key=lambda kv: -len(kv[1])):
                md.append(f"- {len(ids)} × {reason} (e.g. {', '.join(ids[:3])})")
            md.append("")
        alts = []
        for alt in qd.get("alternatives") or []:
            ev = evaluate(alt["criteria"], sets)
            main_ids = set(res.get("answer") or [])
            alts.append({"name": alt["name"], "criteria": alt["criteria"], "n": len(ev["ids"]),
                         "answer": ev["ids"], "steps": ev["steps"],
                         "only_in_alternative": sorted(set(ev["ids"]) - main_ids),
                         "only_in_main": sorted(main_ids - set(ev["ids"]))})
        if alts:
            res["alternatives"] = alts
        if qd.get("decided"):
            md += [f"**Decided:** {qd['decided']}", ""]
        if qd.get("decision"):
            md += [f"**Decision needed:** {qd['decision']}"]
            for a in alts:
                md.append(f"- alternative `{a['name']}`: {a['n']} datasets "
                          f"(+{len(a['only_in_alternative'])} / -{len(a['only_in_main'])} vs. main answer)")
            md.append("")
        (OUT / f"{qd['id']}.json").write_text(json.dumps(res, indent=2) + "\n")
        n = res.get("n", res.get("n_datasets", "-"))
        print(f"{qd['id']:32} {n}", flush=True)

    (HERE / "ANSWERS.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
