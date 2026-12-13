"""V1: a code flowchart (Graphviz DOT) of the source function, built from TransAgent's own block split.

Blocks come from the repo's Code Aligner code, unchanged: Main.fileWrite writes the source program,
BasicBlock.dotGeneration runs Joern (joern-parse + joern-export --repr cfg) and returns the method's
CFG, BasicBlock.iterate_graph + BasicBlockSplit tag every line with its BLOCKn number. These are the
same three calls BasicBlock.mainStart makes for the Code Aligner, so block numbers match it exactly
(they start at 0: BLOCK0 is the function signature).

Here we add: one node per block (labelled with the block's source lines), edges lifted from the
CFG to block level, END for the method exit, and yes/no on two-way branches. Joern's exported CFG
edges carry no true/false labels, so the branch direction is inferred from line order: of a
condition's two successors, the one that starts first after the condition is the "yes" (body / then)
branch, except when the body is only `break`/`continue` (no CFG node of its own): then "yes" is
the successor outside the enclosing loop (break) or its header (continue); for a condition whose only backward successor is the loop start (do-while) that one is "yes".
"""
import contextlib
import json
import os
import re
import subprocess
import time

from common import FGWORK, comment_tag, langs, main_like, pipeline, write_json

SUB = re.compile(r"<SUB>(\d+)</SUB>")
TAIL = re.compile(r"(?:\s*(?:#|//)\s*BLOCK\S*)+\s*$")


class DotError(Exception):
    pass


def escape_label(text):
    out = text.replace("\\", "\\\\").replace('"', '\\"')
    for ch in "<>{}|":
        out = out.replace(ch, "\\" + ch)
    return out


@contextlib.contextmanager
def fd_redirect(path):
    """Send Joern's console output (subprocess writes to fd 1/2) to a log file."""
    with open(path, "a") as log:
        saved = os.dup(1), os.dup(2)
        os.dup2(log.fileno(), 1)
        os.dup2(log.fileno(), 2)
        try:
            yield
        finally:
            os.dup2(saved[0], 1)
            os.dup2(saved[1], 2)
            os.close(saved[0])
            os.close(saved[1])


def node_line(graph, n):
    m = SUB.search(graph.get_node(n).attr.get("label") or "")
    return int(m.group(1)) if m else None


def node_kind(graph, n):
    lab = (graph.get_node(n).attr.get("label") or "").lstrip("(")
    return lab.split(",", 1)[0]


