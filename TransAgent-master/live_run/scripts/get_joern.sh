#!/bin/bash
set -e
mkdir -p ~/transagent/joern && cd ~/transagent/joern
base=https://github.com/joernio/joern/releases/download/v2.0.395
[ -f joern-cli.zip ] || curl -fsSL -o joern-cli.zip "$base/joern-cli.zip"
curl -fsSL -o joern-cli.zip.sha512 "$base/joern-cli.zip.sha512"
expected=$(awk '{print $1}' joern-cli.zip.sha512)
actual=$(sha512sum joern-cli.zip | awk '{print $1}')
[ "$expected" = "$actual" ] && echo "sha512 OK" || { echo "sha512 MISMATCH"; exit 1; }
rm -rf joern-cli && unzip -q joern-cli.zip
ls joern-cli | head
./joern-cli/joern-parse --help 2>&1 | head -3
