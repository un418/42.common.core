## Python dependency versions

> [!TIP]
> Latest version of a package for a given Python (here 3.10), with the experimental `pip index`:
> `pip index versions flake8 --python-version 3.10 | head -1`

## Find a compatible version

1. **Read your minimum** Python in `pyproject.toml` (`requires-python`)
2. **Query** with that minimum, one package at a time (drop `| head -1` to list all versions)
3. **Write** the constraint (see below)
4. **Try** without touching any file: `poetry add --group dev "flake8@>=7.4.1,<8.0.0" --dry-run`
5. **Add** (same command without `--dry-run`), then **read the diff** and run lint + tests

> [!WARNING]
> - `poetry add flake8` with no constraint picks a recent version, then **fails** if it does not support the **whole** `requires-python` range
> - `pip index versions --python-version`: **filters** the search

## Write the constraint

- **Lower bound**: a version that supports your minimum Python **and** that you tested
- **Upper bound**: the next major version (`7.x` → `<8.0.0`)
- **Moving** a dependency to another group: **keep** its constraint, moving is not upgrading
- **Quotes** around `pkg@constraint`: `<` and `>` mean something to the shell

- Spec syntax (`==`, `~=`, `^`): see [Python 8 concepts](../../99_Projects/M2/M2_Python_8_concepts.md)
- `^` is Poetry syntax, not valid in `[project]`

## Upper bound: why?

- **Protects** against a new major version (semantic versioning: may break things)
- **Matters** when versions are resolved again (`poetry update`, `pip install` of your package)
- `poetry install` follows `poetry.lock` as long as it is in sync
- **Library** runtime deps: a cap can cause conflicts for your users, think twice
- **Dev tools**: optional but useful, a new major linter can report new errors

> [!NOTE]
> **PyPI** (pypi.org) = package index · **PyPy** = another Python interpreter
