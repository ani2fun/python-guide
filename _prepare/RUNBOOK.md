# The /prepare pass — runbook

Self-contained instructions for the python-guide quality pass, in any session, local or cloud.
`AGENTS.md` (the charter) is gitignored, so a cloud clone does not have it. Everything a session
needs is here or in `_tooling/`. Not rendered: the leading `_` keeps this out of the book.

Adapted from the java-guide runbook (`_prepare/java-reference/RUNBOOK.md`; the whole java pass is
the tag `archive/prepare-gate` in the java-guide repo). The chain, the commit rules and the report
are the same. The proof conventions (section 4) are Python's.

## 1. What the pass is

Every lesson is brought under the study system's `/prepare` gate, with the focus on **proofs**:

- **Correctness.** Every fence runs on Python 3.13 and prints exactly its Output block. Every
  "this raises" claim shows the real traceback. Every claim about Python past the lesson cites a
  primary source, or is marked `[?]`. The primary sources, all at <https://docs.python.org/3.13/>:
  - *The Python Language Reference* (`reference/`);
  - *The Python Standard Library* (`library/`), which includes the built-in functions and types;
  - *The Python Tutorial* (`tutorial/`);
  - the PEPs (<https://peps.python.org/>), for the reason behind a feature;
  - the CPython source (<https://github.com/python/cpython/tree/3.13>), for an implementation detail.
- **Completeness.** A researched gaps table per lesson, using four lenses, plus the lesson's rows
  in `_prepare/coverage-map.md` (the Language Reference 3.13 chapters, PCEP-30-03 and PCAP-31-04).

Decisions already taken (do not re-ask):

- Edit lessons **in place**; keep the book's shape (numbered sections, `Mental-model summary`,
  `Gotcha checklist` — `study/books.json` reads those two headings).
- **Python 3.13 is the proof target**: the Synapse sandbox runs Python 3.13.5. Prove with
  `python3.13`, never the default `python3` (3.14 here). The charter's "avoid syntax newer than
  3.9" (C3 P3) is a style rule for the translated Java examples, not the proof target.
- The full register applies (section 5).
- **The exemplar is `01-first-steps/01-what-is-python.md`, with its record
  `01-first-steps/_01-what-is-python.session.md`**, once session 1 prepares it. Until then, the
  model is the java exemplar record, `_prepare/java-reference/_01-what-java-is-and-running-code.session.md`.
  Match its shape, density and record.

## 2. Setup (once per session)

```bash
python3.13 --version                  # 3.13.x; prove.py also finds ~/.local/bin/python3.13, or set PYTHON313
python3 _tooling/prove.py | tail -1   # the whole book, about 25 s
python3 _tooling/ledger.py --next     # the next lesson to prepare, in book order
```

The scripts themselves run on any Python 3.9+. Only the fences need 3.13. A cloud machine
without 3.13 must install it first (for example `uv python install 3.13`, then set `PYTHON313`
to the interpreter it prints).

## 3. The chain, per lesson (in this order; each link recorded in the lesson's session record)

0. `python3 _tooling/prepare_lint.py <lesson.md> --scaffold` writes `_<stem>.session.md` beside the lesson.
1. **Audience.** The book is linear. *Holds already* = what earlier lessons taught (never re-taught).
   *Must not be assumed* = every term not taught earlier; define it in plain words where it first appears.
2. **Read the whole lesson** before writing, plus the lessons it links.
3. **Objectives.** Write 2–5 outcomes on a `**You'll be able to:**` line, separated by `;`, placed after the intro and before
   the "How to read" box. Each outcome is a checkable verb: *predict, name, trace, write, explain why, pick*. Never
   *understand/know/learn*. The lesson's 🧪 *Predict, then check* box is the first draft.
4. **Gaps, before any writing.** Read as a sceptical novice, with four lenses:
   - **prerequisite:** a term used before it is defined;
   - **step:** a jump in the logic;
   - **edge:** a failure case, "what if";
   - **structure:** the order, or an objective nothing answers.

   Add the lesson's `GAP`/`partial` rows from `_prepare/coverage-map.md`, and correct the map where the
   full read disagrees with it. List the gaps most severe first. Never invent a gap.
   Research each gap against primary sources. Run every candidate example on Python 3.13.
5. **Plan.** A table: section → what it carries → why it sits there. Place each gap.
6. **Draft, as surgery, not replacement.** Keep every proved fence byte-identical unless it is wrong. Keep the
   intuition shape (*Mechanism → Concrete bite → Earned rule*). Add:
   - **one non-example** per major mechanism (the common wrong way, shown and named), as a runnable fence;
   - `## 7. Gotcha checklist` as a `| Symptom | Likely cause | Fix |` table inside the red callout
     at heading level 2 (four lessons write it as `###`: promote it);
   - `## ✅ Check yourself`: one check per objective — ```` ```quiz ```` fences and `<details>` with the answer.
     A quiz is strict JSON; `answer` equals one option exactly; the correct option is NOT always first.
     **Code in a quiz goes in `"input"`** with `"lang": "python"`: newlines as `\n`, 4-space indents,
     one statement per line. Never put code inline in `"prompt"`; the card shows `input` as a
     highlighted slab between the question and the options. `lang` needs an `input`;
   - `## 📚 Sources`: a numbered list, each cited inline as `<abbr title="Short source name, Section x">[n]</abbr>`.
     Write the entry as `N. *Title* — <https://…>`, then run `python3 _tooling/link_sources.py`, which turns
     each cite and entry into a link that opens in a new tab (idempotent; `--check` exits 1 if a lesson needs it);
   - TOC entries `8. [Check yourself](#-check-yourself)` and `9. [Sources](#-sources)`;
   - replace "Tutorial N" / "Tier N" references with links to the named lesson;
   - normalise every Output label to the forms in section 4 (`prove.py` reports the old spellings as `legacy-label`).

   Keep the 🧪 box and `## Your Turn` + `<div class="concept-coach"></div>` last.
7. **Fact-check**, a separate pass as a checker: check every number, name, version, error message, code line and cite.
   Mark each claim `OK`, `VERIFY` (source it now, or mark it `[?]` and list it under `### Unverified`), or `WRONG`
   (fix it). Record only what changed or was flagged. The claims that read best are the ones to check hardest.
8. **Review.** Score six criteria 1–5, fix the worst, and score again: accuracy, clarity, sequence, practice,
   misconceptions, actionability. Every `After` must be ≥ 4, each with a one-line reason.
9. **Gates.** All must be clean:
   ```bash
   python3 _tooling/prove.py <lesson.md>
   python3 _tooling/prepare_lint.py <lesson.md>
   python3 _tooling/link_sources.py --check
   ```
   Fill `## What changed, and why` in the record, run `python3 _tooling/ledger.py`, then commit (section 7).

## 4. Proof conventions (what `prove.py` checks)

Each fence runs as `python3.13 main.py` in a fresh temporary directory, stdin closed, with a 25 s
timeout, twice. The environment mirrors the sandbox: UTF-8 mode on, no colour, no `PYTHON*`
variables from the shell, and `PYTHONHASHSEED` unset, so string-hash and set order vary per run
as they do under the Run button.

| Label under a fence | Proof |
|---|---|
| `**Output:**` | stdout equals the block; two runs agree |
| `**Output** *(a ValueError)*` / `*(prints X, then a NameError)*` / `*(… error …)*` | exits non-zero; the block = stdout, then the traceback |
| `**Output** *(when you type \`36\`)*` | backticked values fed as stdin lines; the echoed input is removed before comparing |
| `**Output** *(illustrative …)*` | runs; output varies, not compared |
| `**Output** *(real captured …)*` | output from outside the sandbox: needs a sentinel |

**Tracebacks — decided 2026-12-01.** Python's key line is the **last** one
(`ZeroDivisionError: division by zero`), where Java's is the first. So:

- A label containing *exception*, *error*, *crash*, *raise* or *throw* selects the traceback proof.
- The block holds stdout, then the traceback **as the sandbox prints it**: whole, or trimmed to its
  last lines. A trimmed block must end with the exception line, because that line carries the claim.
- Paste the whole traceback where its frames teach something (a call chain, the `^^^^` carets);
  otherwise keep only the last line.
- The sandbox runs `python3 main.py` in `/w` (synapse `server/src/execution/infrastructure/recipe.rs`),
  so its tracebacks name `File "/w/main.py"`. `prove.py` rewrites its own temporary directory to
  `/w`, so a sandbox traceback proves as pasted.
- A `SyntaxError` or `IndentationError` is a run that fails before any line executes: label it
  `**Output** *(a SyntaxError …)*`. There is no `**Compiler error:**` in this book.
- **One block, not two.** The book's original shape (stdout in one block, the traceback in a second,
  unlabelled block) cannot be proved. Merge them under one label.