def build(task, direction):
    """Return (dot_text, meta). Raises DotError when Joern gives no CFG for the method."""
    M = pipeline()
    import BasicBlock  # from the working copy, imported by pipeline()

    src, _ = langs(direction)
    work = os.path.join(FGWORK, "cfg", direction, f"{task['task_id']}_{int(time.time() * 1000)}")
    os.makedirs(work)
    code_path = main_like(direction).fileWrite(task, work)   # Main.fileWrite, as the Code Aligner does
    sig = task["source_method_signature"].split(" ")[-1].strip()
    try:
        with fd_redirect(os.path.join(work, "joern.log")):
            graph = BasicBlock.dotGeneration(code_path, sig)
    except subprocess.CalledProcessError as e:
        raise DotError(f"joern failed: {e}")
    if graph is None:
        raise DotError("joern produced no CFG for the method")
    block_nodes = BasicBlock.iterate_graph(graph)
    annotated = BasicBlock.BasicBlockSplit(code_path, graph, block_nodes)

    # --- line -> block id, read back from the Code Aligner's annotated program
    tag = f" {comment_tag(src)} "
    sep = f"{tag} ----"
    lines = [l for l in annotated.split("\n") if l != sep]   # lines[i] is file line i (lines[0] = pad)
    line_block, line_code = {}, {}
    for i, l in enumerate(lines):
        m = TAIL.search(l)
        if not m:
            continue
        ids = re.findall(r"BLOCK(\d+)", m.group(0))
        if ids:
            line_block[i] = int(ids[0])
            line_code[i] = l[:m.start()].strip()
    if not line_block:
        raise DotError("no BLOCK tags in the annotated source")
    blocks = {}
    for i, b in line_block.items():
        blocks.setdefault(b, []).append(i)

    # --- CFG nodes -> blocks
    exit_nodes = {n for n in graph.nodes() if node_kind(graph, n) == "METHOD_RETURN"}
    entry_nodes = [n for n in graph.nodes() if node_kind(graph, n) == "METHOD"]

    def nblock(n):
        if n in exit_nodes:
            return "END"
        ln = node_line(graph, n)
        return line_block.get(ln) if ln is not None else None

    succ = {}
    for u in graph.nodes():
        bu = nblock(u)
        if bu is None or bu == "END":
            continue
        stack, seen = list(graph.successors(u)), set()
        while stack:                                   # walk through nodes on untagged lines
            w = stack.pop()
            if w in seen:
                continue
            seen.add(w)
            bw = nblock(w)
            if bw is None:
                stack.extend(graph.successors(w))
            elif bw != bu:
                succ.setdefault(bu, set()).add(bw)

    # one-block loop bodies loop back onto themselves (an edge into a merge node of the same block)
    selfloop = {nblock(u) for u, w in graph.edges()
                if nblock(u) not in (None, "END") and nblock(u) == nblock(w) and graph.in_degree(w) >= 2}
    entry_block = nblock(entry_nodes[0]) if entry_nodes else min(blocks)
    with open(code_path, encoding="utf-8") as f:
        file_lines = [""] + f.read().split("\n")          # file_lines[i] is line i
    fn_first, fn_last = min(line_block), max(line_block)

    # a block is a condition when its branching CFG node sits on an if/for/while/... line;
    # branches inside one statement (comprehensions, and/or, ?:) do not make it a condition
    cond_line = {}
    for n in graph.nodes():
        b = nblock(n)
        ln = node_line(graph, n)
        if (b not in (None, "END") and graph.out_degree(n) >= 2
                and COND.match(file_lines[ln] if ln and ln < len(file_lines) else "")):
            cond_line[b] = max(cond_line.get(b, 0), ln)

    first = {b: min(ls) for b, ls in blocks.items()}
    first["END"] = 10 ** 9
    label_of = {b: "\\n".join(escape_label(line_code[i]) for i in sorted(ls)) for b, ls in blocks.items()}

    # C/C++/Java range-based for: Joern's C frontend gives its header no CFG node, so the header line
    # belongs to no block and "next element?" is decided at the end of the body. Add a LOOP_<line>
    # decision node for it (outside the BLOCK numbering) and route the loop through it.
    loops = []
    if src in ("cpp", "java"):
        tagged = set(line_block)
        for h in range(fn_first, fn_last + 1):
            if h not in tagged and is_range_for(file_lines[h]):
                loops.append((h, body_end(file_lines, h)))
    loop_yes = {}
    for h, e in sorted(loops, reverse=True):                 # innermost first
        body = {x for x in first if x != "END" and h < first[x] <= e}
        if not body:
            continue
        entry = min(body, key=lambda x: first[x])
        L = f"LOOP_{h}"
        exits = set()
        for u in list(succ):
            outs = {t for t in succ[u] if t not in body and t != L}
            if u in body and outs and (entry in succ[u] or (u == entry and u in selfloop)):  # end of an iteration
                succ[u] -= {entry} | outs
                succ[u].add(L)
                exits |= outs
        for u in list(succ):
            if u not in body and u != L and entry in succ[u]:   # entering the loop
                succ[u].discard(entry)
                succ[u].add(L)
        if not exits:
            after = sorted((x for x in first if first[x] > e), key=lambda x: first[x])
            exits = {after[0] if after else "END"}
        succ[L] = {entry} | exits
        first[L] = h
        cond_line[L] = h
        label_of[L] = escape_label(file_lines[h].strip())
        loop_yes[L] = entry

    edges, labelled, unlabelled = [], 0, 0
    for b in sorted(succ, key=lambda x: first[x]):
        targets = sorted(succ[b], key=lambda x: first[x])
        yes = no = None
        if b in cond_line and len(targets) == 2:
            if str(b).startswith("LOOP_"):
                yes = loop_yes[b]
                no = targets[1] if targets[0] == yes else targets[0]
            else:
                cl = cond_line[b]
                fwd = [t for t in targets if first[t] > cl]
                back = [t for t in targets if first[t] <= cl]
                if DO_WHILE.match(file_lines[cl]) and len(back) == 1 and len(fwd) == 1:
                    yes, no = back[0], fwd[0]
                elif fwd:
                    yes = fwd[0]
                    no = targets[1] if targets[0] == yes else targets[0]
                jump, loop = jump_only_body(file_lines, cl), enclosing_loop(file_lines, cl, src)
                if jump and loop:
                    h, e = loop
                    if jump == "break":
                        hit = [t for t in targets if not h <= first[t] <= e]
                    else:
                        hit = [t for t in targets if first[t] == h]
                    if len(hit) == 1:
                        yes = hit[0]
                        no = targets[1] if targets[0] == yes else targets[0]
        if yes is not None:
            edges += [(b, yes, "yes"), (b, no, "no")]
            labelled += 1
            continue
        if b in cond_line:
            unlabelled += 1
        edges += [(b, t, "") for t in targets]

    def nid(b):
        return b if isinstance(b, str) else f"BLOCK_{b}"

    out = ["digraph FlowChart {"]
    for b in sorted(label_of, key=lambda x: (first[x], str(x))):
        shape = "ellipse" if b == entry_block else ("diamond" if b in cond_line else "box")
        out.append(f'  {nid(b)} [shape={shape}, label="{label_of[b]}"];')
    out.append('  END [shape=Msquare, label="End"];')
    for u, v, lab in edges:
        out.append(f"  {nid(u)} -> {nid(v)}" + (f' [label="{lab}"]' if lab else "") + ";")
    out.append("}")
    dot = "\n".join(out) + "\n"
    trivial = {"", "{", "}", "};", "else", "else:", "else {", "} else {"}
    untagged = [file_lines[i].strip() for i in range(fn_first, fn_last + 1)
                if i not in line_block and file_lines[i].strip() not in trivial]
    meta = {"task_id": task["task_id"], "blocks": len(blocks), "block_ids": sorted(blocks),
            "loop_nodes": [f"LOOP_{h}" for h, _ in loops], "edges": len(edges),
            "diamonds": len(cond_line), "branches_labelled": labelled, "branches_unlabelled": unlabelled,
            "entry_block": entry_block, "untagged_lines": untagged, "joern_dir": work}
    return dot, meta


