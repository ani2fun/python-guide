# Coverage map — the Python guide against two references

Built 2026-12-01 in session 0. Not rendered (the leading `_`).

Each row is marked **covered**, **partial** or **GAP**, with the lesson that carries it
(`1.3` = `01-first-steps/03-…`). The marks come from each lesson's headings and a keyword probe of
its text, not from a full read. Each lesson's gaps step (RUNBOOK Section 3 step 4) reads the lesson whole,
confirms its rows and corrects this file.

A GAP too big for a section becomes a **Part 3 lesson**, written in session 7, after the chapter
loop. Those rows are marked **→ Part 3**. Every other GAP or partial row is filled inside the named
lesson, in its own chapter's session.

## The references

1. *The Python Language Reference*, 3.13 — <https://docs.python.org/3.13/reference/index.html>
   (10 chapters; checked 2026-12-01).
2. *PCEP-30-03 Exam Syllabus*, Python Institute, blueprint 1.5, last revised 2026-11-02 —
   <https://pythoninstitute.org/pcep-exam-syllabus> (5 sections, 35 objectives).
3. *PCAP-31-04 Exam Syllabus*, Python Institute, blueprint 1.5, last revised 2026-11-02 —
   <https://pythoninstitute.org/pcap-exam-syllabus> (6 sections, 42 objectives).

