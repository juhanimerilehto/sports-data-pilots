"""Run an example or a local JSON file. No network access is required."""
import argparse
import json
from pathlib import Path
from . import __version__, catalog, describe, demo, run


def main():
    parser = argparse.ArgumentParser(prog="sports-data-pilots", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="action", required=True)
    index = commands.add_parser("list", help="List all pilots")
    index.add_argument("--fi", action="store_true", help="Show questions in Finnish")
    for action, short in [("describe", "Show the input schema, method and limitations"),
                          ("example", "Create a synthetic input document"),
                          ("run", "Analyse an input document or try a synthetic example")]:
        cmd = commands.add_parser(action, help=short)
        cmd.add_argument("pilot", help="Name or number from 1 to 20")
        if action == "run":
            cmd.add_argument("input", type=Path, nargs="?", help="UTF-8 JSON input")
        cmd.add_argument("--output", type=Path, help="New file (existing files are protected)")
    args = parser.parse_args()
    if args.action == "list":
        for item in catalog():
            value = item["question"] if args.fi else item["en"]
            print(f'{item["id"]:02d}  {item["name"]:<15}  {value}')
        return
    try:
        if args.action == "run":
            data = None
            if args.input:
                data = json.loads(args.input.read_text(encoding="utf-8-sig"))
                if not isinstance(data, dict):
                    raise ValueError("Expected a JSON object")
            result = run(args.pilot, data)
        elif args.action == "describe":
            result = describe(args.pilot)
        else:
            result = demo(args.pilot)
        text = json.dumps(result, indent=2, allow_nan=False, ensure_ascii=False,
                          default=lambda obj: obj.tolist())
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="\n") as out:
                out.write(text + "\n")
        else:
            print(text)
    except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
