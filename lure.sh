#!/bin/bash
# 路亚钓鱼游戏 CLI wrapper
FISHING_TOKEN="c2d6d1d4b382a329440de3f90aa4250ae309789f2670bf81"
FISHING_URL="https://marudiario.cc/lure"

curl -s -X POST "$FISHING_URL" \
  -H "Authorization: Bearer $FISHING_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"command\":$(echo "$1" | python3 -c 'import sys,json; print(json.dumps(sys.stdin.read().strip()))')}" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['result'])"
