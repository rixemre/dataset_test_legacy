"""Shared pieces of the flow-guided ICT pilot: paths, the (unchanged) TransAgent pipeline import,
the Ollama client, benchmark loading and pilot task selection.

Everything here runs inside WSL. The patched TransAgent working copy lives in ~/transagent
(see live_run/scripts/setup_workdir.sh); its modules are imported, never edited.
"""
import json
import os
import random
import sys
import time
import types
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DATA_DIR = os.path.join(REPO, "Code-CodeTranslation", "CodeTransInputOutput", "manually")
PAPER_OUT = os.path.join(REPO, "Code-CodeTranslation", "manually")
WORK = os.path.expanduser(os.environ.get("TRANSAGENT_WORK", "~/transagent"))
PIPE = os.path.join(WORK, "CodeTranslation", "CodeTranslation")
FGWORK = os.path.join(WORK, "flowguided_work")  # Joern scratch: its commands break on paths with spaces

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = "deepseek-coder:6.7b-instruct"
NUM_CTX = 6144          # same as the user's earlier TransAgent run (Ollama runner -c 6144, 29 Nov); set explicitly for every variant
NUM_PREDICT = 1024      # same as the repo's max_new_tokens
SEED = 42               # pilot task sampling
TOKENIZER = "deepseek-coder, BOS and lone non-ASCII bytes banned in output"   # see tokfix.py; the run in results/pilot used Ollama's "default" pre-tokenizer

ALIASES = {"py2java": "python2java", "python2java": "python2java", "cpp2java": "cpp2java",
           "java2python": "java2python", "j2py": "java2python", "py2cpp": "python2cpp",
           "python2cpp": "python2cpp", "java2cpp": "java2cpp", "cpp2python": "cpp2python"}


def norm_direction(d):
    key = d.strip().lower()
    if key not in ALIASES:
        raise SystemExit(f"unknown direction {d!r}; use one of {sorted(set(ALIASES))}")
    return ALIASES[key]


def langs(direction):
    src, tgt = direction.split("2")
    return src, tgt


def comment_tag(lang):
    return "#" if lang == "python" else "//"


# ---------------------------------------------------------------- pipeline import
_M = None


def pipeline():
    """Import main_run_repair_testInputs from the patched working copy, with the heavy model
    libraries it imports but never uses on this path replaced by empty stubs (same as
    live_run/scripts/run_transagent.py)."""
    global _M
    if _M is not None:
        return _M
    os.chdir(WORK)
    if PIPE not in sys.path:
        sys.path.insert(0, PIPE)

    def stub(name, **attrs):
        m = types.ModuleType(name)
        m.__dict__.update(attrs)
        m.__getattr__ = lambda attr: type(attr, (), {})
        sys.modules[name] = m

    class PromptTemplate:  # langchain's f-string PromptTemplate == str.format
        def __init__(self, template, input_variables):
            self.template = template

        def format(self, **kw):
            return self.template.format(**kw)

    for n in ["torch", "transformers", "openai", "langchain", "langchain.llms",
              "langchain.chat_models", "langchain.schema"]:
        stub(n)
    stub("langchain.prompts", PromptTemplate=PromptTemplate)
    import Dataloader
    for missing in ("transCoder_st", "codeFuse"):
        if not hasattr(Dataloader, missing):
            setattr(Dataloader, missing, None)
    import main_run_repair_testInputs as M
    _M = M
    return M


def main_like(direction):
    """A Main instance without running Main.__init__ (which would load a model and start a run):
    enough state for its helper methods (ExampleSelection, responseDeal, fileWrite)."""
    M = pipeline()
    src, tgt = langs(direction)
    obj = object.__new__(M.Main)
    obj.source_lang, obj.target_lang = src, tgt
    obj.toolUse = M.definedTool()
    obj.promptSelect = M.PromptDefine()
    obj.dataset_name = "manually"
    return obj


# ---------------------------------------------------------------- data
def task_id(d):
    return os.path.splitext(d["source_Lan"].split("###")[-1])[0]


