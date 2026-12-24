import argparse
import json
import sys

parser = argparse.ArgumentParser()
parser.add_argument("--config", required=True, help="Path to the JSON configuration file")
args = parser.parse_args()

print(args.config)

try:
    with open(args.config, "r", encoding="utf-8") as file:
        config = json.load(file)

except FileNotFoundError:
    print(f"Error: Configuration file not found: '{args.config}'", file=sys.stderr)
    sys.exit(1)

except json.JSONDecodeError:
    print(f"Error: Invalid JSON in configuration file: '{args.config}'", file=sys.stderr)
    sys.exit(1)

except OSError as error:
    print(f"Error: Unable to read configuration file: '{args.config}': {error}", file=sys.stderr)
    sys.exit(1)

except UnicodeDecodeError:
    print(f"Error: Configuration file must be encoded in UTF-8: '{args.config}'", file=sys.stderr)
    sys.exit(1)

print(config)
