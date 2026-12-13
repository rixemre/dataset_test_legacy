"""Aggregates pilot results into summary.csv and stats.md (tables the written report is built on).

usage: python flowguided/report.py [--run pilot] [--direction python2java --direction cpp2java]
"""
import argparse
import csv
import glob
import json
import os
import statistics as st
import sys
from math import comb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, norm_direction, paper_ict  # noqa: E402

ERRS = ["pass", "compile_error", "runtime_error", "wrong_output", "no_code", "other", "harness_error"]


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def load(res_root, direction, variant):
    out = {}
    for p in glob.glob(os.path.join(res_root, direction, variant, "*.json")):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        out[d["task_id"]] = d
    return out


def metas(dot_dir, kind):
    out = {}
    for p in glob.glob(os.path.join(dot_dir, f"*.{kind}.meta.json")):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        out[d["task_id"]] = d
    return out


def task_ids(direction, res_root):
    with open(os.path.join(HERE, f"pilot_ids_{direction}.json"), encoding="utf-8") as f:
        ids = json.load(f)["ids"]
    seen = set(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(res_root, direction, "v0", "*.json")))
    return ids if "pilot" in res_root else [i for i in ids if i in seen]


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "-"


def build_summary(res_root, dot_root, directions, variants):
    rows, md = [], ["# Pilot istatistikleri (otomatik)\n"]
    for d in directions:
        ids = task_ids(d, res_root)
        N = len(ids)
        R = {v: load(res_root, d, v) for v in variants}
        code_m, pseudo_m = metas(os.path.join(dot_root, d), "code"), metas(os.path.join(dot_root, d), "pseudo")
        paper = paper_ict(d)
        paper_pass = sum(paper.get(i) == 1 for i in ids)
        md.append(f"## {d} ({N} görev)\n")
        md.append("| Varyant | Değerlendirilen | Geçen | CA (/N) | CA (değerlendirilen) | Derleme hatası | Çalışma zamanı hatası | Yanlış çıktı | Kod yok | Diğer | Ort. prompt token | Ort. süre (sn) | Medyan süre (sn) | Toplam süre (dk) | BLOCK uyumu |")
        md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for v in variants:
            rs = [R[v][i] for i in ids if i in R[v]]
            p = sum(r["pass"] for r in rs)
            cnt = {e: sum(r["error_type"] == e for r in rs) for e in ERRS}
            toks = [r["prompt_tokens"] for r in rs if r["prompt_tokens"]]
            secs = [r["seconds"] for r in rs]
            bcs = [r["block_compliance"]["compliance"] for r in rs if r.get("block_compliance") and r["block_compliance"]["compliance"] is not None]
            md.append(f"| {v} | {len(rs)} | {p} | {pct(p, N)} | {pct(p, len(rs))} | {cnt['compile_error']} | {cnt['runtime_error']} | "
                      f"{cnt['wrong_output']} | {cnt['no_code']} | {cnt['other'] + cnt['harness_error']} | "
                      f"{st.mean(toks):.0f} | {st.mean(secs):.1f} | {st.median(secs):.1f} | {sum(secs) / 60:.1f} | "
                      f"{(f'{100 * st.mean(bcs):.0f}%' if bcs else '-')} |" if rs else f"| {v} | 0 | - |")
        md.append(f"\nMakalenin kayıtlı ICT çalıştırması (fp16, aynı görevler): {paper_pass}/{N} ({pct(paper_pass, N)})\n")

        md.append("### V0 ile eşleştirilmiş karşılaştırma (McNemar exact)\n")
        md.append("| Varyant | Eşleşen görev | İkisi de geçti | Sadece varyant geçti | Sadece V0 geçti | İkisi de kaldı | p |")
        md.append("|---|---|---|---|---|---|---|")
        for v in variants:
            if v == "v0":
                continue
            both = [i for i in ids if i in R[v] and i in R["v0"]]
            a = sum(R[v][i]["pass"] and R["v0"][i]["pass"] for i in both)
            b = sum(R[v][i]["pass"] and not R["v0"][i]["pass"] for i in both)
            c = sum(not R[v][i]["pass"] and R["v0"][i]["pass"] for i in both)
            dd = len(both) - a - b - c
            md.append(f"| {v} | {len(both)} | {a} | {b} | {c} | {dd} | {mcnemar_exact(b, c):.3f} |")
            for i in both:
                if R[v][i]["pass"] != R["v0"][i]["pass"]:
                    md.append(f"|  | `{i}` | {'varyant geçti, V0 kaldı (' + R['v0'][i]['error_type'] + ')' if R[v][i]['pass'] else 'V0 geçti, varyant kaldı (' + R[v][i]['error_type'] + ')'} | | | | |")

        ok_code = [m for m in code_m.values() if m["task_id"] in ids and m.get("status") == "ok"]
        md.append("\n### Akış şemaları\n")
        md.append(f"- Kod akış şeması (V1): {len(ok_code)}/{N} üretildi"
                  + (f"; ortalama {st.mean(m['blocks'] for m in ok_code):.1f} blok, {sum(m['diamonds'] for m in ok_code)} koşul düğümü, "
                     f"{sum(m['branches_labelled'] for m in ok_code)} tanesine yes/no etiketi, Joern süresi ortalama {st.mean(m['seconds'] for m in ok_code):.0f} sn" if ok_code else ""))
        for m in code_m.values():
            if m["task_id"] in ids and m.get("status") != "ok":
                md.append(f"  - `{m['task_id']}`: {m.get('status')} ({m.get('error')})")
        if "v2" in variants:
            pm = [m for m in pseudo_m.values() if m["task_id"] in ids]
            okp = [m for m in pm if m["status"] == "ok"]
            md.append(f"- Pseudocode akış şeması (V2): {len(okp)}/{len(pm)} yapı kontrolünden geçti, {len(pm) - len(okp)} v2_failed; "
                      f"toplam {sum(m['calls'] for m in pm)} çağrı ({sum(m['calls'] - 1 for m in pm)} yeniden üretim), "
                      f"toplam {sum(m['seconds'] for m in pm) / 60:.1f} dk")
            for m in pm:
                if m["status"] != "ok":
                    md.append(f"  - `{m['task_id']}`: " + " | ".join(a["reason"][:160] for a in m["attempts"]))
        md.append("")

        for i in ids:
            for v in variants:
                r = R[v].get(i)
                code_status = code_m.get(i, {}).get("status", "missing")
                if r:
                    status = "evaluated"
                elif v == "v1" or (v == "v2" and code_status != "ok"):
                    status = code_status
                elif v == "v2":
                    status = pseudo_m.get(i, {}).get("status", "missing")
                else:
                    status = "missing"
                rows.append({"direction": d, "variant": v, "task_id": i, "status": status,
                             "pass": int(r["pass"]) if r else "", "error_type": r["error_type"] if r else "",
                             "compileResult": r["compileResult"] if r else "", "testResult": r["testResult"] if r else "",
                             "prompt_tokens": r["prompt_tokens"] if r else "", "output_tokens": r["output_tokens"] if r else "",
                             "seconds": r["seconds"] if r else "", "done_reason": r["done_reason"] if r else "",
                             "block_compliance": (r["block_compliance"] or {}).get("compliance", "") if r and r.get("block_compliance") else "",
                             "paper_ict_testResult": r["paper_ict_testResult"] if r else ""})
    os.makedirs(res_root, exist_ok=True)
    with open(os.path.join(res_root, "summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["direction"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(res_root, "stats.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="pilot_final_dotfix")
    ap.add_argument("--direction", action="append", default=None)
    ap.add_argument("--variants", default="v0,v1,v2")
    a = ap.parse_args()
    res_root = os.path.join(HERE, "results", a.run)
    dot_root = os.path.join(HERE, "dot") if a.run == "pilot" else os.path.join(res_root, "dot")
    dirs = [norm_direction(d) for d in (a.direction or ["python2java", "cpp2java"])]
    build_summary(res_root, dot_root, dirs, [v.strip() for v in a.variants.split(",")])