**Illegal-by-design lines** (charter C2). For a single line that raises inside a program that
otherwise runs, comment the line out and end it with `# ✗ python: <message>`. `prove.py`
uncomments it, runs the program, and requires a non-zero exit with that message in stderr.

Fence rules:

- **Fence shape.** ```` ```python run ````. Only the bare `run` token makes a fence runnable
  (synapse `web/src/lib/markdown/render.ts`); a plain ```` ```python ```` fence renders as static
  code. A program that needs context restates it inside its own fence. Stdin is never read in a
  `run` fence.
- **`input()` demos** stay plain ```` ```python ```` fences with a `(when you type …)` label, beside a
  runnable twin that hardcodes the value. Under the Run button `input()` would raise `EOFError`.
- **Sentinels** go on the first line, as Python comments, when the sandbox cannot run a fence:
  - `# requires: <why>` for a third-party package (`pytest`), several files (a package), or stdin;
    `prove.py` does not run it, but requires that it parses;
  - `# expects-hang: <why>` for a deadlock. `prove.py` requires it to be still running after 5 s,
    having printed its Output block. stdout to a pipe is block-buffered: a fence that prints
    before hanging must pass `flush=True`, or neither the sandbox nor `prove.py` sees the line;
  - `# expects-exception: <why>`;
  - `# expects-nondeterministic: <why>` for thread and process demos whose output varies.
