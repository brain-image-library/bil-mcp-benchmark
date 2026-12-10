# bil-mcp benchmark

Measures whether an agent finds Brain Image Library (BIL) data more accurately with the
[bil-mcp](https://github.com/brain-image-library/bil-mcp) server than without it. Each question
runs twice in Harbor (the agent-evaluation framework), same agent and model: once
with only the BIL API, once with the MCP server added.

## Files

| File | What it is |
|---|---|
| `questions.yaml` | The questions, how each correct answer is defined, the BIL traps each one tests, and decisions taken |
| `build_answers.py` | Computes the answer key from the live BIL API, without bil-mcp code |
| `answers/<id>.json` | The answer key: the answer plus every query and exclusion that produced it |
| `ANSWERS.md` | The same, readable, for data curators to check |
| `make_tasks.py` | Turns questions + answers into Harbor task folders (`tasks/`, not committed) |
| `check_scorers.py` | Tests the generated scorers without Docker |
| `run.sh` | Runs all tasks without and with the MCP server |
| `bil.mcp.json` | MCP config Harbor gives the agent in the with-MCP run |
| `explore/` | Scripts used to probe BIL while choosing questions |

## Run

```bash
uv run python build_answers.py                      # refresh the answer key (BIL changes over time)
(cd ../bil_mcp && uv build)                         # the server version under test
uv run python make_tasks.py --wheel ../bil_mcp/dist/bil_mcp-0.1.0-py3-none-any.whl
uv run python check_scorers.py tasks
./run.sh                                            # needs Docker and ANTHROPIC_API_KEY
harbor view jobs
```

## Adding a question

Add it to `questions.yaml`, run `build_answers.py`, check its section in `ANSWERS.md`, then
rebuild the tasks.
