#!/usr/bin/env python3
"""Prove every Python fence in the book: it runs on Python 3.13 and prints what the page says.

Ported from the java-guide's prove.py (tag `archive/prepare-gate` in that repo). The book claims
output in one grammar, and this script reads that grammar rather than adding any:

  **Output:**                          stdout must equal the block (trailing whitespace per line
                                       and at the end ignored)
  **Output** *(a ValueError…)*         the run must exit non-zero; the block is stdout, then the
  **Output** *(prints `5`, then a NameError)*  traceback. The traceback may be shown whole or
                                       trimmed to its LAST lines (the `NameError: …` line is the
                                       one that carries the claim). Any label word "exception",
                                       "error", "crash", "raise" or "throw" selects this proof
  **Output** *(when you type `36`)*    the backticked values are fed as stdin lines; the terminal
                                       echo of what was typed is removed before comparing
  **Output** *(illustrative …)*        the output varies per run: run only, never compared
  **Output** *(real captured …)*       output from outside the sandbox: needs a sentinel

The sandbox runs `python3 main.py` in `/w` (synapse `execution/infrastructure/recipe.rs`), so a
traceback there names `File "/w/main.py"`. This script runs `main.py` in a temporary directory
and rewrites that directory to `/w` before comparing, so a pasted sandbox traceback proves as is.

Legacy labels. The book was written with `**Output (…):**` and `**Output** (…):`. Both are read
and proved, but a fence that proves under one reports `legacy-label` until the label is
normalised to `**Output** *(…):*`. A mismatch is reported as a mismatch first.

Sentinels on the fence's first line (AGENTS.md C4) change what a fence must do:
  # requires: <dependency> — not runnable in the sandbox     → not run; must still parse
  # expects-exception: <why>                                 → must exit non-zero
  # expects-nondeterministic: <why>                          → run, not compared
  # expects-hang: <why>                                      → must still be running after 5 s;
                                                               what it printed by then must
                                                               equal the Output block

Illegal-by-design lines (AGENTS.md C2): a commented-out line carries a marker,

    # print("Age: " + 36)   # ✗ python: can only concatenate str (not "int") to str

and this script uncomments that one line, runs the program, and requires a non-zero exit with the
quoted text in stderr. "This raises" is then checked, not asserted.

Usage:
    python3 _tooling/prove.py                 # the whole book
    python3 _tooling/prove.py 01-first-steps/03-numbers-and-arithmetic.md
    python3 _tooling/prove.py --json          # machine-readable, for ledger.py

Exit 1 when any fence fails. There is deliberately no --update: a mismatch is a finding about
the book, and the Output block is fixed by hand after deciding which side is wrong.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT = 25
HANG_WAIT = 5
SANDBOX_DIR = "/w"
FURNITURE = {"readme", "claude", "agents", "license", "licence", "contributing",
             "code_of_conduct", "security", "changelog"}

FENCE_OPEN = re.compile(r"^```python\b([^\n]*)$")
# **Output:**  and  **Output** *(…):*  — the java-guide forms, the ones every lesson ends with.
OUTPUT_LABEL = re.compile(r"^\*\*Output(?::\*\*|\*\*\s*\*\((.*)\):\*)\s*$")
# **Output (…):**  and  **Output** (…):  — the book's original spellings, read but flagged.
LEGACY_LABEL = re.compile(r"^\*\*Output(?:\s*\((.*)\):\*\*|\*\*\s*\((.*)\):)\s*$")
SENTINEL = re.compile(r"^\s*#\s*(requires|expects-exception|expects-nondeterministic|expects-hang):\s*(.*)$")
ERROR_MARK = re.compile(r"^(\s*)#\s?(.*?)\s*#\s*✗ python:\s*(.+?)\s*$")
THROW_WORDS = ("exception", "error", "crash", "raise", "throw")


def find_python() -> str:
    """Python 3.13, the sandbox's version: $PYTHON313, else `python3.13` on PATH or in ~/.local/bin.
    Error messages and traceback carets change between versions, so the proofs need 3.13 itself."""
    if os.environ.get("PYTHON313"):
        return os.environ["PYTHON313"]
    for candidate in (shutil.which("python3.13"), str(Path.home() / ".local/bin/python3.13")):
        if candidate and os.path.exists(candidate):
            return candidate
    return ""


PYTHON = find_python()


def run_env() -> dict:
    """The sandbox's environment, as near as it matters: UTF-8 mode on, no user PYTHON* settings,
    no colour, no bytecode litter. PYTHONHASHSEED is left unset, as in the sandbox, so a fence
    whose output depends on set or str-hash order shows up as nondeterministic."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", PYTHON_COLORS="0", NO_COLOR="1")
    return env


