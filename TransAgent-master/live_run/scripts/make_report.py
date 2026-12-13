"""Builds live_run/report.html from the copied live outputs + the authors' saved results.
usage: python make_report.py <live_run_dir> <repo_code_dir> <task>"""
import html
import json
import os
import sys

live, repo, task = sys.argv[1], sys.argv[2], sys.argv[3]
STAGES = [("inputOutput", "1 · İlk çeviri"),
          ("inputOutput_compilationCheck_our", "2 · Syntax Fixer"),
          ("inputOutput_runCheckTestFG_Refine", "3 · Semantic Fixer (refine)"),
          ("inputOutput_runCheckTestFG_Further", "4 · Semantic Fixer (further)")]


def load(path):
    if not os.path.exists(path):
        return {}
    return {d["source_Lan"]: d for d in (json.loads(l) for l in open(path, encoding="utf-8"))}


live_st = {s: load(f"{live}/{task}-out/deepseek_7B_{s}.jsonl") for s, _ in STAGES}
paper_st = {s: load(f"{repo}/manually/{task}-out/deepseek_7B_{s}.jsonl") for s, _ in STAGES}
calls = [json.loads(l) for l in open(f"{live}/llm_calls.jsonl", encoding="utf-8")] if os.path.exists(f"{live}/llm_calls.jsonl") else []
names = list(live_st["inputOutput"].keys())


def ok(d):
    return d is not None and str(d.get("testResult")) == "1"


def badge(d):
    if d is None:
        return '<span class="b na">—</span>'
    tr = str(d.get("testResult"))
    if tr == "1":
        return '<span class="b ok">PASS</span>'
    extra = " · hata" if d.get("Throw") else ""
    return f'<span class="b bad">FAIL{extra}</span>'


def esc(s):
    return html.escape(str(s or ""))


# summary table
rows = []
for s, label in STAGES:
    L = [live_st[s].get(n) for n in names]
    P = [paper_st[s].get(n) for n in names]
    lp = sum(ok(d) for d in L) if live_st[s] else None
    pp = sum(ok(d) for d in P)
    sc = [c for c in calls if c["stage"] == s]
    rows.append(f"<tr><td>{label}</td><td class=num>{'—' if lp is None else f'{lp}/{len(names)}'}</td>"
                f"<td class=num>{pp}/{len(names)}</td><td class=num>{len(sc)}</td>"
                f"<td class=num>{sum(c['seconds'] for c in sc)/60:.1f} dk</td></tr>")

cards = []
for n in names:
    first = live_st["inputOutput"][n]
    last_live = next((live_st[s][n] for s, _ in reversed(STAGES) if n in live_st[s]), first)
    stage_badges = "".join(
        f"<div class=st><div class=sl>{label}</div><div>canlı {badge(live_st[s].get(n))}</div>"
        f"<div>makale {badge(paper_st[s].get(n))}</div></div>" for s, label in STAGES)
    calls_n = [c for c in calls if f"`{first['target_method_signature']}`" in c["prompt"]
               or first["target_method_signature"] in c["prompt"][:3000]]
    call_html = "".join(
        f"<details class=call><summary>{esc(c['stage'])} · {c['seconds']}s · in={c['prompt_tokens']} out={c['output_tokens']}</summary>"
        f"<h4>Prompt</h4><pre>{esc(c['prompt'])}</pre><h4>Cevap</h4><pre>{esc(c['response'])}</pre></details>"
        for c in calls_n)
    cards.append(f"""
<section class=card>
  <h2>{esc(first['target_method_signature'])} <small>{esc(n)}</small></h2>
  <div class=stages>{stage_badges}</div>
  <div class=grid>
    <div><h3>Java kaynak</h3><pre>{esc(first['source_code_str'].strip())}</pre></div>
    <div><h3>İlk çeviri (canlı)</h3><pre>{esc(first.get('trans_code'))}</pre></div>
    <div><h3>Son hali (canlı, en son aşama)</h3><pre>{esc(last_live.get('trans_code'))}</pre>
      <p class=meta>iterasyon: {esc(last_live.get('iterativeCount', '—'))}</p></div>
  </div>
  <details><summary>Test girdileri / beklenen çıktılar</summary><pre>{esc(first.get('all_input_output_value'))}</pre></details>
  <details><summary>Bu örnekle ilgili LLM çağrıları ({len(calls_n)})</summary>{call_html}</details>
</section>""")

