"""Shrink <task>_data.jsonl in the WSL copy to a few samples, chosen from the authors' saved deepseek run:
n_fail samples whose initial translation failed tests there, n_pass samples that passed."""
import json
import os
import sys

task, n_fail, n_pass = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
REPO = ("/mnt/c/Users/urald/OneDrive/Desktop/masaüstü/7. dönem ders notları/Software Engineering/"
        "TransAgent-master/Code-CodeTranslation")
data_rel = f"CodeTransInputOutput/manually/{task}_data.jsonl"
saved = [json.loads(l) for l in open(f"{REPO}/manually/{task}-out/deepseek_7B_inputOutput.jsonl", encoding="utf-8")]
status = {d["source_Lan"]: str(d.get("testResult")) for d in saved}
fail = [k for k, v in status.items() if v != "1"][:n_fail]
ok = [k for k, v in status.items() if v == "1"][:n_pass]
keep = set(fail + ok)
lines = [l for l in open(f"{REPO}/{data_rel}", encoding="utf-8") if json.loads(l)["source_Lan"] in keep]
out = os.path.expanduser(f"~/transagent/CodeTranslation/CodeTranslation/{data_rel}")
open(out, "w", encoding="utf-8").writelines(lines)
for l in lines:
    k = json.loads(l)["source_Lan"]
    print(f"{k:45} paper-initial={'PASS' if status[k] == '1' else 'FAIL(' + status[k] + ')'}")
