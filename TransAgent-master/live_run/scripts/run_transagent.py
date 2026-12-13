"""Runs the TransAgent pipeline from the repo unchanged, with the HuggingFace/CUDA model swapped
for the same model (deepseek-coder-6.7b-instruct) served by a local Ollama on CPU.

usage: python run_transagent.py <task> <stage> [<stage> ...]
  stages: inputOutput  inputOutput_compilationCheck_our  inputOutput_runCheckTestFG_Refine
          inputOutput_runCheckTestFG_Further
"""
import json
import os
import sys
import time
import types
import urllib.request

WORK = os.path.expanduser("~/transagent")
os.chdir(WORK)
sys.path.insert(0, os.path.join(WORK, "CodeTranslation/CodeTranslation"))


# --- stubs for heavy imports the pipeline never uses on this path (torch/transformers/langchain/openai)
def stub(name, **attrs):
    m = types.ModuleType(name)
    m.__dict__.update(attrs)
    m.__getattr__ = lambda attr: type(attr, (), {})
    sys.modules[name] = m
    return m


class PromptTemplate:  # langchain's f-string PromptTemplate == str.format
    def __init__(self, template, input_variables):
        self.template = template

    def format(self, **kw):
        return self.template.format(**kw)


for n in ["torch", "transformers", "openai", "langchain", "langchain.llms",
          "langchain.chat_models", "langchain.schema"]:
    stub(n)
stub("langchain.prompts", PromptTemplate=PromptTemplate)


# --- Ollama-backed model with the same generate() interface as HuggingfaceModel
OLLAMA_MODEL = "deepseek-coder:6.7b-instruct"
LOG = os.path.join(WORK, "llm_calls.jsonl")


class OllamaModel:
    def __init__(self, model_name_or_path, model_type):
        self.model_type = model_type

    def generate(self, query, return_input=False, skip_special_tokens=True, do_sample=False,
                 temperature=0, max_new_tokens=1024):
        body = {"model": OLLAMA_MODEL, "stream": False,
                "messages": [{"role": "user", "content": query}],
                "options": {"temperature": 0, "seed": 0, "num_predict": max_new_tokens,
                            "num_ctx": 6144}}
        t = time.time()
        req = urllib.request.Request("http://127.0.0.1:11434/api/chat",
                                     data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=1800) as r:
            out = json.load(r)
        resp = out["message"]["content"]
        dt = time.time() - t
        with open(LOG, "a", encoding="utf-8") as f:
            json.dump({"stage": STAGE, "seconds": round(dt, 1),
                       "prompt_tokens": out.get("prompt_eval_count"),
                       "output_tokens": out.get("eval_count"),
                       "prompt": query, "response": resp}, f)
            f.write("\n")
        print(f"[ollama] {dt:.0f}s  in={out.get('prompt_eval_count')} out={out.get('eval_count')}",
              flush=True)
        return resp


import Dataloader  # noqa: E402  (published Dataloader lacks two names main imports but never uses)
for _missing in ("transCoder_st", "codeFuse"):
    if not hasattr(Dataloader, _missing):
        setattr(Dataloader, _missing, None)

import main_run_repair_testInputs as M  # noqa: E402

M.HuggingfaceModel = OllamaModel

task, stages = sys.argv[1], sys.argv[2:]
src, tgt = task.split("2")
M.source_lang, M.target_lang = src, tgt
M.output_path = os.path.join("./CodeTranslation/CodeTranslation", "manually", task + "-out")
os.makedirs(M.output_path, exist_ok=True)
for STAGE in stages:
    print(f"\n===== {task} :: {STAGE} =====", flush=True)
    t0 = time.time()
    M.Main(src, tgt, "deepseek_7B", STAGE, "manually", "_our" in STAGE)
    print(f"===== done {STAGE} in {time.time() - t0:.0f}s =====", flush=True)
