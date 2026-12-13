"""V2: rewrite the labels of a V1 code flowchart into plain-English pseudocode with the same model.

The prompt is Flow2Code's DOT transformation prompt (He et al., ACL Findings 2025, Appendix
Figure 11), kept nearly word for word, with three changes: rule 1 names our node ids and yes/no
edge labels, rule 9 (ours) asks for language-specific behaviour that can silently break a
translation, and the one-shot example uses our DOT format and shows rule 9.

Structure check (automatic stand-in for Flow2Code's Gemini check): node ids, shapes and the edge
list (with yes/no labels) must equal the V1 DOT's, every node needs a label, and Graphviz must
render it. A rejected answer is regenerated up to 3 times; since decoding is greedy (temperature
0), each retry repeats the prompt with the reason it was rejected, so it is a different input.
"""
import json
import os
import re

import pygraphviz as pgv

from common import chat, langs, write_json
from dot_gen import validate

MAX_REGEN = 3
PSEUDO_NUM_PREDICT = 2048   # a full flowchart DOT can exceed the 1024 tokens used for translations

PROMPT = """You will be given one input:
1. A `DOT` representation of the control flow for a piece of code.

Your task is to generate a natural language-oriented flowchart in `DOT` syntax. This flowchart must:
- Clearly describe the logic in plain English.
- Follow `DOT` syntax accurately.
- Include key operations, conditions, and outputs.
- Be mindful of the specific characteristics of the programming language used.

Instructions:
1. **Do not change the structure of the `DOT` code**. Only modify the `label` content of the nodes to describe the code's logic in natural language. Keep every node id (such as `BLOCK_3` and `END`), every `shape`, every edge and every edge label (`yes`/`no`) exactly as they are.
2. For the "label" fields, describe the code inside them in clear and concise natural language (short English sentences), while considering the characteristics of the given programming language. In particular, the definitions of various data types and function types should be clarified.
3. If the `label` represents an import statement, describe it as "Import module XYZ".
4. For function definitions, describe the function name and its input parameters in plain English, e.g., "Define function `function_name` with parameters `param1`, `param2` of type `type1`". If a parameter has a default value, mention it explicitly, e.g., "Parameter `param1` has a default value of `10`."
5. For operations like assignments or calculations, describe them in natural language, e.g., "Assign the value of `radius * radius * pi` to `area`."
6. For conditionals, describe them in natural language, e.g., "Check if `distance` is less than `threshold`."
7. For loops, describe them as "Iterate through the list `numbers`."
8. If a function has a return statement, describe the returned value, e.g., "Return `result`."
9. Spell out language-specific behaviour that could silently change the result when the code is rewritten in another language: the sorting order (ascending or descending) and the sort key, integer division and the sign of `%` for negative numbers, values that can grow large and need 64-bit integers, whether a list or container is copied or shared by reference, removal of duplicates (for example through `set`), and default argument values.
10. **Do not modify the rest of the `DOT` syntax** like nodes, edges, or graph attributes; only modify the labels as instructed.
11. **Only output the `DOT` code inside code blocks** (i.e., between the triple backticks "```").

---
**Example:**
**Given DOT Input:**
```dot
{ex_in}
```
**Desired Output:**
```dot
{ex_out}
```
**Explanation:**
{ex_expl}
---
**Final Note:**
Next is the dot code you need to convert, and you should modify the labels based on the programming language's characteristics. It is converted from {lang} programming language into dot code.

```dot
{dot}
```
"""

RETRY = """
**Your previous answer was rejected:** {reason}.
Convert the DOT code above again. Keep exactly the same node ids, shapes, edges and edge labels; change only the text inside the node labels.
"""

EDGES = """  BLOCK_0 -> BLOCK_1;
  BLOCK_1 -> BLOCK_2;
  BLOCK_2 -> BLOCK_3 [label="yes"];
  BLOCK_2 -> BLOCK_5 [label="no"];
  BLOCK_3 -> BLOCK_4 [label="yes"];
  BLOCK_3 -> BLOCK_2 [label="no"];
  BLOCK_4 -> BLOCK_2;
  BLOCK_5 -> END;
}"""

