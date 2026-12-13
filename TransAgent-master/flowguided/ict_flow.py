"""Initial Code Translator variants and their evaluation.

v0: the repo's ICT prompt, built by the repo's own PromptDefine.Code2CodeTrans_inputOutput with the
    same example selection, test cases and method signature as Main (inputOutput stage).
v1: the same prompt plus the code-flowchart DOT (V1) of the example and of the task.
v2: the same prompt plus the pseudocode-flowchart DOT (V2).
v1/v2 also ask for a `// BLOCK_k` comment at the start of each block, and say that the source code
is the authoritative reference. Everything else (wording, test block, one-shot style) is unchanged.

Evaluation is the repo's: Main.responseDeal extracts the function, then Compile_and_Run compiles
and runs it on the task's stored tests exactly as Main's inputOutput stage does.
"""
import copy
import os
import re
import traceback

from common import comment_tag, langs, main_like, pipeline

FLOW_HEADER = {
    "v1": "The flowchart below, in DOT format, shows the control flow of the `{source_Lan} Code`: each node is one block of the code (`BLOCK_k`), and the edges show how control moves between the blocks.",
    "v2": "The flowchart below, in DOT format, shows the control flow of the `{source_Lan} Code`: each node is one block of the code (`BLOCK_k`) described in natural language, and the edges show how control moves between the blocks.",
}

INSTRUCTION = "## Translate the `{source_Lan} Code` into the equivalent {target_Lan} function code (only one equivalent function), and ensure the translated function code can pass all given test cases. The `{source_Lan} Code` is the authoritative reference; the flowchart only helps with its structure and meaning. At the start of each block in the translated code, add a comment `{c} BLOCK_k` naming the matching flowchart node. NOTE: The translated {target_Lan} function Code should use  ``{ms}`` as method name (Include the necessary import statement), and be wrapped within ``` ```!!! ##"

TEMPLATE = """
### Example
{source_Lan} Code is as follows:
{source_example}

{header}
```dot
{dot_example}
```

Given the Test Cases:
{Input_output_example}

{instruction_example}
## Output:
```{target_Lan}
{target_example}
```

### Task
{source_Lan} Code is as follows:
{To_be_translated}

{header}
```dot
{dot}
```

Given the Test Cases:
{Input_output}

{instruction}
## Output:
"""

# DOTs of the repo's one-shot example (`f_gold`, from handcraftPrompt.*_trans_code_example)
EXAMPLE_DOT = {
    ("python", "v1"): 'digraph FlowChart {\n  BLOCK_0 [shape=ellipse, label="def f_gold ( x ) :"];\n  BLOCK_1 [shape=box, label="return ( - ( ~ x ) ) ;"];\n  END [shape=Msquare, label="End"];\n  BLOCK_0 -> BLOCK_1;\n  BLOCK_1 -> END;\n}',
    ("cpp", "v1"): 'digraph FlowChart {\n  BLOCK_0 [shape=ellipse, label="int f_gold ( int x ) \\{"];\n  BLOCK_1 [shape=box, label="return ( - ( ~ x ) );"];\n  END [shape=Msquare, label="End"];\n  BLOCK_0 -> BLOCK_1;\n  BLOCK_1 -> END;\n}',
    ("java", "v1"): 'digraph FlowChart {\n  BLOCK_0 [shape=ellipse, label="static int f_gold ( int x ) \\{"];\n  BLOCK_1 [shape=box, label="return ( - ( ~ x ) ) ;"];\n  END [shape=Msquare, label="End"];\n  BLOCK_0 -> BLOCK_1;\n  BLOCK_1 -> END;\n}',
    ("python", "v2"): 'digraph FlowChart {\n  BLOCK_0 [shape=ellipse, label="Define function `f_gold` with parameter `x`"];\n  BLOCK_1 [shape=box, label="Return the negation of the bitwise NOT of `x` (this equals `x + 1` for integers)"];\n  END [shape=Msquare, label="End"];\n  BLOCK_0 -> BLOCK_1;\n  BLOCK_1 -> END;\n}',
    ("cpp", "v2"): 'digraph FlowChart {\n  BLOCK_0 [shape=ellipse, label="Define function `f_gold` returning an integer (`int`), with parameter `x` (an integer)"];\n  BLOCK_1 [shape=box, label="Return the negation of the bitwise NOT of `x` (this equals `x + 1` for integers)"];\n  END [shape=Msquare, label="End"];\n  BLOCK_0 -> BLOCK_1;\n  BLOCK_1 -> END;\n}',
}
EXAMPLE_DOT[("java", "v2")] = EXAMPLE_DOT[("cpp", "v2")].replace("`int`", "`int`, static")

