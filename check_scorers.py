"""Check the generated scorers without Docker: reference, wrong and missing answers for each answer type.

Run after make_tasks.py:
    uv run python check_scorers.py tasks
"""
import json, subprocess, sys, tempfile, tomllib, glob
from pathlib import Path

T = Path(sys.argv[1])
for f in glob.glob(f"{T}/*/task.toml"):
    tomllib.load(open(f, "rb"))
print("all task.toml files parse")


def score(task, answer):
    d = Path(tempfile.mkdtemp())
    for sub in ["app", "tests", "logs/verifier"]:
        (d / sub).mkdir(parents=True)
    if answer is not None:
        (d / "app/answer.json").write_text(answer if isinstance(answer, str) else json.dumps(answer))
    (d / "tests/expected.json").write_text((T / task / "tests/expected.json").read_text())
    src = (T / task / "tests/score.py").read_text()
    src = src.replace('Path("/', f'Path("{d}/')
    subprocess.run([sys.executable, "-c", src], capture_output=True, check=True)
    r = json.loads((d / "logs/verifier/reward.json").read_text())
    return {k: round(v, 3) for k, v in r.items() if k in ("reward", "exact", "answer_valid")}


def ref(task):
    sh = (T / task / "solution/solve.sh").read_text()
    return sh.split("<<'JSON'\n")[1].split("\nJSON")[0]


ids = json.loads((T / "q02-male-macaque/tests/expected.json").read_text())["answer"]
cases = [
    ("q02-male-macaque", "reference", ref("q02-male-macaque")),
    ("q02-male-macaque", "half the ids", ids[: len(ids) // 2]),
    ("q02-male-macaque", "no answer file", None),
    ("q02-male-macaque", "not a list", {"ids": ids}),
    ("q06-axolotl", "reference []", ref("q06-axolotl")),
    ("q06-axolotl", "one wrong id", ["ace-ace"]),
    ("q14-human-techniques", "reference", ref("q14-human-techniques")),
    ("q14-human-techniques", "lowercase keys", {k.lower(): v for k, v in json.loads(ref("q14-human-techniques")).items()}),
    ("q14-human-techniques", "PATCH-Seq split out", {"Patch-seq": 1534, "PATCH-Seq": 187, "other": 43, "MERFISH": 40, "DARTFISH": 36, "histology": 7}),
    ("q15-download-ace-bar-sky", "reference", ref("q15-download-ace-bar-sky")),
    ("q15-download-ace-bar-sky", "no trailing slash", {"url": "https://download.brainimagelibrary.org/36/b1/36b100524205d3bf"}),
    ("q15-download-ace-bar-sky", "storage path", {"url": "/bil/data/36/b1/36b100524205d3bf"}),
]
for task, label, ans in cases:
    print(f"{task:26} {label:22} {score(task, ans)}")
