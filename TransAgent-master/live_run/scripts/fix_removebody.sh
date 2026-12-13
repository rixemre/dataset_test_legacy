#!/bin/bash
# [WSL fix] removeBody() references undefined `key_indent`. Minimal fix: body of the keyword line ends at the
# first following line whose indent <= the keyword line's indent (if none, the body runs to the end).
cd ~/transagent
C=CodeTranslation/CodeTranslation/Compile_and_Run_testInputs.py
python3 - "$C" <<'EOF'
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
old = """        last_key_indent = -1
        for j in range(key_index, len(indent_list)):
            if key_indent > indent_list[j]:
                last_key_indent = j
                break
"""
new = """        key_indent = indent_list[key_index]  # [WSL fix] was undefined
        last_key_indent = len(indent_list)
        for j in range(key_index + 1, len(indent_list)):
            if key_indent >= indent_list[j]:
                last_key_indent = j - 1
                break
"""
assert s.count(old) == 1
open(p, "w", encoding="utf-8").write(s.replace(old, new))
print("patched")
EOF
O=CodeTranslation/CodeTranslation/manually/java2python-out
for s in Refine Further; do
  f=$O/deepseek_7B_inputOutput_runCheckTestFG_$s.jsonl
  grep -v '"java###sumDigitDifferences_Test.java"' "$f.bak_firstrun" > "$f"
done
bash /mnt/c/Users/urald/AppData/Local/Temp/claude/362c58fd07affe2e/a2b6564b-7dd0-480e-9f34-fd9155367586/scratchpad/start_run.sh fix.log java2python inputOutput_runCheckTestFG_Refine inputOutput_runCheckTestFG_Further >/dev/null
until grep -qE 'done inputOutput_runCheckTestFG_Further' fix.log || ! pgrep -f run_transagent.py >/dev/null; do sleep 5; done
grep -E "=====|\[ollama\]|iterative_count|Traceback|Error:" fix.log
