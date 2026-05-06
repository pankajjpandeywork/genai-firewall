import argparse
import json
import os
import sys

import requests

DEFAULT_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")


def _analyze(input_path: str, output_path: str) -> int:
    try:
        with open(input_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: failed to read input {input_path}: {e}", file=sys.stderr)
        return 2

    url = DEFAULT_BASE_URL.rstrip("/") + "/analyze"
    try:
        resp = requests.post(url, json=payload, timeout=10)
    except requests.RequestException as e:
        print(f"error: request to {url} failed: {e}", file=sys.stderr)
        return 3

    if resp.status_code != 200:
        print(
            f"error: API returned {resp.status_code}: {resp.text}",
            file=sys.stderr,
        )
        return 4

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(resp.json(), f, indent=2)
        f.write("\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cli.py")
    sub = parser.add_subparsers(dest="command", required=True)
    analyze = sub.add_parser("analyze", help="Send a request to /analyze and write the response.")
    analyze.add_argument("--input", required=True, help="Path to JSON request body.")
    analyze.add_argument("--output", required=True, help="Path to write JSON response to.")

    args = parser.parse_args(argv)
    if args.command == "analyze":
        return _analyze(args.input, args.output)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
