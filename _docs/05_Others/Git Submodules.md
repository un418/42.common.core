## Add a project as a submodule

```bash
git submodule add <repo-URL> <folder-name>
git add .gitmodules <folder-name>
git commit -m "<project> - add submodule"
```

---

## Update the submodule

```bash
# 1. Commit inside the project repo
cd <folder-name>
git add .
git commit -m "..."
git push

# 2. Update the pointer in the monorepo
cd ..
git add <folder-name>
git commit -m "<project> - update submodule"
```

---

## Clone the monorepo with submodules

```bash
git clone --recurse-submodules <monorepo-URL>

# If already cloned without:
git submodule update --init --recursive
```

---

## Remove the files / the submodule

```bash
# Your machine only
git submodule deinit <folder>          # empty the folder
git submodule update --init <folder>   # bring the files back

# Everyone: remove the submodule from the monorepo
git submodule deinit <folder>
git rm <folder>
git commit -m "<project> - remove submodule"
```

> [!WARNING]
> Push everything from the submodule first. If `deinit` refuses because of local changes, check them before using `--force`.

A copy of the clone stays in `.git/modules/<folder>`. The sub-repo on the remote is not touched.

---

## Change the URL

```bash
git config -f .gitmodules submodule.<folder>.url <new-URL>
git submodule sync <folder>   # copy it to the local config
git add .gitmodules
```

HTTPS lets anyone clone a public repo without an SSH key.

---
## How it works

The parent repo only stores a **SHA** + the URL of the sub-repo.  
The `<folder-name>/` directory is an independent Git repo — its commits belong to it alone.

See also: [[Git Mono Repo]]