def load_tasks(direction):
    """Benchmark rows exactly as Main loads them for the inputOutput stage (comment removal and the
    same skip filter), first occurrence of each source file only."""
    M = pipeline()
    tool = M.definedTool()
    src, _ = langs(direction)
    rows, seen = [], set()
    with open(os.path.join(DATA_DIR, f"{direction}_data.jsonl"), encoding="utf-8") as f:
        for line in f:
            cont = json.loads(line.strip())
            if src == "python":
                cont["source_code_str"] = tool.remove_comments_python(cont["source_code_str"])
            else:
                cont["source_code_str"] = tool.remove_comments_java_cpp(cont["source_code_str"])
            if (("TAG" in cont and "ERROR_" in cont["TAG"]) or "input_output_value" not in cont
                    or "runFailed" in cont["input_output_value"] or len(cont["input_output_value"]) == 0
                    or "target_code_shell" not in cont or "runFailed" in cont["target_code_shell"]
                    or "source_code_shell" not in cont or "runFailed" in cont["source_code_shell"]):
                continue
            if cont["source_Lan"] in seen:
                continue
            seen.add(cont["source_Lan"])
            cont["task_id"] = task_id(cont)
            rows.append(cont)
    ids = [r["task_id"] for r in rows]
    assert len(ids) == len(set(ids)), "task ids are not unique"
    return rows


def pilot_ids(direction, n=30, seed=SEED):
    """Random pilot tasks (seed 42), saved once to flowguided/pilot_ids_<direction>.json and reused."""
    path = os.path.join(HERE, f"pilot_ids_{direction}.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)["ids"]
    ids = [t["task_id"] for t in load_tasks(direction)]
    chosen = random.Random(seed).sample(ids, n)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"direction": direction, "seed": seed, "n": n, "eligible": len(ids),
                   "method": "random.Random(seed).sample(eligible task ids in file order, n)",
                   "ids": chosen}, f, indent=2)
    return chosen


def paper_ict(direction):
    """The authors' saved ICT (inputOutput) results: task_id -> testResult."""
    path = os.path.join(PAPER_OUT, f"{direction}-out", "deepseek_7B_inputOutput.jsonl")
    res = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                res.setdefault(task_id(d), d.get("testResult"))
    return res


# ---------------------------------------------------------------- Ollama
_CLIENT = None


def client():
    global _CLIENT
    if _CLIENT is None:
        from tokfix import Client
        _CLIENT = Client(OLLAMA_URL, MODEL, NUM_CTX)
    return _CLIENT


def chat(prompt, log_path, meta, num_predict=NUM_PREDICT):
    """One deterministic call (temperature 0, seed 0, num_ctx NUM_CTX), with the model's correct
    tokenization (tokfix.py). Appends prompt, response and token counts to log_path. Only network failures are retried."""
    last = None
    for attempt in range(3):
        t0 = time.time()
        try:
            out = client().complete(prompt, num_predict, timeout=3600)
            break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = e
            print(f"[ollama] network error ({e}); retrying in 30s", flush=True)
            time.sleep(30)
    else:
        raise RuntimeError(f"Ollama unreachable: {last}")
    resp = out["content"]
    rec = dict(meta, seconds=round(time.time() - t0, 1), prompt_tokens=out["prompt_tokens"],
               output_tokens=out["output_tokens"], done_reason=out["done_reason"],
               prompt_chars=len(prompt), num_ctx=NUM_CTX, tokenizer=TOKENIZER)
    rec["near_ctx_limit"] = bool(rec["prompt_tokens"] and rec["prompt_tokens"] + num_predict > NUM_CTX)
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as f:
        json.dump(dict(rec, prompt=prompt, response=resp), f, ensure_ascii=False)
        f.write("\n")
    print(f"[ollama] {meta.get('stage')} {meta.get('task_id')} {rec['seconds']}s "
          f"in={rec['prompt_tokens']} out={rec['output_tokens']}", flush=True)
    return resp, rec


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)