page = f"""<!doctype html><html lang=tr><head><meta charset=utf-8>
<title>TransAgent canlı çalıştırma · {task}</title>
<style>
:root{{--bg:#fafaf9;--fg:#1c1917;--mut:#78716c;--line:#e7e5e4;--card:#fff;--ok:#15803d;--okbg:#dcfce7;--bad:#b91c1c;--badbg:#fee2e2;--code:#f5f5f4}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1c1917;--fg:#f5f5f4;--mut:#a8a29e;--line:#44403c;--card:#292524;--ok:#86efac;--okbg:#14532d;--bad:#fca5a5;--badbg:#7f1d1d;--code:#1c1917}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}}
main{{max-width:1200px;margin:0 auto;padding:32px 20px}}
h1{{font-size:26px;margin:0 0 4px}} .sub{{color:var(--mut);margin:0 0 24px}}
table{{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;margin-bottom:28px}}
th,td{{padding:8px 12px;border-bottom:1px solid var(--line);text-align:left}} th{{color:var(--mut);font-weight:600;font-size:13px}}
.num{{text-align:right;font-variant-numeric:tabular-nums}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin-bottom:18px}}
.card h2{{margin:0 0 12px;font-size:19px}} .card h2 small{{color:var(--mut);font-weight:400;font-size:13px;margin-left:8px}}
.stages{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px}}
.st{{border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-size:13px;min-width:170px}} .sl{{font-weight:600;margin-bottom:2px}}
.b{{display:inline-block;padding:0 7px;border-radius:5px;font-size:12px;font-weight:600}} .ok{{background:var(--okbg);color:var(--ok)}} .bad{{background:var(--badbg);color:var(--bad)}} .na{{color:var(--mut)}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}} @media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
h3{{font-size:13px;color:var(--mut);margin:0 0 4px;font-weight:600}} h4{{margin:10px 0 4px;font-size:13px}}
pre{{background:var(--code);border:1px solid var(--line);border-radius:6px;padding:10px;overflow:auto;font:12.5px/1.45 ui-monospace,Consolas,monospace;margin:0;max-height:420px}}
details{{margin-top:10px}} summary{{cursor:pointer;color:var(--mut);font-size:13px}} .call{{margin-left:14px}} .meta{{color:var(--mut);font-size:12px;margin:4px 0 0}}
</style></head><body><main>
<h1>TransAgent — canlı çalıştırma ({task})</h1>
<p class=sub>Model: deepseek-coder-6.7b-instruct (Ollama, Q4, CPU) · {len(names)} örnek · makaledeki sonuçlar yazarların kaydettiği deepseek_7B çıktılarından.
Makale fp16 GPU modeli kullandı; burada 4-bit kuantize sürüm çalıştığı için birebir aynı çıktı beklenmez.
Örnekler: makalenin çalıştırmasında ilk çevirisi başarısız olan ilk 5 + başarılı olan ilk 3 örnek.
<code>sumDigitDifferences</code> ilk denemede repodaki <code>removeBody</code> hatası (<code>key_indent</code> tanımsız) yüzünden çöktü; düzeltmeden sonra 3–4. aşamalar yeniden koşturuldu
(ilk deneme: <code>*.bak_firstrun</code>, değişiklikler: <code>patches.diff</code>). LLM çağrı sayıları/süreleri bu tekrar denemeleri de içerir.</p>
<table><tr><th>Aşama</th><th class=num>Canlı (geçen)</th><th class=num>Makale (aynı örnekler)</th><th class=num>LLM çağrısı</th><th class=num>LLM süresi</th></tr>
{''.join(rows)}</table>
{''.join(cards)}
</main></body></html>"""
open(f"{live}/report.html", "w", encoding="utf-8").write(page)
print("wrote", f"{live}/report.html")
