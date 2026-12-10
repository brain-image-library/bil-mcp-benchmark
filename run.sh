#!/bin/bash
# Same tasks, same agent, same model. The only difference: --mcp-config.
set -e
MODEL=anthropic/claude-sonnet-5-5
K=4   # attempts per task

harbor run -p tasks -a claude-code -m "$MODEL" -k $K --job-name baseline
harbor run -p tasks -a claude-code -m "$MODEL" -k $K --job-name with-mcp --mcp-config bil.mcp.json