EXAMPLES = {
    "python": (
        """digraph FlowChart {
  BLOCK_0 [shape=ellipse, label="def f(nums, k):"];
  BLOCK_1 [shape=box, label="res = sorted(set(nums))\\ntotal = 0"];
  BLOCK_2 [shape=diamond, label="for x in res:"];
  BLOCK_3 [shape=diamond, label="if x % k == 0:"];
  BLOCK_4 [shape=box, label="total += x // k"];
  BLOCK_5 [shape=box, label="return total"];
  END [shape=Msquare, label="End"];
""" + EDGES,
        """digraph FlowChart {
  BLOCK_0 [shape=ellipse, label="Define function `f` with parameters `nums` (a list of integers) and `k` (an integer)"];
  BLOCK_1 [shape=box, label="Remove duplicate values from `nums` (through `set`) and sort the remaining values in ascending order into a new list `res`; set `total` to 0"];
  BLOCK_2 [shape=diamond, label="Iterate through each value `x` of the list `res`"];
  BLOCK_3 [shape=diamond, label="Check if `x` is divisible by `k` (Python `%` takes the sign of the divisor `k`)"];
  BLOCK_4 [shape=box, label="Add `x` floor-divided by `k` (rounds toward negative infinity) to `total`"];
  BLOCK_5 [shape=box, label="Return `total`"];
  END [shape=Msquare, label="End"];
""" + EDGES,
        """- The function definition names the parameters and their types.
- `sorted(set(nums))` is described as removing duplicates and sorting in ascending order into a new list.
- `%` and `//` mention Python's sign and rounding rules.
- Node ids, shapes, edges and the yes/no edge labels are unchanged."""),
    "cpp": (
        """digraph FlowChart {
  BLOCK_0 [shape=ellipse, label="long long f(vector\\<int\\> nums, int k) \\{"];
  BLOCK_1 [shape=box, label="sort(nums.begin(), nums.end(), greater\\<int\\>());\\nlong long total = 0;"];
  BLOCK_2 [shape=diamond, label="for (int i = 0; i \\< nums.size(); i++) \\{"];
  BLOCK_3 [shape=diamond, label="if (nums[i] % k == 0)"];
  BLOCK_4 [shape=box, label="total += nums[i] / k;"];
  BLOCK_5 [shape=box, label="return total;"];
  END [shape=Msquare, label="End"];
""" + EDGES,
        """digraph FlowChart {
  BLOCK_0 [shape=ellipse, label="Define function `f` returning a 64-bit integer (`long long`), with parameters `nums` (a vector of integers, passed by value, so the caller's vector is not changed) and `k` (an integer)"];
  BLOCK_1 [shape=box, label="Sort the local copy `nums` in descending order (comparator `greater`); set `total`, a 64-bit integer, to 0"];
  BLOCK_2 [shape=diamond, label="Iterate index `i` from 0 while `i` is less than the size of `nums`, increasing `i` by 1"];
  BLOCK_3 [shape=diamond, label="Check if `nums[i]` is divisible by `k` (C++ `%` takes the sign of the dividend)"];
  BLOCK_4 [shape=box, label="Add `nums[i] / k` (integer division, truncating toward zero) to `total`"];
  BLOCK_5 [shape=box, label="Return `total`"];
  END [shape=Msquare, label="End"];
""" + EDGES,
        """- The function definition names the return type, the parameters, their types and that `nums` is a copy.
- The sort is described with its direction (descending).
- `%` and `/` mention C++'s sign and rounding rules; `total` is a 64-bit integer.
- Node ids, shapes, edges and the yes/no edge labels are unchanged."""),
}
EXAMPLES["java"] = EXAMPLES["cpp"]   # not used by the pilot directions
LANG_NAME = {"python": "Python", "cpp": "C++", "java": "Java"}


def build_prompt(code_dot, src_lang):
    ex_in, ex_out, ex_expl = EXAMPLES[src_lang]
    return PROMPT.format(ex_in=ex_in, ex_out=ex_out, ex_expl=ex_expl, lang=LANG_NAME[src_lang],
                         dot=code_dot.strip())


def extract_dot(response):
    blocks = re.findall(r"```[a-zA-Z]*\n(.*?)```", response, re.DOTALL)
    for b in blocks:
        if "digraph" in b:
            return b.strip() + "\n"
    i, j = response.find("digraph"), response.rfind("}")
    if i >= 0 and j > i:
        return response[i:j + 1].strip() + "\n"
    return None


