# P08 ex1 — Memo: packages, pip, Poetry & graceful imports

Course sheet for *Exercise 1: Loading Programs*. Deep-dive version: [Python 8 concepts](M2_Python_8_concepts.md#2-ex1--dependency-management-pip-vs-poetry). venv basics: [python_venv.md](../../02_Python/01_tooling/python_venv.md). Version constraints: [python_dependency_versions.md](../../02_Python/01_tooling/python_dependency_versions.md).

## 0. The exercise in one picture

```mermaid
flowchart TD
    A[python3 loading.py] --> B{all required packages importable?}
    B -- no --> C[list what is missing<br/>+ install commands for pip AND Poetry<br/>exit cleanly]
    B -- yes --> D[print versions]
    D --> E[numpy generates the data]
    E --> F[pandas analyses it]
    F --> G[matplotlib saves a .png]
```

| Constraint from the subject                | Concept behind it                    | Section |
| ------------------------------------------ | ------------------------------------ | ------- |
| `requirements.txt` + `pyproject.toml`      | two ways to **declare** dependencies | 2, 3, 4 |
| handle missing dependencies gracefully     | import machinery, `importlib`        | 5, 6    |
| comparison function showing versions       | package **metadata**                 | 5       |
| show pip vs Poetry differences in output   | which tool built the running env?    | 4       |
| flake8/mypy errors allowed on imports only | stubs, `TYPE_CHECKING`, ignore codes | 7       |
| numpy is the data source, not `range()`    | `ndarray`, random `Generator`        | 8       |
| result saved to a file                     | matplotlib headless backend          | 8       |

## 1. Vocabulary: a package has two names

```
PyPI (index)          pip / Poetry           venv/lib/python3.X/site-packages/
┌──────────────┐      download + install     ┌──────────────────────────────┐
│ python-dotenv│ ───────────────────────────▶│ dotenv/            ← import  │
│ (distribution│                             │ python_dotenv-1.x.dist-info/ │
│  name)       │                             │   METADATA  ← version lives  │
└──────────────┘                             └──────────────────────────────┘
```

| Term              | What it is                              | Example                         |
| ----------------- | --------------------------------------- | ------------------------------- |
| Distribution name | what you `pip install`, what PyPI lists | `python-dotenv`, `scikit-learn` |
| Import name       | what you write after `import`           | `dotenv`, `sklearn`             |
| Module            | one `.py` file (or compiled `.so`)      | `json`                          |
| Package           | a directory of modules                  | `email/`                        |
| Direct dep        | something **your** code imports         | `pandas`                        |
| Transitive dep    | something your deps need                | `pytz` (pulled by pandas)       |
| `dist-info/`      | installed metadata: name, version, deps | `METADATA`, `RECORD`            |

> [!WARNING]
> Most tools want one or the other: `import` and `find_spec()` take the **import** name, `pip` and `importlib.metadata.version()` take the **distribution** name. Often identical, not always.

## 2. pip + `requirements.txt`

A plain text file, one requirement per line. No standard behind it: it is just a list of arguments for `pip install`.

```text
# comments allowed
numpy>=2.2,<3
pandas==2.3.3
matplotlib~=3.10.0
```

| Goal                                    | Command                                     |
| --------------------------------------- | ------------------------------------------- |
| Install everything listed               | `python -m pip install -r requirements.txt` |
| What is installed (name + version)      | `python -m pip list`                        |
| Details of one package (deps, location) | `python -m pip show pandas`                 |
| Dump the env as `==` pins               | `python -m pip freeze`                      |
| Is the env consistent?                  | `python -m pip check`                       |
| Uninstall                               | `python -m pip uninstall pandas`            |

| Specifier   | Allows                    |
| ----------- | ------------------------- |
| `==2.3.3`   | exactly that              |
| `>=2.2,<3`  | range                     |
| `~=3.10.0`  | `>=3.10.0, <3.11` (patch) |
| *(nothing)* | latest that fits          |

- pip has a real dependency resolver (since 20.3), but **no lock file**: two installs a month apart can give different transitive versions.
- `pip freeze > requirements.txt` mixes direct and transitive deps: good snapshot, bad declaration.
- pip installs into **whatever Python runs it** → `python -m pip` inside an activated venv.

## 3. Poetry + `pyproject.toml`

`pyproject.toml` is the **standard** project file (PEP 518 / 621). Poetry ≥ 2 reads the standard `[project]` table and adds its own `[tool.poetry]` options.

```toml
[project]                          # standard metadata (PEP 621)
name = "my-tool"
version = "0.1.0"
description = "..."
requires-python = ">=3.10"         # which Pythons the project supports
dependencies = [                   # direct deps only, PEP 508 syntax
    "numpy>=2.2,<3",
]

[tool.poetry]                      # Poetry-only options
package-mode = false               # a script, not a library to publish

[build-system]                     # who builds it (needed for package mode)
requires = ["poetry-core>=2.0.0,<3.0.0"]
build-backend = "poetry.core.masonry.api"
```

```mermaid
flowchart LR
    P[pyproject.toml<br/>what I need<br/>ranges] -->|poetry lock / poetry install| R{resolver}
    R -->|every dep, direct + transitive<br/>exact versions + hashes| L[poetry.lock]
    L -->|poetry install| V[Poetry-managed venv]
    V -->|poetry run python x.py| S[your script]
```

| Goal                                 | Command                                     |
| ------------------------------------ | ------------------------------------------- |
| Validate `pyproject.toml`            | `poetry check`                              |
| Resolve + install (creates the venv) | `poetry install`                            |
| Add a dep (edits file + lock + env)  | `poetry add "pandas>=2.3,<3"`               |
| Re-resolve without installing        | `poetry lock`                               |
| Run inside the Poetry env            | `poetry run python script.py`               |
| List installed deps / as a tree      | `poetry show` / `poetry show --tree`        |
| Where is the venv?                   | `poetry env info --path`                    |
| venv inside the project (`.venv/`)   | `poetry config virtualenvs.in-project true` |

> [!NOTE]
> `^2.1` (caret) is Poetry's own syntax for `>=2.1,<3.0`: valid in `[tool.poetry.dependencies]`, **not** in `[project].dependencies`.

## 4. pip vs Poetry

| Question               | pip + `requirements.txt`           | Poetry + `pyproject.toml`                        |
| ---------------------- | ---------------------------------- | ------------------------------------------------ |
| Role                   | **installer**                      | **project manager** (resolve, lock, venv, build) |
| Declaration            | free-form list                     | standard file (PEP 621)                          |
| Lock file              | ❌ (unless `pip freeze` discipline) | ✅ `poetry.lock`                                  |
| Who creates the venv   | you (`python -m venv`)             | Poetry                                           |
| How you run the script | `python script.py` (venv active)   | `poetry run python script.py`                    |
| Dev-only deps          | another file by convention         | dependency groups                                |
| Comes with Python      | ✅                                  | ❌ install it first                               |

At runtime, a program can only observe the **environment** it runs in (`sys.prefix`, `sys.executable`, environment variables, installed metadata), not which tool built it. Worth asking yourself: what is different, from inside Python, between a run under `poetry run` and a run in a pip venv?

## 5. What `import x` actually does

```mermaid
flowchart TD
    I[import x] --> M{'x' in sys.modules?}
    M -- yes --> OK[reuse the cached module]
    M -- no --> F[ask each finder,<br/>walking sys.path in order]
    F -- found --> L[load + execute x<br/>store in sys.modules] --> OK
    F -- not found --> E[raise ModuleNotFoundError]
```

```
Exception
 └── ImportError                 import failed (also: broken module, missing name in from-import)
      └── ModuleNotFoundError    nothing called x on sys.path
```

`sys.path` is why the venv matters: its `site-packages` is on the path only when that venv's Python runs.

### The `importlib` toolbox (Authorized in ex1)

| Call                                      | Answers                              | Imports it? | When absent            |
| ----------------------------------------- | ------------------------------------ | ----------- | ---------------------- |
| `importlib.import_module("name")`         | give me the module object            | ✅           | `ModuleNotFoundError`  |
| `importlib.util.find_spec("name")`        | *could* it be imported?              | ❌           | returns `None`         |
| `importlib.metadata.version("dist-name")` | installed version (from `dist-info`) | ❌           | `PackageNotFoundError` |
| `module.__version__`                      | version, if the author defined it    | (already)   | `AttributeError`       |

```python
import importlib.util
from importlib import metadata

importlib.util.find_spec("tomllib")   # ModuleSpec(...)  → importable
importlib.util.find_spec("no_such")   # None

metadata.version("pip")               # '26.3'
metadata.version("no_such")           # raises metadata.PackageNotFoundError
```

> [!TIP]
> `import importlib` alone does not guarantee `importlib.util` / `importlib.metadata` are loaded: import the submodule you use.

## 6. Graceful degradation: the design space

"Graceful" = the user gets a **clear message + what to do**, and the program **ends under control** (no traceback, meaningful exit code).

| Strategy                  | Shape                                   | Trade-off                                               |
| ------------------------- | --------------------------------------- | ------------------------------------------------------- |
| Guarded top-level import  | `try: import x` / `except ImportError:` | simple; the name may then not exist → typing pain       |
| Check first, import later | `find_spec` on every name, then import  | full report of *all* missing deps before failing        |
| Import on demand          | `import_module(name)` inside a function | dependency used only where needed; returns `ModuleType` |

Questions to settle before coding:

| Decision                                          | Options                                                    |
| ------------------------------------------------- | ---------------------------------------------------------- |
| One missing → stop at the first one?              | fail fast vs collect them all and report                   |
| Required vs optional deps                         | `requests` is optional here: absent ≠ error                |
| Where does the "name → description" mapping live? | hard-coded `if`s vs one data structure                     |
| Exit code when deps are missing                   | `0` vs non-zero (`sys.exit(1)`), what do shells/CI expect? |
| Messages to stdout or stderr?                     | `print(..., file=sys.stderr)` for errors                   |

Generic shape (invented package):

```python
try:
    import yaml
except ImportError:
    yaml = None          # mypy: incompatible types, see section 7
```

## 7. Keeping flake8 & mypy quiet around imports

Allowed to fail on import errors here, but knowing the mechanics is defense material.

| Symptom                                           | Tool   | Cause                                 | Clean fix                                                               |
| ------------------------------------------------- | ------ | ------------------------------------- | ----------------------------------------------------------------------- |
| `Cannot find implementation or library stub`      | mypy   | package not installed where mypy runs | run mypy **from the venv** that has the deps                            |
| `Library stubs not installed for "requests"`      | mypy   | package ships no type hints           | install stubs: `types-requests`, `pandas-stubs`                         |
| `Incompatible types in assignment (None, Module)` | mypy   | `x = None` in the `except`            | annotate as <code>ModuleType &#124; None</code>, or use `import_module` |
| `F401 'x' imported but unused`                    | flake8 | imported only to test availability    | use `find_spec` instead of importing                                    |
| `E402 module level import not at top of file`     | flake8 | import after other code               | move it into a function                                                 |
| one unavoidable line                              | both   | —                                     | `# type: ignore[import-not-found]` / `# noqa: F401` (narrow, with code) |

`typing.TYPE_CHECKING` is `False` at runtime and `True` for mypy:

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:            # only the type checker executes this
    import pandas as pd

def summary(df: "pd.DataFrame") -> None: ...   # quoted: pd does not exist at runtime
```

Which of numpy / pandas / matplotlib / requests ship their own type hints? Check with mypy in a venv that has them: the answer decides which stubs you need.

## 8. numpy · pandas · matplotlib: the minimum

```
numpy  ndarray   ──▶   pandas DataFrame   ──▶   matplotlib Figure ──▶ .png
(raw numbers,          (labelled columns,       (Axes = one plot,
 one dtype, fast)       stats, grouping)          savefig, close)
```

### numpy: generate data

| Call                                   | Gives                                     |
| -------------------------------------- | ----------------------------------------- |
| `rng = np.random.default_rng(42)`      | random `Generator`, seeded = reproducible |
| `rng.normal(loc, scale, size=n)`       | n floats, Gaussian                        |
| `rng.integers(low, high, size=n)`      | n ints in `[low, high)`                   |
| `rng.choice(["a", "b"], size=n)`       | n picks from a list                       |
| `np.linspace(start, stop, n)`          | n evenly spaced floats                    |
| `arr.mean()`, `arr.std()`, `arr.max()` | stats, computed in C (vectorised)         |
| `arr * 2`, `arr > 0`                   | element-wise, no Python loop              |

Seed or no seed: same output on every run (testable) vs a new dataset each time. Your call, be able to justify it.

### pandas: analyse it

| Call                              | Gives                                    |
| --------------------------------- | ---------------------------------------- |
| `pd.DataFrame({"col": arr, ...})` | table from a dict of equal-length arrays |
| `len(df)`, `df.shape`             | row count / (rows, cols)                 |
| `df.head()`                       | first 5 rows                             |
| `df.describe()`                   | count, mean, std, min, quartiles, max    |
| `df["col"].mean()`                | one column (`Series`) → one stat         |
| `df[df["col"] > 0]`               | boolean filtering                        |
| `df.groupby("cat")["col"].mean()` | one stat per category                    |

### matplotlib: save, don't show

| Call                                                  | Why                                              |
| ----------------------------------------------------- | ------------------------------------------------ |
| `matplotlib.use("Agg")`                               | file-only backend, **before** importing `pyplot` |
| `fig, ax = plt.subplots()`                            | object API: one figure, one axes                 |
| `ax.plot(x, y)` / `ax.hist(arr)` / `ax.scatter(x, y)` | draw                                             |
| `ax.set_title()`, `ax.set_xlabel()`                   | labels                                           |
| `fig.savefig("out.png")`                              | write the file                                   |
| `plt.close(fig)`                                      | free the figure                                  |
| ~~`plt.show()`~~                                      | opens a window / blocks: not expected here       |

> [!WARNING]
> The generated `.png` is output, like `__pycache__/` and the venv: decide on purpose whether it belongs in git.

## 9. Test matrix before submitting

| State       | Setup                                            | Expected                                 |
| ----------- | ------------------------------------------------ | ---------------------------------------- |
| No deps     | fresh `python3 -m venv` (empty), activate, run   | missing list + pip & Poetry instructions |
| pip         | `python -m pip install -r requirements.txt`, run | analysis + `.png`                        |
| Poetry      | `poetry install`, `poetry run python loading.py` | analysis + `.png`                        |
| Partial     | uninstall one package (`pip uninstall`)          | only that one reported                   |
| Lint        | `flake8`, `mypy` from the venv with deps         | only import-related errors, if any       |
| Fresh clone | `git clone` elsewhere, redo pip + Poetry         | no file missing, no stray artifact       |

> [!TIP]
> `poetry check` validates `pyproject.toml`; `python -m pip install -r requirements.txt --dry-run` validates `requirements.txt` without touching the env.

## 10. Defense questions to prepare

- Why does `pip install pandas` outside a venv "pollute" something, and what exactly?
- What does `poetry.lock` guarantee that `requirements.txt` does not? Should it be committed?
- Distribution name vs import name: give an example where they differ.
- `find_spec` vs `import_module` vs `try/except ImportError`: why this choice?
- What does `matplotlib.use("Agg")` change, and why before `pyplot`?
- Why is a numpy array faster than a Python list for `mean()`?
- What would a reviewer see if they run your script with no dependency installed?