- **Not a program?** Use ```` ```text ```` (an interleaving drawn in columns) or ```` ```console ````
  (a shell session, a REPL transcript), not ```` ```python ````.
- **Output comes from runs.** Every Output block, every traceback, every quiz answer and every table of messages
  comes from a run. Paste it, never type it. Run terminal-only claims (`python -m`, the REPL, `pip`) in the shell,
  and record the run in the fact-check.
- **No `--update`.** A mismatch is a finding: decide which side is wrong.

`prove.py` statuses: `proved`, `illustrative` and `exempt` pass. Everything else fails the gate:
`mismatch`, `run-fail` (raised, and the label does not say so), `no-output-block`, `no-output`,
`nondeterministic`, `unclassified` (a plain fence with no sentinel), `legacy-label`, `mark-fail`,
`syntax-fail`, `timeout`.

## 5. Register (what `prepare_lint.py` checks)

- Sentences ≤ 30 words; mean ≤ 20. One idea per sentence. Split with bullets rather than long clauses.
- No paragraph of 5+ sentences (the book writes a paragraph per line; split it, or turn it into bullets).
- No hedges: *basically, essentially, just, really, actually, simply, quite, rather (except "rather than"), fairly, sort of, kind of*.
- Numbers exact. Big-O and powers with Unicode (`O(N²)`), never LaTeX. Multiplication is `*` or ×, never `·`.
- Callouts only as the inline-styled `<div>` idiom already in the lessons, with blank lines around the inner markdown.
- Intra-book links: `/synapse/programming-languages/python/<chapter-slug>/<lesson-slug>`, with the numeric
  prefixes stripped. Link only to lessons that exist.

## 6. The session record

`_<stem>.session.md`, exactly the exemplar's sections:

- `## Research`, holding `### Audience`, `### Gaps in the chapter` (Gap | Kind | Filled where | Source), `### Plan`,
  `### Unverified`, `### Fact-check` (Claim | Verdict | Fix) and `### Review` (Criterion | Before | Highest-impact fix | After);
