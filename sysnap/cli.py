import argparse
import json
import sys

from sysnap import __version__
from sysnap.compare import compare_snapshots
from sysnap.engine import SysnapEngine
from sysnap.utils import setup_logging


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="SYSNAP - System Snapshot Tool",
        epilog="Example: sysnap snapshot --output my_pc.json",
    )
    parser.add_argument("--version", action="version", version=f"sysnap {__version__}")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    snapshot = subparsers.add_parser("snapshot", help="Take a system snapshot")
    snapshot.add_argument(
        "-o", "--output", help="Save to this path with .json and .txt extensions."
    )
    snapshot.add_argument(
        "-s", "--save", action="store_true",
        help="Save to snapshots/ with a timestamp if no output path is provided.",
    )
    snapshot.add_argument("-v", "--verbose", action="store_true", help="Show collection logs")

    compare = subparsers.add_parser("compare", help="Compare two snapshots")
    compare.add_argument("old", help="Path to the old snapshot JSON")
    compare.add_argument("new", help="Path to the new snapshot JSON")
    compare.add_argument("-v", "--verbose", action="store_true", help="Show comparison logs")

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0

    setup_logging(args.verbose)
    engine = SysnapEngine()
    try:
        if args.command == "snapshot":
            data = engine.take_snapshot()
            if args.output is not None or args.save:
                json_path, text_path = engine.save_snapshot(data, args.output)
                print(f"Snapshot saved to {json_path} and {text_path}")
            else:
                # ASCII escaping keeps stdout valid even under a legacy console encoding.
                print(json.dumps(data, indent=2, allow_nan=False))
        else:
            old = engine.load_snapshot(args.old)
            new = engine.load_snapshot(args.new)
            diffs = compare_snapshots(old, new)
            print(f"Comparing {args.old} -> {args.new}...\n")
            print("\n".join(diffs) if diffs else "No significant differences found.")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
