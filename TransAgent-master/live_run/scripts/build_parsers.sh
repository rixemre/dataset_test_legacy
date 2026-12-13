#!/bin/bash
set -e
cd ~/transagent/grammars
clone() { [ -d "tree-sitter-$1" ] || git clone -q --depth 1 --branch "$2" "https://github.com/tree-sitter/tree-sitter-$1"; }
clone java v0.21.0
clone python v0.21.0
clone cpp v0.22.0
cd ~/transagent
. venv/bin/activate
python - <<'EOF'
import warnings; warnings.filterwarnings("ignore")
from tree_sitter import Language, Parser
samples = {"java": b"class A { int f(){ return 1; } }", "python": b"def f():\n    return 1\n", "cpp": b"int f(){ return 1; }"}
for l, src in samples.items():
    Language.build_library(f"JavaEnv/{l}_parser.so", [f"grammars/tree-sitter-{l}"])
    p = Parser(); p.set_language(Language(f"JavaEnv/{l}_parser.so", l))
    print(l, p.parse(src).root_node.sexp()[:70])
EOF
ls -la JavaEnv