- then `## What changed, and why`.

## 7. Commits and pushes

- **One commit per lesson.** Stage the lesson, its session record and `_prepare/revision-ledger.md` by path.
  Never `git add -A`.
- The message is **one line, no body**: the lesson, then the fact-check fixes, the gaps filled and the new parts,
  as far as one line holds them.
- **The user (Aniket Kakde) is the sole author.** Never add a `Co-Authored-By:` trailer, a "Generated with"
  line or any AI attribution, in commits or PR descriptions.
- Work on branch `prepare-gate`. Push after each lesson: `git push origin HEAD:prepare-gate`. If that push is
  refused, push the session's own branch and open a PR into `prepare-gate`.

### 7a. Landing a finished chapter on `main`

`main` holds **only the book**. The pass's working material lives **only on `prepare-gate`**: the
`_<stem>.session.md` records, `_prepare/` (which `main`'s `.gitignore` ignores) and `_tooling/`.

- **Never merge `prepare-gate` into `main`, and never open a PR.** Merging brings the history and
  the meta files with it.
- At the chapter's end, copy the chapter's lesson files onto `main` and make one commit. Lesson
  files start with a digit; session records start with `_`, so the glob below skips them:

  ```bash
  git checkout main && git pull --ff-only
  git checkout prepare-gate -- ':(glob)<chapter-dir>/[0-9]*.md'
  git status --short                                   # only <chapter-dir>/NN-*.md may appear
  git commit -m "Prepare <Chapter title> (lessons 01–NN) to the /prepare gate"
  git ls-tree -r --name-only HEAD | grep -E '(^|/)_' && echo "STOP: meta files on main"
  git push origin main
  git checkout prepare-gate
  ```

- A lesson that changes a file outside its chapter (a link target, `README.md`, `book.json`) copies that file the
  same way, by explicit path. Never copy a path that starts with `_`.

## 8. Scope and stopping

- **One chapter per session.** Stop at the chapter's end and report (section 9). Do not start the next chapter.
- A `GAP` too big for a section (`match`-`case`; `pathlib`, `csv` and binary files) is a new lesson, written in
  session 7, after the loop (coverage map Section 4). Do not write it inside a chapter session.
- These checks cannot run in the cloud: `validate-book` (the PR's CI runs it) and the running-app check (the
  user runs it locally, per chapter). Say so in the report; don't claim them.
- No subagents unless the user approves them first.

## 9. The report at the end of a chapter

Terse, in this shape, nothing else:

```
Chapter <n> done: <k> lessons, commits <hash…>, pushed to <branch>.
Fact-check fixes (false claims found): <one line per lesson>.
Gaps filled: <one line per lesson>.
Proofs: <prove.py summary line>. Lint: clean for <lessons>.
Not run here: validate-book (CI), running-app check.
Verify locally: http://localhost:5373/synapse/programming-languages/python/<chapter>/<lesson> (one per lesson)
Next: <ledger.py --next>.
```

## 10. Carry-over notes

- **Sandbox facts still to confirm in the running app** (session 7): the traceback path `/w/main.py`
  (read from synapse's recipe and the book's own pasted tracebacks, not from a fresh Run), and
  that a fence can write a file to its working directory (needed by the files lessons).
  `POST /api/run` needs a signed-in session.

## 11. Status

Session 0 (tooling, runbook, coverage map, baseline) done 2026-12-01. Next: session 1,
`01-first-steps`, starting with the exemplar `01-what-is-python`.
