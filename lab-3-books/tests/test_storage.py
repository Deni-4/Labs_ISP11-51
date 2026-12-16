"""Тесты хранения данных; используются временные файлы pytest."""
import json

import pytest

import storage
from library import Book


def valid_record(**changes):
    record = {
        "author": "Автор", "title": "Книга", "year": 2000,
        "genre": "роман", "is_read": False, "rating": 0,
    }
    record.update(changes)
    return record


def test_check_record_accepts_valid_record():
    book = storage.check_record(valid_record())
    assert isinstance(book, Book)
    assert book.title == "Книга"


def test_check_record_strips_text_and_fills_empty_genre():
    book = storage.check_record(valid_record(author=" Автор ", title=" Книга ", genre=" "))
    assert book.author == "Автор"
    assert book.genre == "не указан"


@pytest.mark.parametrize("record", [None, [], "text", {}, valid_record(author=" "),
    valid_record(title=""), valid_record(year=True), valid_record(year=0),
    valid_record(is_read=1), valid_record(rating=6), valid_record(rating=-1)])
def test_check_record_rejects_invalid_record(record):
    assert storage.check_record(record) is None


def test_load_books_reads_valid_records(tmp_path, monkeypatch):
    path = tmp_path / "books.json"
    path.write_text(json.dumps([valid_record()]), encoding="utf-8")
    monkeypatch.setattr(storage, "DATA_FILE", str(path))
    books = storage.load_books()
    assert len(books) == 1
    assert books[0].title == "Книга"


def test_load_books_returns_empty_when_file_missing(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(storage, "DATA_FILE", str(tmp_path / "missing.json"))
    assert storage.load_books() == []
    assert "не найден" in capsys.readouterr().out


def test_load_books_skips_invalid_records(tmp_path, monkeypatch, capsys):
    path = tmp_path / "books.json"
    path.write_text(json.dumps([valid_record(), {"bad": "record"}]), encoding="utf-8")
    monkeypatch.setattr(storage, "DATA_FILE", str(path))
    assert len(storage.load_books()) == 1
    assert "повреждена" in capsys.readouterr().out


def test_load_books_handles_invalid_json_and_creates_backup(tmp_path, monkeypatch, capsys):
    path = tmp_path / "books.json"
    backup = tmp_path / "books_broken.json"
    path.write_text("{broken", encoding="utf-8")
    monkeypatch.setattr(storage, "DATA_FILE", str(path))
    monkeypatch.setattr(storage, "BROKEN_FILE", str(backup))
    assert storage.load_books() == []
    assert backup.read_text(encoding="utf-8") == "{broken"
    assert "повреждён" in capsys.readouterr().out


def test_load_books_rejects_non_list_json(tmp_path, monkeypatch, capsys):
    path = tmp_path / "books.json"
    path.write_text(json.dumps({"books": []}), encoding="utf-8")
    monkeypatch.setattr(storage, "DATA_FILE", str(path))
    assert storage.load_books() == []
    assert "неверный формат" in capsys.readouterr().out


def test_save_books_writes_json_to_temp_path(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    monkeypatch.setattr(storage, "DATA_DIR", str(data_dir))
    monkeypatch.setattr(storage, "DATA_FILE", str(data_dir / "books.json"))
    assert storage.save_books([Book("Автор", "Книга", 2000, "роман")]) is True
    saved = json.loads((data_dir / "books.json").read_text(encoding="utf-8"))
    assert saved[0]["title"] == "Книга"


def test_save_report_writes_lines_to_temp_path(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    report = data_dir / "report.txt"
    monkeypatch.setattr(storage, "DATA_DIR", str(data_dir))
    monkeypatch.setattr(storage, "REPORT_FILE", str(report))
    assert storage.save_report(["Всего книг: 1"]) is True
    assert "Всего книг: 1" in report.read_text(encoding="utf-8")
