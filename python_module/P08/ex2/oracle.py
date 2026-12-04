#!/usr/bin/env python3

try:
    import os
    import sys
    import dotenv
except ImportError as e:
    print(f"ImportError: module {e.name} is missing", file=sys.stderr)
    print("Install it with: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)


class ConfigMissingError(Exception):
    ...


def check_env_file_presence(env_path: str) -> None:
    if not os.path.isfile(env_path):
        print(" [WARN] .env file not found - Use Default and ENV values")
    else:
        print(" [OK] .env file found")


def check_missing_config(mandatory_config: set[str]) -> None:
    # env file should be loaded before
    # give elements that are in mandatory_config but not in os.environ
    missing_config = set(mandatory_config) - set(os.environ)
    if missing_config:
        raise ConfigMissingError(f"{missing_config}\n"
                                 "Add them to the .env file "
                                 "or export them in your shell")
    print(" [OK] All mandatory config are present")


def get_config_in_shell(mandatory_config: set[str]) -> set[str]:
    return set(os.environ).intersection(set(mandatory_config) | {"LOG_LEVEL"})


def check_mode() -> None:
    valid_mode = {"development", "production"}
    current_mode = os.environ["MATRIX_MODE"]
    if current_mode not in valid_mode:
        raise ValueError("MATRIX_MODE not valid !\n\n"
                         f"current: {current_mode}\n"
                         'Authorized: "development"|"production"')
    print(" [OK] MATRIX_MODE value is valid")


def config_manager() -> None:
    print("Configuration loaded:")

    mode = os.environ["MATRIX_MODE"]
    prod = False
    if mode == "production":
        prod = True
    print(f' Mode: {mode}')

    if prod:
        database = "Connected to cloud production instance"
        api_access = "Authenticated (Prod)"
        log_level = "INFO (enforced)"  # enforce log_level in prod
        network = "Online"
    else:
        database = "Connected to local instance"
        api_access = "Authenticated (Dev)"
        log_level = os.environ.get("LOG_LEVEL", default="DEBUG")
        network = "Local"

    print(f" Database: {database}")
    print(f" API Access: {api_access}")
    print(f" Log Level: {log_level}")
    print(f" Zion Network: {network}")


def check_secret(env_path: str) -> None:
    if "API_KEY" in dotenv.dotenv_values(env_path):
        print(" [CRITICAL] Hardcoded secret detected in .env")
    else:
        print(" [OK] No hardcoded secrets detected")


def check_overrides(overrides: set[str]) -> None:
    if overrides:
        print(" [OK] Production overrides available")
    else:
        print(" [WARN] No Production overrides used")


def check_env_file(mandatory_config: set[str], env_path: str) -> None:
    valid_config = mandatory_config - {"API_KEY"}
    env_file_values = dotenv.dotenv_values(env_path)
    missing_config = valid_config - set(env_file_values)
    if not env_file_values:
        print(" [WARN] No .env file loaded")
    elif missing_config:
        print(" [WARN] .env file NOT properly configured")
    else:
        print(" [OK] .env file properly configured")


def main() -> None:
    mandatory_config: set[str] = {
        "MATRIX_MODE",
        "DATABASE_URL",
        "API_KEY",
        # "LOG_LEVEL",
        "ZION_ENDPOINT"
    }

    # .env next to the script, whatever the current directory running the .py
    env_path = os.path.join(os.path.dirname(__file__), ".env")

    print("\nORACLE STATUS: Reading the Matrix...\n")

    # need to save before loading env file
    preset_in_shell = get_config_in_shell(mandatory_config)
    try:
        print("Pre check:")
        check_env_file_presence(env_path)
        dotenv.load_dotenv(env_path)
        check_missing_config(mandatory_config)
        check_mode()
        print()

        config_manager()
        print()

        print("Environment security check:")
        check_secret(env_path)
        check_env_file(mandatory_config, env_path)
        check_overrides(preset_in_shell)
    except (
            ConfigMissingError,
            ValueError,
            OSError
            ) as e:
        print("\n[Oracle caught an error you need to fix]", file=sys.stderr)
        print(f"-> {e.__class__.__name__}: {e}", file=sys.stderr)
        sys.exit(1)
    else:
        print("\nThe Oracle sees all configurations.")


if __name__ == "__main__":
    main()