def structure(text):
    g = pgv.AGraph(string=text)
    nodes = {str(n): (g.get_node(n).attr.get("shape") or "") for n in g.nodes()}
    edges = sorted((str(e[0]), str(e[1]), e.attr.get("label") or "") for e in g.edges())
    labels = {str(n): (g.get_node(n).attr.get("label") or "") for n in g.nodes()}
    return nodes, edges, labels


def check(code_dot, pseudo_dot):
    """'' when the pseudocode DOT keeps the code DOT's structure, else the reason."""
    if pseudo_dot is None:
        return "no DOT code block was found in the answer"
    try:
        n1, e1, _ = structure(code_dot)
        n2, e2, l2 = structure(pseudo_dot)
    except Exception as e:  # pygraphviz raises on syntax errors
        return f"the DOT code could not be parsed ({str(e).strip()[:200]})"
    problems = []
    if set(n1) - set(n2):
        problems.append(f"nodes missing: {', '.join(sorted(set(n1) - set(n2)))}")
    if set(n2) - set(n1):
        problems.append(f"nodes added: {', '.join(sorted(set(n2) - set(n1)))}")
    changed = [n for n in n1 if n in n2 and n1[n] != n2[n]]
    if changed:
        problems.append(f"shapes changed on: {', '.join(changed)}")
    if e1 != e2:
        lost = sorted(set(e1) - set(e2))
        new = sorted(set(e2) - set(e1))
        fmt = lambda es: ", ".join(f"{u}->{v}" + (f" [{l}]" if l else "") for u, v, l in es[:6])
        problems.append("edges differ" + (f"; missing {fmt(lost)}" if lost else "") + (f"; added {fmt(new)}" if new else ""))
    empty = [n for n in n1 if n in l2 and not l2[n].strip()]
    if empty:
        problems.append(f"empty labels on: {', '.join(empty)}")
    if not problems:
        ok, err = validate(pseudo_dot)
        if not ok:
            problems.append(f"Graphviz cannot render it ({err[:200]})")
    return "; ".join(problems)


def ensure_pseudo_dot(task, direction, code_dot, dot_dir, log_path):
    """Cached V2 DOT: dot_dir/<task>.pseudo.dot. Returns (dot_text, meta); dot_text is None when
    all attempts failed the structure check (status v2_failed, cached and not retried)."""
    tid = task["task_id"]
    path = os.path.join(dot_dir, f"{tid}.pseudo.dot")
    meta_path = os.path.join(dot_dir, f"{tid}.pseudo.meta.json")
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        if meta["status"] == "ok":
            with open(path, encoding="utf-8") as f:
                return f.read(), meta
        return None, meta
    src, _ = langs(direction)
    base = build_prompt(code_dot, src)
    attempts, prompt = [], base
    result = None
    for k in range(1 + MAX_REGEN):
        resp, rec = chat(prompt, log_path, {"stage": "v2_pseudo", "direction": direction,
                                            "task_id": tid, "attempt": k},
                         num_predict=PSEUDO_NUM_PREDICT)
        cand = extract_dot(resp)
        reason = check(code_dot, cand)
        attempts.append({"attempt": k, "reason": reason, "seconds": rec["seconds"],
                         "prompt_tokens": rec["prompt_tokens"], "output_tokens": rec["output_tokens"],
                         "done_reason": rec["done_reason"]})
        if not reason:
            result = cand
            break
        if rec["done_reason"] == "length":
            reason = f"output cut off at {PSEUDO_NUM_PREDICT} tokens; " + reason
        new_prompt = base + RETRY.format(reason=reason)
        if new_prompt == prompt:   # greedy decoding would repeat the same answer
            break
        prompt = new_prompt
    meta = {"task_id": tid, "status": "ok" if result else "v2_failed", "attempts": attempts,
            "calls": len(attempts), "seconds": round(sum(a["seconds"] for a in attempts), 1)}
    if result:
        with open(path, "w", encoding="utf-8") as f:
            f.write(result)
    else:
        with open(os.path.join(dot_dir, f"{tid}.pseudo.rejected.txt"), "w", encoding="utf-8") as f:
            f.write(cand or resp)
    write_json(meta_path, meta)
    print(f"[v2] {tid}: {meta['status']} after {len(attempts)} call(s)", flush=True)
    return result, meta
