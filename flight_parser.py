
"""Flight Schedule Parser and Query Tool - command-line entry point."""

import sys
import argparse
import json
import logging
from pathlib import Path
from datetime import datetime

from validator import load_airports
from csv_loader import parse_files
from query import run_queries

STUDENT_ID = "241ADB185"
FIRST_NAME = "Senthury"
LAST_NAME = "Vijayakumar"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Flight Schedule Parser and Query Tool")

    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("-i", help="Input CSV file")
    source.add_argument("-d", help="Folder containing CSV files")
    source.add_argument("-j", help="Existing JSON database")

    parser.add_argument("-a", help="Airports file")
    parser.add_argument("-o", help="Output database JSON file")
    parser.add_argument("-q", help="Query JSON file")
    parser.add_argument("-r", help="Response output folder")

    args = parser.parse_args(argv)

    if args.o and args.j:
        parser.error("-o cannot be used with -j")

    if (args.i or args.d) and not args.a:
        parser.error("-a is required with -i or -d")

    if args.a and args.j:
        parser.error("-a cannot be used with -j")

    logger = logging.getLogger("flight_parser")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.propagate = False

    try:
        if args.i or args.d:
            if args.i:
                paths = [args.i]
                if not Path(args.i).is_file():
                    raise FileNotFoundError(args.i)
            else:
                folder = Path(args.d)
                if not folder.is_dir():
                    raise FileNotFoundError(args.d)
                paths = sorted(str(p) for p in folder.glob("*.csv"))
                if not paths:
                    raise ValueError("The folder contains no CSV files")

            airports = load_airports(args.a)
            records, errors = parse_files(paths, airports)

            db_path = Path(args.o) if args.o else Path("db.json")
            db_path.parent.mkdir(parents=True, exist_ok=True)

            with db_path.open("w", encoding="utf-8") as file:
                json.dump(records, file, indent=4)

            log_path = db_path.parent / "errors.log"
            handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
            handler.setFormatter(logging.Formatter(
                "%(asctime)s %(levelname)s %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S"
            ))
            logger.addHandler(handler)

            for error in errors:
                logger.warning("%s", error)

        else:
            db_path = Path(args.j)
            with db_path.open("r", encoding="utf-8") as file:
                records = json.load(file)

            if not isinstance(records, list):
                raise ValueError("The JSON database must contain an array")

        if args.q:
            with open(args.q, "r", encoding="utf-8") as file:
                queries = json.load(file)

            results = run_queries(records, queries)

            response_folder = Path(args.r) if args.r else Path(".")
            response_folder.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M")
            response_name = (
                f"response_{STUDENT_ID}_{FIRST_NAME}_{LAST_NAME}_{timestamp}.json"
            )

            response_path = response_folder / response_name
            with response_path.open("w", encoding="utf-8") as file:
                json.dump(results, file, indent=4)

        return 0

    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    finally:
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


if __name__ == "__main__":
    sys.exit(main())