COND = re.compile(r"^\s*(\}\s*)?(else\s+if|if|elif|while|for|foreach|switch|do|case|default|try|except|catch)\b")
DO_WHILE = re.compile(r"^\s*\}?\s*while\s*\(.*\)\s*;\s*$")


def jump_only_body(file_lines, cl):
    """'break'/'continue' when that is the whole body of the `if` on line cl, else None."""
    jump = r"(break|continue)\s*;?\s*\}?\s*$"
    if not re.match(r"\s*(\}\s*)?(else\s+if|if|elif)\b", file_lines[cl]):
        return None
    m = re.search(r"[:){]\s*" + jump, file_lines[cl])
    if not m:
        rest = [l.strip() for l in file_lines[cl + 1:] if l.strip() not in ("", "{")]
        m = re.match(jump, rest[0]) if rest else None
    return m.group(1) if m else None


def enclosing_loop(file_lines, cl, src):
    """(header line, last line) of the innermost loop around line cl."""
    indent = lambda l: len(l) - len(l.lstrip())
    for h in range(cl - 1, 0, -1):
        if not re.match(r"\s*(for|while)\b", file_lines[h]):
            continue
        if src == "python":
            e = h
            for j in range(h + 1, len(file_lines)):
                if file_lines[j].strip():
                    if indent(file_lines[j]) <= indent(file_lines[h]):
                        break
                    e = j
        else:
            e = body_end(file_lines, h)
        if e >= cl:
            return h, e
    return None


def is_range_for(line):
    t = line.strip()
    if not re.match(r"for\s*\(", t):
        return False
    inside = t[t.find("(") + 1:t.rfind(")")]
    return ";" not in inside and re.search(r"(?<!:):(?!:)", inside) is not None


def body_end(file_lines, h):
    """Last line of the loop body that starts on line h (brace matching, or the next statement)."""
    depth, opened = 0, False
    for j in range(h, len(file_lines)):
        s = re.sub(r"'(\\.|[^'])'|\"(\\.|[^\"])*\"", "", file_lines[j])   # ignore braces in literals
        for ch in s:
            if ch == "{":
                depth += 1
                opened = True
            elif ch == "}":
                depth -= 1
                if opened and depth == 0:
                    return j
        if not opened and j > h and s.strip():
            return j
    return len(file_lines) - 1


def validate(dot_text):
    """True/'' if Graphviz renders it; else False/error text."""
    r = subprocess.run(["dot", "-Tsvg"], input=dot_text, capture_output=True, text=True)
    return r.returncode == 0, r.stderr.strip()


def ensure_code_dot(task, direction, dot_dir):
    """Cached V1 DOT: dot_dir/<task>.code.dot (+ .code.meta.json). Returns (dot_text, meta) or
    (None, meta) when generation failed (the failure is recorded and not retried)."""
    path = os.path.join(dot_dir, f"{task['task_id']}.code.dot")
    meta_path = os.path.join(dot_dir, f"{task['task_id']}.code.meta.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            dot = f.read()
        with open(meta_path, encoding="utf-8") as f:
            return dot, json.load(f)
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            return None, json.load(f)
    os.makedirs(dot_dir, exist_ok=True)
    t0 = time.time()
    try:
        dot, meta = build(task, direction)
        ok, err = validate(dot)
        meta.update(valid=ok, validate_error=err, seconds=round(time.time() - t0, 1), status="ok" if ok else "invalid")
    except DotError as e:
        dot, meta = None, {"task_id": task["task_id"], "status": "dot_failed", "error": str(e),
                           "seconds": round(time.time() - t0, 1)}
    if dot is not None and not meta["valid"]:
        meta["status"] = "dot_failed"
        meta["error"] = "graphviz: " + meta["validate_error"]
        with open(path.replace(".code.dot", ".code.invalid.dot"), "w", encoding="utf-8") as f:
            f.write(dot)
        dot = None
    if dot is not None:
        os.makedirs(dot_dir, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(dot)
    write_json(meta_path, meta)
    print(f"[dot] {task['task_id']}: {meta['status']} ({meta.get('blocks', '-')} blocks, {meta['seconds']}s)", flush=True)
    return dot, meta