**Why two syllabi, and why these versions.** PLAN.md named PCAP-31-03 or PCEP-30-02. Both are
superseded: the certification pages (<https://pythoninstitute.org/pcep>,
<https://pythoninstitute.org/pcap>) now lead with PCEP-30-03 and PCAP-31-04 and link the old
versions as "Looking for …?". The book runs from first steps (PCEP level) to the data model and
async (beyond PCAP), and PCAP assumes PCEP, so one list alone leaves half the book unmapped.
The rows are kept per objective, not per bullet; a bullet is named only when it is the gap.

## 1. Python Language Reference 3.13

| Ch. | Chapter | Lessons | Status | Note |
|---|---|---|---|---|
| 1 | Introduction | — | n/a | Notation only |
| 2 | Lexical analysis | 1.1, 1.2, 1.4, 4.3 | partial | Comments, identifiers, string quotes, `1_000` are taught. Missing: the keyword list and soft keywords (`match`, `case`, `type`, `_`), raw and bytes literal prefixes, the escape-sequence table, implicit and explicit line joining |
| 3 | Data model | 4.1, 5.1–5.6, 6.3 | covered | Objects/identity/type, special method names, descriptors, `__slots__` (6.7) |
| 4 | Execution model | 4.3, 4.4 | covered | Naming and binding (LEGB, `global`, `nonlocal`), exceptions |
| 5 | The import system | 4.5 | covered | `sys.modules`, `sys.path`, packages, relative imports |
| 6 | Expressions | 1.3, 2.1, 3.3, 4.3, 6.5 | partial | Precedence, comparisons, comprehensions, lambdas, `await` are taught. The assignment expression `:=` appears only inside an error message (2.2). `yield from` is absent (4.2) |
| 7 | Simple statements | 2.4, 4.3, 4.4, 4.5, 6.8 | partial | `assert`, `pass`, `del`, `return`, `raise`, `break`, `continue`, `import`, `global`, `nonlocal` are present. The `type` statement (3.12) is absent: fill in 6.1 |
| 8 | Compound statements | 2.2–2.4, 4.4, 4.6, 5.1, 6.5–6.6 | partial | `if`, `while`, `for`/`else`, `try`, `with`, `def`, `class`, `async` forms are taught. **`match` (8.6) is absent → Part 3.** Type parameter lists (8.9, `def f[T]`) are absent: fill in 6.1 |
| 9 | Top-level components | 1.1, 4.5 | covered | Scripts, `__main__` |
| 10 | Full grammar specification | — | n/a | Reference only |

## 2. PCEP-30-03

| Obj. | Objective | Lessons | Status | Note |
|---|---|---|---|---|
| 1.1.1 | Programming language structure and code execution | 1.1 | partial | Interpreter is taught. Missing: lexis/syntax/semantics, the three error kinds, compilation vs interpretation, source → bytecode → execution |
| 1.2.1 | Structural rules: keywords, statements vs expressions, indentation, comments | 1.1, 1.2, 2.2 | partial | Comments (1.1) and `IndentationError` (2.2) are taught. Missing: keywords cannot be identifiers; expression vs statement |
| 1.3.1 | Literals: int, float, str, bool; float accuracy | 1.2, 1.3, 1.4 | covered | Float precision trap in 1.3 |
| 1.3.2 | Variables and naming; PEP 8 | 1.2 | partial | Rules and `snake_case` taught; PEP 8 never named or cited |
| 1.4.1 | Operators, precedence, associativity, Boolean and relational operators | 1.3, 2.1 | partial | Check 1.3 for unary minus vs `**` (`-2**2`) and right-associative `**` |
| 1.4.2 | Console I/O and type conversion | 1.1, 1.5 | covered | `print` `sep=`/`end=`, `input()` returns `str`, `int()`/`float()` |
| 2.1.1 | `if`, `if`-`else` | 2.2 | covered | |
| 2.1.2 | `if`-`elif`-`else`, order of evaluation, unreachable branches | 2.2 | covered | |
| 2.1.3 | Compound and nested conditionals | 2.2 | covered | |
| 2.2.1 | `while`, sentinels, infinite loops, the walrus `:=` | 2.3 | partial | `:=` is not taught |
| 2.2.2 | `for` over iterables | 2.3 | covered | |
| 2.2.3 | `range()` with start, stop, step | 2.3 | covered | |
| 2.2.4 | Nested loops | 2.3 | covered | |
| 2.2.5 | `break`, `continue`, `pass` | 2.4 | partial | `pass` as an empty-block placeholder: confirm it is taught, not only used |
| 3.1.1 | Lists: create, index, slice, copy by slice | 2.5, 3.1 | covered | |
| 3.1.2 | Lists: `append`, `insert`, `index`, `del`, `sorted`, `in`, `len` | 2.5, 3.1 | partial | Confirm `insert()`, `index()`, `del lst[i]` in 2.5 |
| 3.1.3 | Multidimensional lists | 3.3, 4.1 | partial | Matrices appear in comprehensions and aliasing; no section on indexing and modifying nested lists, and the `[[0]*n]*m` trap needs a home (4.1) |
| 3.2.1 | Tuples: single-element, immutability, nesting | 3.1 | covered | |
| 3.3.1 | Sets: create, `add`, `remove`/`discard`, membership | 3.2 | partial | Set algebra is taught; `add`, `remove`, `discard` are absent, and the empty-set `set()` vs `{}` trap needs confirming |
| 3.4.1 | Dictionaries: create, access, update, remove, iterate | 3.2 | partial | Confirm `del d[k]` and `pop` |
| 3.5.1 | Strings: quotes, escapes, triple quotes, indexing, slicing, immutability | 1.4, 3.1 | partial | Triple-quoted and multiline strings are absent |
| 3.5.2 | String methods | 1.4, 3.4 | partial | `capitalize`, `title`, `swapcase` absent; `find` vs `index` partial |
| 3.5.3 | f-strings, `format()`, `%` formatting | 1.4, 3.4 | partial | `str.format()` and `%` are absent: recognise-only, one short subsection in 3.4 |
| 4.1.1 | Define and call functions | 2.6 | covered | |
| 4.1.2 | `return`, multiple values, implicit `None` | 2.6, 4.3 | covered | |
| 4.1.3 | Parameters, positional and keyword arguments, defaults | 2.6, 4.3 | covered | |
| 4.1.4 | `*args`, `**kwargs` | 4.3 | covered | |
| 4.1.5 | Scope, `global`, shadowing | 2.6, 4.3 | covered | |
| 4.2.1 | Built-in exceptions and what raises them | 4.4 | covered | |
| 4.2.2 | `try` / `except`, several branches | 4.4 | covered | Confirm `except (A, B):` tuple form |
| 5.1.1 | Text files: modes `r`, `w`, `a`; `with` | 4.6 | partial | `"a"` (append) and the `encoding=` argument need confirming |
| 5.1.2 | CSV files with the `csv` module | — | **GAP → Part 3** | See Part 3 candidates |
| 5.2.1 | Import and use modules | 4.5 | covered | |
| 5.2.2 | `math`: `ceil`, `floor`, `trunc`, `sqrt` | 4.5 | partial | Only `sqrt` and `pi` appear |
| 5.2.3 | `random`: `random`, `seed`, `choice`, `sample` | 4.5 | partial | A seed for repeatable output fits the runnable-fence rule; a section in 6.2 |

## 3. PCAP-31-04

| Obj. | Objective | Lessons | Status | Note |
|---|---|---|---|---|
| 1.1.1 | Import statements and namespace rules | 4.5 | covered | |
| 1.1.2 | Inspect module contents; module search path | 4.5 | covered | `dir()`, `sys.path` |
| 1.2.1 | User-defined modules | 4.5 | partial | The sandbox runs one file: shown as `requires:` fences or simulated in one file |
| 1.2.2 | Packages | 4.5 | covered | |
| 1.3.1 | External packages and dependencies | 6.8 | covered | `pip`, virtual environments, `requirements` |
| 2.1.1 | Exception types; exception objects | 4.4 | covered | `except … as e` |
| 2.1.2 | `else` and `finally` | 4.4 | covered | |
| 2.1.3 | The exception hierarchy | 4.4 | covered | |
| 2.1.4 | Raise and propagate | 4.4 | covered | `raise … from` chaining |
| 2.2.1 | Custom exception classes | 4.4 | covered | |
| 3.1.1 | Character encoding and Unicode code points | — | GAP | `ord`, `chr`, `str.encode`/`bytes.decode`, UTF-8: a section in 3.4 |
| 3.2.1 | String immutability and comparison | 1.4, 3.4 | partial | Lexicographic, code-point comparison (`"Z" < "a"`) needs a home in 3.4 |
| 3.2.2 | `is…()` methods | — | GAP | `isdigit`, `isalpha`, `isspace`…: a section in 3.4 |
| 3.2.3 | String search and ordering | 3.4 | partial | `find`, `rfind`, `index`, `count`, sorting strings |
| 4.1.1 | OOP principles | 5.1–5.3 | covered | |
| 4.1.2 | Class components and object relationships | 5.1, 5.3 | covered | |
| 4.2.1 | Instance and class variables | 5.2 | covered | |
| 4.2.2 | Namespaces and name mangling | 5.2 | covered | |
| 4.3.1 | Instance methods | 5.1 | covered | |
| 4.4.1 | Introspection: `hasattr`, `getattr`, `isinstance`, `__dict__` | 5.1–5.6 | covered | |
| 4.4.2 | Class metadata: `__name__`, `__module__`, `__bases__` | 5.6 | partial | `__mro__` is taught; `__bases__` and `__module__` are absent |
| 4.5.1 | Single inheritance | 5.3 | covered | |
| 4.5.2 | Multiple inheritance, the diamond, MRO | 5.6 | covered | |
| 4.5.3 | Type and identity checks in polymorphic code | 5.3 | covered | `isinstance`, `issubclass` |
| 4.6.1 | Construct and initialise instances | 5.1 | covered | |
| 4.6.2 | Flexible and safe initialisation | 5.2, 5.6 | covered | `@classmethod` constructors, `dataclasses` |
| 5.1.1 | Comprehensions | 3.3 | covered | |
| 5.1.2 | Nested comprehensions | 3.3 | covered | |
| 5.2.1 | Structural pattern matching, `match`-`case` | — | **GAP → Part 3** | Language Reference 8.6 as well |
| 5.2.2 | `else` on loops | 2.4 | covered | |
| 5.3.1 | `lambda` | 4.3 | covered | |
| 5.3.2 | `map()` and `filter()` | 4.3 | covered | |
| 5.3.3 | Closures | 4.3 | covered | |
| 5.4.1 | I/O terminology and modes | 4.6 | partial | Text vs binary mode, streams |
| 5.4.2 | Text and binary file operations | 4.6 | partial | Binary mode (`"rb"`, `bytes`) needs confirming |
| 5.4.3 | The filesystem with `pathlib` | — | **GAP → Part 3** | See Part 3 candidates |
| 6.1.1 | Unit testing: test cases and assertions | 6.8 | partial | `assert` and `pytest` are taught; `unittest` (the standard library's framework) is absent |
| 6.1.2 | Debugging and defect causes | 6.8 | partial | `logging` is taught; `pdb`/`breakpoint()` needs confirming |
| 6.2.1 | Shared repositories and version control | — | out of scope | Not a Python topic; the book teaches the language |
| 6.2.2 | Collaborative review workflows | — | out of scope | As 6.2.1 |
| 6.3.1 | AI-assisted code generation | — | out of scope | As 6.2.1 |
| 6.3.2 | Validating AI-generated code | — | out of scope | As 6.2.1 |

## 4. Part 3 candidates (session 7)

Too big for a section of an existing lesson. Each is a new lesson, written after the chapter loop.

| Candidate | Rows | Likely home |
|---|---|---|
| Structural pattern matching (`match`-`case`) | LR 8.6; PCAP 5.2.1 | `02-control-flow` or `06-advanced`, after the data model (class patterns need `__match_args__`) |
| Files beyond text: `pathlib`, `csv`, binary mode | PCEP 5.1.2; PCAP 5.4.2, 5.4.3 | `04-how-python-works`, after files and context managers. The sandbox can write to its working directory: prove this before writing it |

Everything else marked GAP or partial is a section inside the named lesson.

## 5. Counts

| Reference | Rows | Covered | Partial | GAP | Out of scope / n/a |
|---|---|---|---|---|---|
| Language Reference 3.13 | 10 | 4 | 4 | 0 | 2 |
| PCEP-30-03 | 35 | 18 | 16 | 1 | 0 |
| PCAP-31-04 | 42 | 26 | 8 | 4 | 4 |
