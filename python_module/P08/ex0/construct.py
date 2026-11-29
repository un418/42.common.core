#!/usr/bin/env python3

import sys
import site


def in_venv() -> bool:
    return sys.prefix != sys.base_prefix


def print_global_python(current_python: str) -> None:
    print()
    print("MATRIX STATUS: You're still plugged in")
    print()
    print(f"Current Python: {current_python}")
    print("Virtual Environment: None detected")
    print()
    print("WARNING: You're in the global environment!")
    print("The machines can see everything you install.")
    print()
    print("To enter the construct, run:")
    print("python -m venv matrix_env")
    print("source matrix_env/bin/activate # On Unix")
    print("matrix_env\\Scripts\\activate # On Windows")
    print()
    print("Then run this program again.")


def print_venv(
    current_python: str,
    env_name: str,
    env_path: str,
    packages_path: str,
) -> None:
    print()
    print("MATRIX STATUS: Welcome to the construct")
    print()
    print(f"Current Python: {current_python}")
    print(f"Virtual Environment: {env_name}")
    print(f"Environment Path: {env_path}")
    print()
    print("SUCCESS: You're in an isolated environment!")
    print("Safe to install packages without affecting")
    print("the global system.")
    print()
    print("Package installation path:")
    print(packages_path)


if __name__ == "__main__":

    current_python: str = sys.executable
    env_name: str = sys.prefix.split("/")[-1]
    env_path: str = sys.prefix
    packages_path: str = site.getsitepackages()[0]

    if in_venv():
        print_venv(
            current_python, env_name, env_path, packages_path
        )
    else:
        print_global_python(current_python)
