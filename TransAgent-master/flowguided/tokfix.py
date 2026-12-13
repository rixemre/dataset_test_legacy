"""Correct DeepSeek-Coder tokenization for the Ollama model.

Ollama's deepseek-coder GGUF has no `tokenizer.ggml.pre` entry, so llama.cpp falls back to the
"default" pre-tokenizer ("GENERATION QUALITY WILL BE DEGRADED!") and splits code differently from
the tokenizer the model was trained with. The weights, vocabulary and merges are fine, so prompts
are tokenized here with the right pre-tokenizer rules (llama.cpp's "deepseek-coder") and sent as
token ids to the llama-server process that Ollama itself runs. System prompt, template, context
size and greedy decoding stay exactly as in Ollama's /api/chat.

Second defect: this quantized model sometimes emits the invisible BOS token in the middle of an
answer where " }" belongs (probability ~1.0), which drops a brace or ends the answer early. The
authors' fp16 outputs show no trace of it (0/210 with unbalanced braces), so BOS is banned during
generation. At the same spots the runner-up is often a lone non-ASCII byte (shown as U+FFFD), so
the 128 single-byte tokens >= 0x80 are banned too; the intended token comes next. Answers that
never contained these tokens are unaffected.
"""
import functools
import json
import re
import subprocess
import time
import unicodedata
import urllib.request

BOS = 32013


def _post(url, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def _cat(letter):
    return lambda c: unicodedata.category(c)[0] == letter


def _runs(cls):
    r"""matches of \s?X+ for the character class X"""
    def find(s):
        i = 0
        while i < len(s):
            j = i + 1 if s[i].isspace() and i + 1 < len(s) and cls(s[i + 1]) else i
            if cls(s[j]):
                k = j
                while k < len(s) and cls(s[k]):
                    k += 1
                yield i, k
                i = k
            else:
                i += 1
    return find


def _single(cls):
    return lambda s: ((i, i + 1) for i, c in enumerate(s) if cls(c))


_RULES = (_single(lambda c: c in "\r\n"), _runs(_cat("L")), _runs(_cat("P")), _single(_cat("N")))


def split(text):
    parts = [(text, False)]
    for find in _RULES:
        out = []
        for s, done in parts:
            if done:
                out.append((s, True))
                continue
            pos = 0
            for a, b in find(s):
                if a > pos:
                    out.append((s[pos:a], False))
                out.append((s[a:b], True))
                pos = b
            if pos < len(s):
                out.append((s[pos:], False))
        parts = out
    return [s for s, _ in parts]


class Tokenizer:
    def __init__(self, base_url, model):
        show = _post(f"{base_url}/api/show", {"model": model, "verbose": True}, 300)
        mi = show["model_info"]
        self.system = show.get("system") or ""
        self.vocab = {t: i for i, t in enumerate(mi["tokenizer.ggml.tokens"])}
        self.rank = {tuple(m.split(" ")): i for i, m in enumerate(mi["tokenizer.ggml.merges"])}
        bs = [*range(33, 127), *range(161, 173), *range(174, 256)]
        cs = bs[:]
        for b in range(256):
            if b not in bs:
                cs.append(256 + len(bs) - 188)
                bs.append(b)
        self.b2u = dict(zip(bs, map(chr, cs)))
        self.banned = [BOS] + [self.vocab[self.b2u[b]] for b in range(128, 256) if self.b2u[b] in self.vocab]
        self._bpe = functools.lru_cache(maxsize=50000)(self._bpe_uncached)

    def _bpe_uncached(self, piece):
        w = [self.b2u[b] for b in piece.encode()]
        while len(w) > 1:
            r, i = min((self.rank.get((w[i], w[i + 1]), 1e9), i) for i in range(len(w) - 1))
            if r == 1e9:
                break
            w[i:i + 2] = [w[i] + w[i + 1]]
        return [self.vocab[x] for x in w]

    def encode(self, text):
        return [i for p in split(text) for i in self._bpe(p)]

    def render(self, prompt):
        """The model's Ollama template with its default system prompt."""
        return f"{self.system}\n### Instruction:\n{prompt}\n### Response:\n"


def _server():
    """(port, RSS in MB) of the llama-server process that Ollama runs."""
    out = subprocess.run("ps -C llama-server -o rss=,args=", shell=True, capture_output=True, text=True).stdout
    found = re.findall(r"^\s*(\d+) .*--port (\d+)", out, re.M)
    if len(found) != 1:
        raise ConnectionError(f"expected one llama-server, found {len(found)}")
    return found[0][1], int(found[0][0]) / 1024


class Client:
    MAX_RSS_MB = 9000   # llama-server's prompt cache grows; reload the model between calls above this

    def __init__(self, base_url, model, num_ctx):
        self.base, self.model, self.num_ctx = base_url, model, num_ctx
        self.tok = Tokenizer(base_url, model)

    def load(self, keep_alive="24h"):
        """Load the model (or refresh its timer: Ollama does not see the direct calls below)."""
        _post(f"{self.base}/api/generate", {"model": self.model, "keep_alive": keep_alive,
                                            "options": {"num_ctx": self.num_ctx}}, 1800)

    def complete(self, prompt, num_predict, timeout, fixed=True):
        self.load()
        port, rss = _server()
        if rss > self.MAX_RSS_MB:
            print(f"[ollama] llama-server uses {rss:.0f} MB, reloading the model", flush=True)
            self.load(keep_alive=0)
            for _ in range(60):
                try:
                    _server()
                except ConnectionError:
                    break
                time.sleep(2)
            self.load()
            port, _ = _server()
        url = f"http://127.0.0.1:{port}"
        text = self.tok.render(prompt)
        ids = self.tok.encode(text) if fixed else _post(f"{url}/tokenize", {"content": text, "add_special": False}, 300)["tokens"]
        ids = [BOS] + ids
        if len(ids) >= self.num_ctx:
            raise ValueError(f"prompt has {len(ids)} tokens, context is {self.num_ctx}")
        # same sampling parameters Ollama sends for temperature=0, seed=0
        out = _post(f"{url}/completion", {"prompt": ids, "n_predict": num_predict, "temperature": 0, "seed": 0,
                                          "top_k": 40, "top_p": 0.9, "min_p": 0.0, "repeat_penalty": 1.0,
                                          "cache_prompt": True, "logit_bias": [[t, False] for t in self.tok.banned] if fixed else []}, timeout)
        return {"content": out["content"], "prompt_tokens": len(ids), "output_tokens": out.get("tokens_predicted"),
                "done_reason": "length" if out.get("stop_type") == "limit" else "stop"}
