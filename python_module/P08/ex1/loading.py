#!/usr/bin/env python3

import os
import sys
import importlib


def check_dependencies() -> None:
    missing_dep = False
    deps: dict[str, str] = {
        "pandas": "Data manipulation",
        "numpy": "Numerical computation",
        "matplotlib": "Visualization"
    }

    print("Checking dependencies:")
    for mod_name, usage in deps.items():
        try:
            mod = importlib.import_module(mod_name)
        except ModuleNotFoundError:
            print(f"[ERROR] {mod_name} not installed  -  {usage} missing")
            missing_dep = True
        else:
            print(f"[OK] {mod_name} {mod.__version__} - {usage} ready")

    if missing_dep:
        print("\nError: Some dependancies are missing !\n"
              "Install them with:\n"
              "  - pip install -r requirements.txt\n"
              "  - poetry install",
              file=sys.stderr
              )
        sys.exit(1)


def main() -> None:
    print("\nLOADING STATUS: Loading programs...\n")
    check_dependencies()


if __name__ == "__main__":
    main()