ENV = run_env()


@dataclass
class Fence:
    file: str
    line: int
    meta: str
    code: str
    label: str | None = None        # None: no Output block; "" : plain **Output:**
    legacy: bool = False            # the label uses one of the book's original spellings
    expected: str | None = None
    status: str = ""
    note: str = ""
    marks: list = field(default_factory=list)


def lessons(paths: list[str]) -> list[Path]:
    if paths:
        return [Path(p).resolve() for p in paths]
    out = []
    for md in sorted(ROOT.rglob("*.md")):
        rel = md.relative_to(ROOT)
        if any(part.startswith(("_", ".")) for part in rel.parts):
            continue
        if md.stem.lower() in FURNITURE:
            continue
        out.append(md)
    return out


def rel_name(md: Path) -> str:
    try:
        return str(md.relative_to(ROOT))
    except ValueError:          # a fixture outside the book
        return str(md)


def parse(md: Path) -> list[Fence]:
    lines = md.read_text(encoding="utf-8").split("\n")
    fences, i = [], 0
    while i < len(lines):
        m = FENCE_OPEN.match(lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not lines[j].startswith("```"):
            j += 1
        fence = Fence(rel_name(md), i + 1, m.group(1).strip(), "\n".join(lines[i + 1:j]))
        # The Output block belongs to this fence when only blank lines separate them.
        k = j + 1
        while k < len(lines) and not lines[k].strip():
            k += 1
        if k < len(lines):
            label_line = lines[k].strip()
            lm, legacy = OUTPUT_LABEL.match(label_line), LEGACY_LABEL.match(label_line)
            if (lm or legacy) and k + 1 < len(lines) and lines[k + 1].startswith("```"):
                end = k + 2
                while end < len(lines) and not lines[end].startswith("```"):
                    end += 1
                if lm:
                    fence.label = lm.group(1) or ""
                else:
                    fence.label, fence.legacy = legacy.group(1) or legacy.group(2) or "", True
                fence.expected = "\n".join(lines[k + 2:end])
        fences.append(fence)
        i = j + 1
    return fences


def norm(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").split("\n")).strip("\n")


def run_in(tmp: str, code: str, stdin: str | None, timeout: int = TIMEOUT) -> subprocess.CompletedProcess:
    """`python3 main.py` in `tmp`, stdin closed unless the label types something."""
    Path(tmp, "main.py").write_text(code, encoding="utf-8")
    proc = subprocess.run([PYTHON, "main.py"], cwd=tmp, env=ENV, capture_output=True, text=True,
                          encoding="utf-8", input=stdin,
                          stdin=None if stdin is not None else subprocess.DEVNULL, timeout=timeout)
    # Report paths as the sandbox does: /w/main.py, not /var/folders/…/main.py.
    real = os.path.realpath(tmp)
    proc.stdout = proc.stdout.replace(real, SANDBOX_DIR).replace(tmp, SANDBOX_DIR)
    proc.stderr = proc.stderr.replace(real, SANDBOX_DIR).replace(tmp, SANDBOX_DIR)
    return proc


def parses(code: str) -> str:
    """'' when the source is valid Python 3.13, else the SyntaxError line."""
    proc = subprocess.run([PYTHON, "-c", "import sys; compile(sys.stdin.read(), 'main.py', 'exec')"],
                          env=ENV, input=code, capture_output=True, text=True, encoding="utf-8")
    return "" if proc.returncode == 0 else (proc.stderr.strip().splitlines() or ["?"])[-1]


def prove_marks(fence: Fence) -> None:
    """Uncomment each ✗-marked line in turn and require the run to fail with the quoted text."""
    lines = fence.code.split("\n")
    for idx, line in enumerate(lines):
        m = ERROR_MARK.match(line)
        if not m:
            continue
        indent, stmt, message = m.groups()
        trial = lines[:idx] + [indent + stmt] + lines[idx + 1:]
        with tempfile.TemporaryDirectory() as tmp:
            try:
                proc = run_in(tmp, "\n".join(trial), None)
                ok = proc.returncode != 0 and message in proc.stderr
                got = (proc.stderr.strip().splitlines() or ["ran cleanly"])[-1]
            except subprocess.TimeoutExpired:
                ok, got = False, f"still running after {TIMEOUT} s"
        fence.marks.append({"line": fence.line + 1 + idx, "ok": ok, "expected": message, "got": got})


def prove_hang(fence: Fence, tmp: str) -> Fence:
    """The page says the program never ends: it must still be running after HANG_WAIT seconds."""
    try:
        proc = run_in(tmp, fence.code, None, timeout=HANG_WAIT)
    except subprocess.TimeoutExpired as hung:
        printed = hung.stdout.decode() if isinstance(hung.stdout, bytes) else (hung.stdout or "")
        shown = norm(fence.expected or "")
        # A block in parentheses, "(no output at all …)", describes silence.
        # Threads that print before hanging may print in either order: compare the lines as a set.
        same = sorted(norm(printed).split("\n")) == sorted(shown.split("\n"))
        if (not printed.strip()) if shown.startswith("(") else same:
            fence.status = "proved"
            fence.note = f"still running after {HANG_WAIT} s, as the page says"
            return fence
        fence.status, fence.note = "mismatch", f"hung as claimed, but printed {norm(printed)[:80]!r}"
        return fence
    fence.status, fence.note = "mismatch", f"the page says it hangs, but it exited {proc.returncode}"
    return fence


def matches_with_traceback(expected: str, stdout: str, stderr: str) -> tuple[bool, str]:
    """The block is stdout, then the traceback — whole, or trimmed to its last lines."""
    exp = norm(expected).split("\n")
    out = norm(stdout).split("\n") if stdout.strip() else []
    err = norm(stderr).split("\n") if stderr.strip() else []
    if exp[:len(out)] != out:
        n = next(n for n, (e, a) in enumerate(zip(exp + [""] * len(out), out)) if e != a)
        return False, f"stdout line {n + 1}: page {exp[n] if n < len(exp) else ''!r} ≠ run {out[n]!r}"
    shown = exp[len(out):]
    if not shown:
        return False, f"the page shows no traceback; the run ends {err[-1] if err else '(nothing)'!r}"
    if err[-len(shown):] == shown:
        return True, ""
    last = err[-1] if err else "(no stderr)"
    if shown[-1] != last:
        return False, f"last line: page {shown[-1]!r} ≠ run {last!r}"
    for n, (e, a) in enumerate(zip(shown[::-1], err[::-1])):
        if e != a:
            return False, f"traceback line {len(err) - n} from the end: page {e!r} ≠ run {a!r}"
    return False, f"the page shows {len(shown)} traceback line(s), the run printed {len(err)}"


def first_difference(expected: str, actual: str) -> str:
    exp_lines, act_lines = norm(expected).split("\n"), norm(actual).split("\n")
    for n, (e, a) in enumerate(zip(exp_lines + [""] * len(act_lines), act_lines + [""] * len(exp_lines))):
        if e != a:
            return f"line {n + 1}: page {e!r} ≠ run {a!r}"
    return "differs"


def prove(fence: Fence) -> Fence:
    _prove(fence)
    if fence.legacy and fence.status in ("proved", "illustrative"):
        fence.note = f"{fence.status}; rename the label to **Output** *({fence.label}):*"
        fence.status = "legacy-label"
    return fence


def _prove(fence: Fence) -> Fence:
    first = next((l for l in fence.code.split("\n") if l.strip()), "")
    sm = SENTINEL.match(first)
    sentinel = sm.group(1) if sm else None
    label = (fence.label or "").lower()
    runnable = fence.meta.split()[:1] == ["run"]

    if sentinel == "requires":
        error = parses(fence.code)
        fence.status, fence.note = ("exempt", "parses; " + sm.group(2)[:80]) if not error else ("syntax-fail", error)
        return fence
    if not runnable and not sentinel and "when you type" not in label:
        fence.status = "unclassified"
        fence.note = "plain ```python fence: make it `python run` with an Output block, or add a sentinel"
        return fence
    if "real captured" in label and not sentinel:
        fence.status = "unclassified"
        fence.note = "output captured outside the sandbox: needs a sentinel"
        return fence

    stdin = None
    if "when you type" in label:
        typed = re.findall(r"`([^`]*)`", fence.label)
        stdin = "\n".join(typed) + "\n"

    prove_marks(fence)
    with tempfile.TemporaryDirectory() as tmp:
        if sentinel == "expects-hang":
            return prove_hang(fence, tmp)
        runs = []
        try:
            for _ in range(2):
                runs.append(run_in(tmp, fence.code, stdin))
        except subprocess.TimeoutExpired:
            fence.status, fence.note = "timeout", f"still running after {TIMEOUT} s"
            return fence

    first_run, second_run = runs
    throws = any(word in label for word in THROW_WORDS) or sentinel == "expects-exception"
    varies = "illustrative" in label or "vary" in label or sentinel == "expects-nondeterministic"
    stderr_last = (first_run.stderr.strip().splitlines() or [""])[-1]

    if throws and first_run.returncode == 0:
        fence.status, fence.note = "mismatch", "the page says it raises, but it exited 0"
    elif not throws and first_run.returncode != 0:
        fence.status, fence.note = "run-fail", f"exit {first_run.returncode}: {stderr_last[:120]}"
    elif not first_run.stdout.strip() and not throws:
        fence.status, fence.note = "no-output", "runs but prints nothing"
    elif varies:
        fence.status, fence.note = "illustrative", "runs; output not compared (varies per run)"
    elif (first_run.stdout, first_run.stderr) != (second_run.stdout, second_run.stderr):
        fence.status, fence.note = "nondeterministic", "two runs printed different output, and the page does not say so"
    elif fence.expected is None:
        fence.status, fence.note = "no-output-block", "runs, but the page shows no Output block to prove"
    else:
        expected = fence.expected
        if stdin is not None:
            for value in re.findall(r"`([^`]*)`", fence.label):
                expected = expected.replace(value + "\n", "", 1)
        if throws:
            ok, why = matches_with_traceback(expected, first_run.stdout, first_run.stderr)
            fence.status, fence.note = ("proved", "") if ok else ("mismatch", why)
        elif norm(first_run.stdout) == norm(expected):
            fence.status = "proved"
        else:
            fence.status, fence.note = "mismatch", first_difference(expected, first_run.stdout)
    if fence.status in ("proved", "illustrative") and any(not m["ok"] for m in fence.marks):
        fence.status = "mark-fail"
        bad = next(m for m in fence.marks if not m["ok"])
        fence.note = f"line {bad['line']}: expected {bad['expected']!r}, got {bad['got']!r}"
    return fence


GOOD = {"proved", "illustrative", "exempt"}


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    paths = [a for a in argv if not a.startswith("--")]
    if not PYTHON:
        print("no python3.13 found; install it or set PYTHON313", file=sys.stderr)
        return 2
    results = [prove(f) for md in lessons(paths) for f in parse(md)]
    if as_json:
        print(json.dumps([asdict(r) | {"code": None} for r in results], indent=1))
    else:
        by_file: dict[str, list[Fence]] = {}
        for r in results:
            by_file.setdefault(r.file, []).append(r)
        for file, fences in by_file.items():
            bad = [f for f in fences if f.status not in GOOD]
            marks = sum(len(f.marks) for f in fences)
            print(f"{'✓' if not bad else '✗'} {file}: {len(fences) - len(bad)}/{len(fences)} proved"
                  + (f", {marks} error mark(s)" if marks else ""))
            for f in bad:
                print(f"    ✗ :{f.line} {f.status}: {f.note}")
        counts: dict[str, int] = {}
        for r in results:
            counts[r.status] = counts.get(r.status, 0) + 1
        print("\n" + "  ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])))
    return 0 if all(r.status in GOOD for r in results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