TARGET_EXAMPLE = {
    "java": "// BLOCK_0\nstatic int f_gold ( int x ) {\n  // BLOCK_1\n  return ( - ( ~ x ) ) ;\n}",
    "cpp": "// BLOCK_0\nint f_gold ( int x ) {\n  // BLOCK_1\n  return ( - ( ~ x ) );\n}",
    "python": "# BLOCK_0\ndef f_gold ( x ) :\n    # BLOCK_1\n    return ( - ( ~ x ) ) ;",
}


def build_prompt(task, direction, variant, dot=None):
    M = pipeline()
    import handcraftPrompt
    m = main_like(direction)
    src, tgt = langs(direction)
    ms = task["target_method_signature"].strip()
    source_example, target_example, ms_example = m.ExampleSelection("inputOutput")
    io_example = handcraftPrompt.Input_output_example
    io = "".join(task["input_output_value"]).strip("\n")
    code = task["source_code_str"].strip("\n")
    if variant == "v0":   # the repo's prompt, built by the repo's code
        return m.promptSelect.Code2CodeTrans_inputOutput(src, tgt, code, ms, io, source_example.strip("\n"),
                                                         io_example.strip("\n"), ms_example, target_example.strip("\n"))
    S, T, c = src.capitalize(), tgt.capitalize(), comment_tag(tgt)
    header = FLOW_HEADER[variant].format(source_Lan=S)
    return TEMPLATE.format(
        source_Lan=S, target_Lan=T, source_example=source_example.strip("\n"), header=header,
        dot_example=EXAMPLE_DOT[(src, variant)], Input_output_example=io_example.strip("\n"),
        instruction_example=INSTRUCTION.format(source_Lan=S, target_Lan=T, c=c, ms=ms_example),
        target_example=TARGET_EXAMPLE[tgt], To_be_translated=code, dot=dot.strip(), Input_output=io,
        instruction=INSTRUCTION.format(source_Lan=S, target_Lan=T, c=c, ms=ms))


def block_compliance(response, ms, expected_ids):
    """Share of the flowchart's blocks named by a BLOCK_k comment in the answer's code."""
    blocks = re.findall(r"```(.*?)```", response, re.DOTALL) or [response]
    code = next((b for b in blocks if ms.replace("_", "").lower() in b.replace("_", "").lower()), blocks[0])
    found = {int(k) for k in re.findall(r"BLOCK_?(\d+)", code)}
    exp = set(expected_ids)
    return {"expected": sorted(exp), "found": sorted(found & exp), "extra": sorted(found - exp),
            "compliance": round(len(found & exp) / len(exp), 3) if exp else None}


def evaluate(task, response, direction):
    """Main's inputOutput-stage scoring, unchanged. Returns a dict of outcome fields."""
    M = pipeline()
    from Compile_and_Run_testInputs import Compile_and_Run
    m = main_like(direction)
    _, tgt = langs(direction)
    ms = task["target_method_signature"].strip()
    import_info, code = m.responseDeal(response, tgt, ms)
    out = {"import_info": import_info, "trans_code": code}
    if len(code) == 0:
        return dict(out, compileResult=None, testResult="NoMatchCode", state=None, iof=None,
                    error_type="no_code", detail="no function with the target name in the answer")
    data = copy.deepcopy(task)
    data["target_code_shell"] = import_info + "\n" + data["target_code_shell"]
    data["trans_code"] = code
    try:
        cr = Compile_and_Run(tgt, "manually", "inputOutput")
        err_n, err_fn, _, err_msg = cr.mainStart(data, "compileRepair", boolStrategy=True)
        if err_n == 0:
            state, _, _, iof, _, _, src_msg, trans_msg, _ = cr.mainStart(data, "runRepair", boolStrategy=True)
            if len(iof) == 0:
                tr = 1
            elif iof in ["NOTEQUAL", "INST_ERROR"]:
                tr = iof
            else:
                tr = 0
            if tr == 1:
                et = "pass"
            elif state == "RunTimeERROR" or (state == "Others" and iof == "ERROR"):
                et = "runtime_error"          # exception, crash, timeout or no output
            elif state == "LogicERROR" or iof == "NOTEQUAL":
                et = "wrong_output"
            else:
                et = "other"                  # INST_ERROR: the instrumented source itself failed
            detail = f"STATE={state} IOF={iof if isinstance(iof, str) else 'block-diff'}\n--- translated program output ---\n{str(trans_msg)[:3000]}"
            return dict(out, compileResult=1, testResult=tr, state=state,
                        iof=iof if isinstance(iof, str) else "block-diff", error_type=et, detail=detail)
        return dict(out, compileResult=0, testResult=0, state=None, iof=None, error_type="compile_error",
                    detail=f"errors={err_n}\n{str(err_msg)[:3000]}\n--- marked function ---\n{str(err_fn)[:3000]}")
    except Exception:
        return dict(out, compileResult=None, testResult=0, state=None, iof=None, error_type="harness_error",
                    detail=traceback.format_exc()[-3000:])
