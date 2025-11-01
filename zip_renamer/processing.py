"""Processing utilities for working with local directories."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List
import zipfile


@dataclass(frozen=True)
class RenamedFile:
    """Representation of a file renamed during processing."""

    original_path: Path
    renamed_path: Path


def process_directory(directory: str | Path, result_name: str = "result.zip") -> Path:
    """Rename files inside subdirectories and create an aggregated ZIP archive.

    Parameters
    ----------
    directory:
        Path to the root directory that contains subdirectories with files.
    result_name:
        Name of the resulting ZIP archive that will be stored inside ``directory``.

    Returns
    -------
    Path to the created ZIP archive.

    Raises
    ------
    ValueError
        If ``directory`` does not exist, is not a directory, or does not contain
        any subdirectories with files for processing.
    RuntimeError
        If renaming a file would overwrite an existing unrelated file.
    """

    root = Path(directory).expanduser().resolve()
    if not root.exists():
        raise ValueError("Указанная папка не существует")
    if not root.is_dir():
        raise ValueError("Указанный путь не является папкой")

    subdirectories = sorted([path for path in root.iterdir() if path.is_dir()])
    if not subdirectories:
        raise ValueError("Папка не содержит вложенных каталогов для обработки")

    renamed_files: List[RenamedFile] = []
    for folder in subdirectories:
        renamed_files.extend(_rename_files_in_folder(folder))

    if not renamed_files:
        raise ValueError("Во вложенных папках отсутствуют файлы для обработки")

    result_path = root / result_name
    if result_path.exists():
        if result_path.is_file():
            result_path.unlink()
        else:
            raise RuntimeError("Невозможно создать результат: объект result уже существует")

    _create_result_archive(result_path, [item.renamed_path for item in renamed_files])
    return result_path


def _rename_files_in_folder(folder: Path) -> List[RenamedFile]:
    files = sorted(path for path in folder.iterdir() if path.is_file())
    renamed: List[RenamedFile] = []

    for index, file_path in enumerate(files, start=1):
        new_name = f"{folder.name}_{index}{file_path.suffix}"
        new_path = file_path.with_name(new_name)

        if new_path == file_path:
            renamed.append(RenamedFile(file_path, new_path))
            continue

        if new_path.exists():
            raise RuntimeError(
                "Невозможно переименовать файл: целевое имя уже существует"
            )

        file_path.rename(new_path)
        renamed.append(RenamedFile(file_path, new_path))

    return renamed


def _create_result_archive(result_path: Path, files: Iterable[Path]) -> None:
    with zipfile.ZipFile(result_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(files):
            archive.write(file_path, arcname=file_path.name)
