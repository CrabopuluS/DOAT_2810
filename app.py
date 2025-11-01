"""Command-line interface for processing local directories."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from zip_renamer import process_directory


def parse_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Переименовывает файлы во вложенных папках и собирает их в архив result.zip"
        )
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Путь к папке, содержащей подкаталоги с файлами",
    )
    parser.add_argument(
        "--result-name",
        default="result.zip",
        help="Имя создаваемого ZIP архива (по умолчанию result.zip)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_arguments(argv)
    try:
        result_path = process_directory(args.directory, result_name=args.result_name)
    except (ValueError, RuntimeError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    print(f"Создан архив: {result_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
