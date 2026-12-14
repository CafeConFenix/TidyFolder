from pathlib import Path

from tidyfolder.organizer import journal_size, scan_files, unique_path


def test_unique_path_preserves_existing_file(tmp_path: Path) -> None:
    original = tmp_path / "report.txt"
    original.write_text("first", encoding="utf-8")
    candidate = unique_path(original)
    assert candidate == tmp_path / "report (1).txt"
    candidate.write_text("second", encoding="utf-8")
    assert original.read_text(encoding="utf-8") == "first"


def test_unique_path_uses_next_available_suffix(tmp_path: Path) -> None:
    (tmp_path / "photo.png").touch()
    (tmp_path / "photo (1).png").touch()
    assert unique_path(tmp_path / "photo.png").name == "photo (2).png"


def test_scan_files_skips_hidden_and_temporary_files(tmp_path: Path) -> None:
    (tmp_path / "visible.txt").touch()
    (tmp_path / ".hidden.txt").touch()
    (tmp_path / "download.crdownload").touch()
    (tmp_path / "nested").mkdir()
    (tmp_path / "nested" / "also-visible.txt").touch()
    assert {p.name for p in scan_files(tmp_path)} == {"visible.txt", "also-visible.txt"}


def test_scan_files_can_skip_destination_directory(tmp_path: Path) -> None:
    (tmp_path / "source.txt").touch()
    destination = tmp_path / "sorted"
    destination.mkdir()
    (destination / "already-sorted.txt").touch()
    assert [p.name for p in scan_files(tmp_path, skip_dirs={destination})] == ["source.txt"]


def test_journal_size_returns_zero_for_missing_or_invalid_journal(tmp_path: Path) -> None:
    journal = tmp_path / "journal.json"
    assert journal_size(journal) == 0
    journal.write_text("not json", encoding="utf-8")
    assert journal_size(journal) == 0
