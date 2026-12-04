- https://choosealicense.com/
- https://www.youtube.com/watch?v=WRZINg_KPWA
- https://www.youtube.com/watch?v=TnMn02CwirY
  * https://www.geeksforgeeks.org/python/python-dsa-libraries/
	  * Lib for graph
- https://en.wikipedia.org/wiki/Maze_generation_algorithm
- https://en.wikipedia.org/wiki/Maze-solving_algorithm
- https://medium.com/@nacerkroudir/randomized-depth-first-search-algorithm-for-maze-generation-fb2d83702742
- https://github.com/NacerKROUDIR/MazeGeneration/blob/main/Maze_Generator.py
- https://professor-l.github.io/mazes/

* https://python-poetry.org/docs/managing-dependencies/#group-include-pep735

# ToDo

> [!IMPORTANT]
> - [ ] `a_maze_ing.py` menu: `except Exception: print(e)` hides any error (stdout, exit 0) → stderr + exit 42 ([PR #54](https://github.com/un418/a_maze_ing/pull/54))

- [x] Class reorganization
- [x] DFS generator + animation
- [x] Logo
	- [ ] (Bonus) Logo scaling
- [x] Resolution algorithm
- [ ] Animate Braider
- [ ] School + teammate machines: `poetry --version` (≥ 2.3), `pipx --version`, `python3 -m pip --version`, `python3 -m venv /tmp/t && echo venv ok`
- [x] After the wheel commit ([#41](https://github.com/un418/a_maze_ing/issues/41)): `make build` again → `git status` shows no change
- [ ] `make test`: check the solution path against the walls
- [ ] `make lint` clean before the defense
- [ ] Replace `except Exception` placeholders
- [ ] `DeadEndSolver.walk`: raise a controlled error at a dead end instead of returning `""` (`KeyError` traceback), even with the width-8 logo fixed ([#52](https://github.com/un418/a_maze_ing/issues/52))
- [ ] Docstrings: another full pass (incl. `config_parser` Raises)
	- [x] Since [PR #54](https://github.com/un418/a_maze_ing/pull/54): `MazeGenerator` + `Logo.gen_coordset` still say "MazeLogoError if < 8", `MazeLogoError` lost its first line
- [ ] README: package split, `Planning` section, BFS in `Maze solving`
	- Refs: [Fowler, PresentationDomainDataLayering](https://martinfowler.com/bliki/PresentationDomainDataLayering.html) · [Service Layer](https://herrera-ignacio.github.io/architect-handbook/legacy/design-patterns/domain-logic/service-layer)
	- `MazeGenerator` = Facade: [Refactoring.guru](https://refactoring.guru/design-patterns/facade/python/example) · [TutorialsPoint](https://tutorialspoint.com/python_design_patterns/python_design_patterns_facade.htm)

## Optional improvements (later)

- [ ] BFS: `list.pop(0)` is O(n) → look for a proper queue structure
- [ ] BFS: `_was_seen` also adds to `seen`, the name hides it
- [ ] `a_maze_ing.py`: `ValidationError` redundant next to `ValueError` (pydantic's one subclasses `ValueError`)
- [ ] Docstrings style: summary on the same line as `"""` (Google / rest of repo), André's new ones in `maze_app`, `OutputFile` start on the next line
- [ ] Braider: `_3x3_scan` fail fast (stop at the first closed wall), Andre agreed on [PR #20](https://github.com/un418/a_maze_ing/pull/20)
- [ ] (Very optional) Braider: sides always tried N→E→S→W, so ~3/4 of openings are N/S → pick at random, from the same seeded `Random` as the DFS so `SEED` stays reproducible

## Logo

```
4     y 2 2 2
4     y - - 2
4 4 4 x 2 2 2
    4 x 2 - -
    4 x 2 2 2
```

## Poetry

| Role                | Command                                                    | What it does                                                                |
| ------------------- | ---------------------------------------------------------- | --------------------------------------------------------------------------- |
| **Dependencies**    | `poetry add` / `poetry lock`                               | Adds deps to `pyproject.toml`, pins exact versions in `poetry.lock`         |
| **Venv**            | `poetry install`                                           | **Creates the venv automatically** if missing, then installs the deps in it |
| **Venv (deps only)** | `poetry install --no-root`                                | Same, but without installing the project itself                             |
| **Execution**       | `poetry run <cmd>`                                         | Runs a command inside the venv without activating it                        |
| **Activation**      | `eval $(poetry env activate)`                              | Activates the venv in the shell (`poetry shell` is gone in Poetry 2.x)      |
| **Venv management** | `poetry env info` / `poetry env use` / `poetry env remove` | Shows where the venv is, picks the Python version, deletes it               |
| **Dev deps**        | `poetry add --group dev <pkg>`                             | Dev-only dependency, not shipped with the package                           |
| **Inspect**         | `poetry remove <pkg>` / `poetry show --tree` / `poetry check` | Removes a dep / shows the dependency tree / validates `pyproject.toml`   |
| **Version**         | `poetry version patch\|minor\|major`                       | Bumps the version, so the `mazegen-X.Y.Z-...` filename                      |
| **Build**           | `poetry build`                                             | Produces the `.whl` and the `.tar.gz`                                       |
| **Build (wheel)**   | `poetry build -f wheel -o .`                               | Only the `.whl`, at the root (Makefile `build` rule)                        |
| **Publishing**      | `poetry publish`                                           | Uploads the package to PyPI                                                 |

- **`pyproject.toml` blocks**: `[project]` = package info + runtime deps · `[build-system]` = who builds it (`poetry-core`) · `[tool.poetry] packages` = folders shipped in the package (`mazegen`)
- **Defense**: rebuild in a fresh venv, maybe without Poetry → `pip install build` then `python -m build` works thanks to `[build-system]`, test it once before

- **Venv location**: global cache by default (`~/Library/Caches/pypoetry/virtualenvs/`), check with `poetry env info --path`. `virtualenvs.in-project` → `.venv/` at the root
- **Build output**: `poetry build -o .` writes the artifacts at the root instead of `dist/`.
	  ⚠️ never combine with `--clean` (it would empty the root)
- **No clean command**: delete the artifacts manually (Makefile `clean` rule)
- **`poetry.lock`** is committed: same versions for both of us
- **Dependency groups**: `mypy` / `flake8` are dev tools, not runtime deps

## Dependency versions
- Latest version of a package for Python 3.10:
  `pip index versions <package> --python-version 3.10 | head -1`
- It gives the **newest** one, not the minimum you need
- Full method: [Python dependency versions](../../02_Python/01_tooling/python_dependency_versions.md)

## Test the wheel by hand

```bash
# Build the wheel
make build
# Create a temp folder outside the repo, and bring the wheel into it
TMP=$(mktemp -d)
cp mazegen-*.whl "$TMP"
# Create an empty venv and activate it
cd "$TMP"
python3 -m venv venv
source venv/bin/activate
# Should be empty
pip list
# Install the wheel
pip install mazegen-*.whl
# Should have mazegen now
pip list
# Check "Location" must be in venv/
pip show mazegen
# Use it: a solution (list of cells) must be printed
python -c 'from mazegen import MazeGenerator; print(MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14), perfect=True, seed=42).solution)'
# Leave the venv and go back to the repo
deactivate
cd -
```
