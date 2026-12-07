#!/bin/sh
# decode.sh — decode the gzip+base64 artifacts shipped in this repo
set -e
cd "$(dirname "$0")/.."
[ -f graph/wire_index.tsv.gz.b64 ] && base64 -d graph/wire_index.tsv.gz.b64 | gunzip > graph/wire_index.tsv && echo "graph/wire_index.tsv"
[ -f graph/core_nodes.jsonl.gz.b64 ] && base64 -d graph/core_nodes.jsonl.gz.b64 | gunzip > graph/core_nodes.jsonl && echo "graph/core_nodes.jsonl"
if [ -f tools/rebuild.tar.gz.b64 ]; then
  mkdir -p tools/rebuild
  base64 -d tools/rebuild.tar.gz.b64 | gunzip | tar -x -C tools/rebuild && echo "tools/rebuild/*"
fi
echo "done."
