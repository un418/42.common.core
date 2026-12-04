# Python virtual environments

A venv is a directory with its own `site-packages`, built on top of an already installed Python. It isolates **installed packages** only: the standard library comes from the base Python, and it is not a sandbox.

## Useful bash cmd

```bash
python3 -m venv .venv                        # create
source .venv/bin/activate                    # activate
echo $VIRTUAL_ENV                            # show venv path (empty = none)
which python                                 # should point into .venv/bin/
python -m pip install -r requirements.txt    # install deps
python -m pip freeze > requirements.txt      # save deps
python -m site                               # sys.path + user site info
python -c "import sys; print(sys.prefix != sys.base_prefix)"  # True = in a venv
deactivate                                   # leave
rm -rf .venv                                 # delete
```

## The 3 package locations

| Where Python runs from             | venv | user | global |
| ---------------------------------- | ---- | ---- | ------ |
| Outside any venv                   | ❌    | ✅    | ✅      |
| Regular venv                       | ✅    | ❌    | ❌      |
| venv with `--system-site-packages` | ✅    | ✅    | ✅      |

✅ means *allowed*: a directory only lands in `sys.path` if it exists.

## Commands (macOS / Linux)

### Lifecycle

| Goal                          | Command                                        |
| ----------------------------- | ---------------------------------------------- |
| Create                        | `python3 -m venv .venv`                        |
| Create, seeing outer packages | `python3 -m venv --system-site-packages .venv` |
| Recreate from scratch         | `python3 -m venv --clear .venv`                |
| Activate                      | `source .venv/bin/activate`                    |
| Leave                         | `deactivate`                                   |
| Run without activating        | `.venv/bin/python script.py`                   |
| Delete (after `deactivate`)   | `rm -rf .venv`                                 |

On Windows, activate with `.venv\Scripts\activate`.

Activation mostly puts the venv's `bin/` first in `PATH` and sets `VIRTUAL_ENV`. Calling the venv's `python` directly uses the venv too.

> [!WARNING]
> A venv is not relocatable: some of its files hold absolute paths. Don't move or commit it; add it to `.gitignore` and recreate it.

Shell aliases: see [dev_env.md](dev_env.md#shell-aliases-zsh).

## Packages

Prefer `python -m pip` to a bare `pip`: it guarantees which Python gets the package.

| Goal                   | Command                                     |
| ---------------------- | ------------------------------------------- |
| Which Python is pip on | `python -m pip --version`                   |
| Install                | `python -m pip install <pkg>`               |
| Uninstall              | `python -m pip uninstall <pkg>`             |
| List                   | `python -m pip list`                        |
| Details and location   | `python -m pip show <pkg>`                  |
| Freeze dependencies    | `python -m pip freeze > requirements.txt`   |
| Reinstall them         | `python -m pip install -r requirements.txt` |

With `--system-site-packages`, add `--local` to `freeze` to leave out global packages.

Version constraints: see [python_dependency_versions.md](python_dependency_versions.md).

## Inspect

`python -m site` prints `sys.path` and the user site info in one go.

### `sys`: the running interpreter

| Tool               | Gives                                      |
| ------------------ | ------------------------------------------ |
| `sys.executable`   | Path of the Python being used              |
| `sys.version_info` | Version, comparable: `>= (3, 10)`          |
| `sys.platform`     | `"darwin"`, `"linux"`, `"win32"`           |
| `sys.prefix`       | Root of the current environment            |
| `sys.base_prefix`  | Root of the base Python                    |
| `sys.path`         | Directories searched by `import`, in order |
| `sys.modules`      | Already loaded modules (dict)              |

In a venv: `sys.prefix != sys.base_prefix`.

### `site`: installed packages

| Tool                         | Gives                                                                |
| ---------------------------- | -------------------------------------------------------------------- |
| `site.getsitepackages()`     | **List** of the environment's `site-packages`, user one not included |
| `site.getusersitepackages()` | Path of the user `site-packages` (`str`)                             |
| `site.getuserbase()`         | Root of the user level (`str`)                                       |
| `site.ENABLE_USER_SITE`      | Is the user level allowed?                                           |
| `site.PREFIXES`              | Roots used to build the `getsitepackages()` list                     |

Prefer the `get...()` functions to the `USER_SITE` / `USER_BASE` constants, which can be `None` until computed.

> [!TIP]
> An installed package fails to import? Compare `sys.executable` with the Python shown by `python -m pip --version`.
