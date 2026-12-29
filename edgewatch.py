import argparse
import json
import logging
import logging.handlers
from pathlib import Path
import sys


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="Path to the JSON configuration file")

    return parser.parse_args()


def load_config(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_logging_config(logging_config):
    required_fields = {"file_path": str, "max_bytes": int, "backup_count": int}

    if not isinstance(logging_config, dict):
        raise ValueError("Error: Logging configuration must be a JSON object")

    for key, expected_type in required_fields.items():
        if key not in logging_config:
            raise ValueError(f"Error: Missing required configuration key: 'logging.{key}'")

        if type(logging_config[key]) != expected_type:
            raise ValueError(
                f"Error: Configuration key 'logging.{key}' must be of type '{expected_type.__name__}'"
            )

        if key == "file_path" and logging_config["file_path"].strip() == "":
            raise ValueError("Error: Configuration key 'logging.file_path' must not be empty")

        if key in ["max_bytes", "backup_count"]:
            if logging_config[key] <= 0:
                raise ValueError(
                    f"Error: Configuration key 'logging.{key}' must be greater than zero"
                )


def validate_config(config):
    required_fields = {
        "interfaces": list,
        "services": list,
        "targets": list,
        "check_interval": int,
        "snapshot_interval": int,
        "logging": dict,
    }

    if not isinstance(config, dict):
        raise ValueError("Error: Configuration must be a JSON object")

    for key, expected_type in required_fields.items():
        if key not in config:
            raise ValueError(f"Error: Missing required configuration key: '{key}'")

        if type(config[key]) != expected_type:
            raise ValueError(
                f"Error: Configuration key '{key}' must be of type '{expected_type.__name__}'"
            )

        if key in ["interfaces", "services"]:
            for value in config[key]:
                if not isinstance(value, str) or value.strip() == "":
                    raise ValueError(
                        f"Error: Configuration key '{key}' must contain only non-empty strings"
                    )

        if key == "interfaces" and len(config[key]) == 0:
            raise ValueError("Error: Configuration key 'interfaces' must not be empty")

        if key in ["check_interval", "snapshot_interval"] and config[key] <= 0:
            raise ValueError(f"Error: Configuration key '{key}' must be greater than zero")

    validate_logging_config(config["logging"])


def setup_logging(logging_config):
    logger = logging.getLogger("edgewatch")
    logger.setLevel(logging.INFO)

    directory_path = Path(logging_config["file_path"]).parent
    directory_path.mkdir(parents=True, exist_ok=True)

    ch = logging.handlers.RotatingFileHandler(
        logging_config["file_path"],
        maxBytes=logging_config["max_bytes"],
        backupCount=logging_config["backup_count"],
        encoding="utf-8",
    )
    ch.setLevel(logging.INFO)

    formatter = logging.Formatter("%(asctime)s - %(name)s -%(levelname)s -%(message)s")

    ch.setFormatter(formatter)

    logger.addHandler(ch)

    return logger


def main():
    args = parse_args()

    try:
        config = load_config(args.config)
        validate_config(config)

    except FileNotFoundError:
        error_message = f"Error: Configuration file not found: '{args.config}'"

    except json.JSONDecodeError:
        error_message = f"Error: Invalid JSON in configuration file: '{args.config}'"

    except OSError as error:
        error_message = f"Error: Unable to read configuration file: '{args.config}': {error}"

    except UnicodeDecodeError:
        error_message = f"Error: Configuration file must be encoded in UTF-8: '{args.config}'"

    except ValueError as error:
        error_message = error

    else:
        try:
            logger = setup_logging(config["logging"])

        except OSError as error:
            error_message = f"Error: Unable to initialize logging: {error}"

        else:
            logger.info("EdgeWatch started")

            return 0

    print(error_message, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
