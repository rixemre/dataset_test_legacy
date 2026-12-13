"""Pilot: three ICT variants (v0 baseline, v1 code flowchart, v2 pseudocode flowchart) on 30 random
tasks per direction. Only the Initial Code Translator runs; SynEF, Code Aligner and SemEF do not.

Resumable: every finished (task, variant) is a JSON file under results/<run>/<direction>/<variant>/
and is skipped on the next start; DOT files are cached under <root>/dot/<direction>/.

usage (inside WSL, from anywhere):
  python flowguided/run_pilot.py --direction py2java --direction cpp2java          # full pilot
  python flowguided/run_pilot.py --direction py2java --limit 2 --run smoke         # smoke test
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, NUM_CTX, MODEL, TOKENIZER, load_tasks, norm_direction, paper_ict, pilot_ids, chat, write_json  # noqa: E402
from dot_gen import ensure_code_dot  # noqa: E402
from pseudo import ensure_pseudo_dot  # noqa: E402
from ict_flow import block_compliance, build_prompt, evaluate  # noqa: E402

EXT = {"java": "java", "python": "py", "cpp": "cpp"}


def run_direction(direction, variants, n, limit, res_root, dot_root):
    ids = pilot_ids(direction, n)
    if limit:
        ids = ids[:limit]
    by_id = {t["task_id"]: t for t in load_tasks(direction)}
    tasks = [by_id[i] for i in ids]
    paper = paper_ict(direction)
    dot_dir = os.path.join(dot_root, direction)
    res_dir = os.path.join(res_root, direction)
    log_path = os.path.join(res_root, "llm_calls.jsonl")
    tgt = direction.split("2")[1]
    print(f"\n===== {direction}: {len(tasks)} tasks, variants {variants} =====", flush=True)

    # 1. code flowcharts (Joern, no LLM)
    code_dots = {}
    for t in tasks:
        code_dots[t["task_id"]] = ensure_code_dot(t, direction, dot_dir)

    # 2. pseudocode flowcharts (LLM), cached
    pseudo_dots = {}
    if "v2" in variants:
        for t in tasks:
            dot, meta = code_dots[t["task_id"]]
            if dot is not None:
                pseudo_dots[t["task_id"]] = ensure_pseudo_dot(t, direction, dot, dot_dir, log_path)

    # 3. ICT, variant by variant (keeps Ollama's prompt-prefix cache equal for every variant)
    for v in variants:
        out_dir = os.path.join(res_dir, v)
        os.makedirs(out_dir, exist_ok=True)
        for t in tasks:
            tid = t["task_id"]
            jpath = os.path.join(out_dir, f"{tid}.json")
            if os.path.exists(jpath):
                continue
            dot, dmeta = (None, None)
            if v == "v1":
                dot, dmeta = code_dots[tid]
                if dot is None:
                    print(f"[skip] {v} {tid}: no code flowchart ({dmeta.get('status')})", flush=True)
                    continue
            elif v == "v2":
                if tid not in pseudo_dots or pseudo_dots[tid][0] is None:
                    print(f"[skip] {v} {tid}: no pseudocode flowchart", flush=True)
                    continue
                dot, dmeta = pseudo_dots[tid]
            prompt = build_prompt(t, direction, v, dot)
            resp, rec = chat(prompt, log_path, {"stage": f"ict_{v}", "direction": direction, "task_id": tid})
            ev = evaluate(t, resp, direction)
            ms = t["target_method_signature"].strip()
            bc = block_compliance(resp, ms, code_dots[tid][1]["block_ids"]) if v != "v0" and code_dots[tid][0] else None
            result = {
                "direction": direction, "variant": v, "task_id": tid, "source_Lan": t["source_Lan"],
                "pass": ev["testResult"] == 1, "error_type": ev["error_type"],
                "testResult": ev["testResult"], "compileResult": ev["compileResult"],
                "state": ev["state"], "iof": ev["iof"],
                "prompt_tokens": rec["prompt_tokens"], "output_tokens": rec["output_tokens"],
                "seconds": rec["seconds"], "done_reason": rec["done_reason"], "prompt_chars": rec["prompt_chars"],
                "near_ctx_limit": rec["near_ctx_limit"], "num_ctx": NUM_CTX, "model": MODEL, "tokenizer": TOKENIZER,
                "block_compliance": bc, "paper_ict_testResult": paper.get(tid),
                "finished_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            }
            with open(os.path.join(out_dir, f"{tid}.{EXT[tgt]}"), "w", encoding="utf-8") as f:
                f.write((ev["import_info"] + "\n" + ev["trans_code"]).strip() + "\n")
            with open(os.path.join(out_dir, f"{tid}.log"), "w", encoding="utf-8") as f:
                f.write(f"# {direction} {v} {tid}: {ev['error_type']} (testResult={ev['testResult']})\n\n")
                f.write("===== PROMPT =====\n" + prompt + "\n\n===== RESPONSE =====\n" + resp + "\n\n")
                f.write("===== EXTRACTED CODE =====\n" + ev["trans_code"] + "\n\n===== EVALUATION =====\n" + ev["detail"] + "\n")
            write_json(jpath, result)
            print(f"[ict] {direction} {v} {tid}: {ev['error_type']}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--direction", action="append", required=True)
    ap.add_argument("--variants", default="v0,v1,v2")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--limit", type=int, default=0, help="use only the first K pilot tasks (smoke test)")
    ap.add_argument("--run", default="pilot_final_dotfix", help="results/<run>/")
    a = ap.parse_args()
    if a.run in ("pilot", "pilot_tokfix", "pilot_fixed", "pilot_final"):
        raise SystemExit(f"results/{a.run} belongs to an earlier model setup (see README); use another --run name")
    variants = [v.strip() for v in a.variants.split(",")]
    res_root = os.path.join(HERE, "results", a.run)
    dot_root = os.path.join(res_root, "dot")
    t0 = time.time()
    for d in a.direction:
        run_direction(norm_direction(d), variants, a.n, a.limit, res_root, dot_root)
    from report import build_summary
    build_summary(res_root, dot_root, [norm_direction(d) for d in a.direction], variants)
    print(f"===== all done in {time.time() - t0:.0f}s =====", flush=True)


if __name__ == "__main__":
    main()
