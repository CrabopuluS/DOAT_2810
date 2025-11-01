"""Tests for processing local directories."""
from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from zip_renamer.processing import process_directory


def create_file(path: Path, content: bytes) -> None:
    path.write_bytes(content)


def test_process_directory_renames_files_and_creates_zip(tmp_path: Path) -> None:
    folder_a = tmp_path / "1098627423"
    folder_a.mkdir()
    create_file(folder_a / "a.jpg", b"image1")
    create_file(folder_a / "b.jpg", b"image2")

    folder_b = tmp_path / "10000017"
    folder_b.mkdir()
    create_file(folder_b / "c.png", b"image3")

    result_path = process_directory(tmp_path)

    assert result_path == tmp_path / "result.zip"
    assert result_path.exists()

    assert sorted(file.name for file in folder_a.iterdir()) == [
        "1098627423_1.jpg",
        "1098627423_2.jpg",
    ]
    assert sorted(file.name for file in folder_b.iterdir()) == ["10000017_1.png"]

    with zipfile.ZipFile(result_path, "r") as archive:
        assert sorted(archive.namelist()) == [
            "10000017_1.png",
            "1098627423_1.jpg",
            "1098627423_2.jpg",
        ]
        assert archive.read("1098627423_1.jpg") == b"image1"
        assert archive.read("1098627423_2.jpg") == b"image2"
        assert archive.read("10000017_1.png") == b"image3"


def test_process_directory_allows_repeated_runs(tmp_path: Path) -> None:
    folder = tmp_path / "555"
    folder.mkdir()
    create_file(folder / "x.jpg", b"one")
    create_file(folder / "y.jpg", b"two")

    first_result = process_directory(tmp_path)
    assert first_result.exists()

    second_result = process_directory(tmp_path)
    assert second_result.exists()

    with zipfile.ZipFile(second_result, "r") as archive:
        assert sorted(archive.namelist()) == ["555_1.jpg", "555_2.jpg"]


def test_process_directory_requires_existing_directory(tmp_path: Path) -> None:
    missing = tmp_path / "absent"
    with pytest.raises(ValueError):
        process_directory(missing)


def test_process_directory_requires_subdirectories(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        process_directory(tmp_path)


def test_process_directory_rejects_name_conflicts(tmp_path: Path) -> None:
    folder = tmp_path / "123"
    folder.mkdir()
    create_file(folder / "000.jpg", b"one")
    create_file(folder / "123_1.jpg", b"two")

    with pytest.raises(RuntimeError):
        process_directory(tmp_path)
