"""Generate Harbor tasks for BIL benchmark questions.

The questions and their correct answers come from the answer key, not from this script:
    questions.yaml       the questions and how each answer is defined
    answers/<id>.json    the answers, computed from the live BIL API by build_answers.py

So the order is:
    uv run python build_answers.py                       # (re)compute the answer key
    uv run python make_tasks.py --wheel ../bil_mcp/dist/bil_mcp-0.1.0-py3-none-any.whl

Each question becomes one task folder named after its id. The agent writes /app/answer.json; the
format depends on the question's answer_type:
    ids           a JSON list of bildids                       -> precision / recall / F1
    breakdown     a JSON object {value: number of datasets}    -> F1 over (value, count) pairs
    download_url  a JSON object {"url": "..."}                 -> 1 if the URL is right, else 0
"""

import argparse
import json
import shutil
from pathlib import Path

import yaml

HERE = Path(__file__).parent

INSTRUCTION_HEAD = """\
{question}

Use the Brain Image Library (BIL). Its metadata API is at https://api.brainimagelibrary.org.

"""

ANSWER_FORMAT = {
    "ids": """\
When you are done, write your answer to /app/answer.json as a JSON list of BIL dataset ids
(bildids), for example ["ace-ban-win", "ace-bay-foo"]. Write [] if no dataset matches.
""",
    "breakdown": """\
When you are done, write your answer to /app/answer.json as a JSON object mapping each {field}
to its number of datasets, for example {{"MERFISH": 40, "Patch-seq": 12}}.
""",
    "download_url": """\
When you are done, write your answer to /app/answer.json as a JSON object with the download URL,
for example {{"url": "https://example.org/path/"}}.
""",
}

DOCKERFILE = """\
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \\
    && rm -rf /var/lib/apt/lists/*
COPY {wheel} /tmp/{wheel}
RUN pip install --no-cache-dir /tmp/{wheel}
WORKDIR /app
"""

TASK_TOML = """\
schema_version = "1.4"
artifacts = ["/app/answer.json"]

[task]
name = "bil/{name}"
version = "1.0.0"
description = {description}
authors = []
keywords = ["bil", "dataset-search", "{answer_type}"]

[metadata]
answer_key_computed = "{computed}"

[verifier]
timeout_sec = 120.0
environment_mode = "separate"

[verifier.env]

[agent]
timeout_sec = 600.0

[environment]
network_mode = "public"
build_timeout_sec = 600.0
os = "linux"
mcp_servers = []

[environment.env]

[solution.env]
"""

SOLVE_SH = """\
#!/bin/bash
# Reference answer, used only by Harbor's "oracle" agent to test the scorer.
cat > /app/answer.json <<'JSON'
{answer}
JSON
"""

TEST_SH = """\
#!/bin/bash
python3 /tests/score.py
"""

SCORE_PY = '''\
"""Compare /app/answer.json to /tests/expected.json and write Harbor rewards."""
import json
from pathlib import Path

key = json.loads(Path("/tests/expected.json").read_text())
kind, expected = key["answer_type"], key["answer"]
try:
    answer = json.loads(Path("/app/answer.json").read_text())
    valid = 1
except Exception:
    answer, valid = None, 0


def f1_scores(got: set, want: set) -> dict:
    hits = len(got & want)
    if not want:  # zero-hit task: right only if the agent also says "none"
        p = r = f = float(valid and not got)
    else:
        p = hits / len(got) if got else 0.0
        r = hits / len(want)
        f = 2 * p * r / (p + r) if hits else 0.0
    return {"reward": f, "precision": p, "recall": r, "exact": float(valid and got == want),
            "n_expected": len(want), "n_answered": len(got)}


if kind == "ids":
    ok = isinstance(answer, list) and all(isinstance(x, str) for x in answer)
    valid = valid and ok
    rewards = f1_scores({x.strip() for x in answer} if ok else set(), set(expected))

elif kind == "breakdown":
    # Values compared case- and space-insensitively; a value counts only with its exact number.
    def pairs(d):
        return {(str(k).strip().lower(), int(v)) for k, v in d.items()}
    ok = isinstance(answer, dict)
    try:
        got = pairs(answer) if ok else set()
    except (TypeError, ValueError):
        got, ok = set(), False
    valid = valid and ok
    rewards = f1_scores(got, pairs(expected))

elif kind == "download_url":
    def norm(u):
        u = str(u).strip()
        return u.lower().rstrip("/") + "/" if u else ""
    url = answer.get("url") if isinstance(answer, dict) else None
    valid = valid and bool(url)
    right = valid and norm(url) in {norm(u) for u in expected["urls"]}
    rewards = {"reward": float(right), "exact": float(right)}

else:
    raise SystemExit(f"unknown answer_type {kind!r}")

rewards["answer_valid"] = float(bool(valid))
Path("/logs/verifier/reward.json").write_text(json.dumps(rewards))
print(json.dumps(rewards, indent=2))
'''


def reference_answer(kind: str, answer):
    """What a perfect agent writes to /app/answer.json."""
    if kind == "download_url":
        return {"url": answer["urls"][0]}
    return answer


def load_key(qd: dict) -> dict:
    path = HERE / "answers" / f"{qd['id']}.json"
    if not path.exists():
        raise SystemExit(f"{path} is missing: run build_answers.py first.")
    key = json.loads(path.read_text())
    if key["question"] != qd["question"] or key["answer_type"] != qd["answer_type"]:
        raise SystemExit(f"{path} was computed for a different version of {qd['id']} in questions.yaml: "
                         "run build_answers.py again.")
    return key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wheel", required=True, type=Path, help="bil_mcp wheel to install in the image")
    ap.add_argument("--out", default=Path("tasks"), type=Path)
    ap.add_argument("--only", nargs="*", help="question ids to build (default: all)")
    args = ap.parse_args()

    questions = yaml.safe_load((HERE / "questions.yaml").read_text())["questions"]
    if args.only:
        questions = [q for q in questions if q["id"] in args.only]

    for qd in questions:
        key = load_key(qd)
        kind = qd["answer_type"]
        d = args.out / qd["id"]
        (d / "environment").mkdir(parents=True, exist_ok=True)
        (d / "tests").mkdir(parents=True, exist_ok=True)
        (d / "solution").mkdir(parents=True, exist_ok=True)

        shutil.copy(args.wheel, d / "environment" / args.wheel.name)
        (d / "environment" / "Dockerfile").write_text(DOCKERFILE.format(wheel=args.wheel.name))
        (d / "instruction.md").write_text(
            INSTRUCTION_HEAD.format(question=qd["question"])
            + ANSWER_FORMAT[kind].format(field=qd.get("breakdown_field", "")))
        (d / "task.toml").write_text(TASK_TOML.format(
            name=qd["id"], description=json.dumps(qd["question"]), answer_type=kind, computed=key["computed"]))
        ref = reference_answer(kind, key["answer"])
        (d / "solution" / "solve.sh").write_text(SOLVE_SH.format(answer=json.dumps(ref, indent=1)))
        (d / "solution" / "solve.sh").chmod(0o755)
        (d / "tests" / "test.sh").write_text(TEST_SH)
        (d / "tests" / "test.sh").chmod(0o755)
        (d / "tests" / "score.py").write_text(SCORE_PY)
        (d / "tests" / "expected.json").write_text(
            json.dumps({"id": qd["id"], "answer_type": kind, "answer": key["answer"]}, indent=1))
        size = len(key["answer"]) if kind != "download_url" else 1
        print(f"{qd['id']:32s} {kind:12s} {size:5d}  (answer key {key['computed']})")


if __name__ == "__main__":
    main()
