"""Модульные тесты бизнес-логики библиотеки книг."""
import pytest

from library import (
    Book, add_book, book_exists, find_by_author, find_by_title,
    find_by_genre, find_by_years, delete_book, mark_as_read,
    sort_books, get_genres, count_by_author, count_by_genre,
    average_rating, build_report,
)


@pytest.fixture
def books():
    return [
        Book("Лев Толстой", "Война и мир", 1869, "роман", True, 5),
        Book("Фёдор Достоевский", "Преступление и наказание", 1866, "роман", False, 0),
        Book("Антуан де Сент-Экзюпери", "Маленький принц", 1943, "сказка", True, 4),
    ]


def test_book_to_dict():
    book = Book("Автор", "Книга", 2000, "жанр", True, 4)
    assert book.to_dict() == {
        "author": "Автор", "title": "Книга", "year": 2000,
        "genre": "жанр", "is_read": True, "rating": 4,
    }


def test_book_string_contains_basic_fields():
    assert "Автор - Книга (2000), жанр: жанр" in str(Book("Автор", "Книга", 2000, "жанр"))


def test_book_string_for_read_book_with_rating():
    assert "прочитана, оценка 5" in str(Book("А", "Б", 2000, "Г", True, 5))


def test_book_string_for_read_book_without_rating():
    assert "[прочитана]" in str(Book("А", "Б", 2000, "Г", True, 0))


def test_book_string_for_unread_book():
    assert "[не прочитана]" in str(Book("А", "Б", 2000, "Г"))


def test_add_book_appends_and_returns_book():
    items = []
    result = add_book(items, "Автор", "Название", 2020, "фантастика")
    assert len(items) == 1
    assert items[0] is result
    assert result.title == "Название"


def test_book_exists_is_case_insensitive(books):
    assert book_exists(books, "лев толстой", "ВОЙНА И МИР") is True


def test_book_exists_returns_false_for_missing_book(books):
    assert book_exists(books, "Неизвестный", "Книга") is False


def test_find_by_author_uses_partial_case_insensitive_match(books):
    assert [b.title for b in find_by_author(books, "ТОЛСТ")] == ["Война и мир"]


def test_find_by_author_returns_empty_for_no_match(books):
    assert find_by_author(books, "нет такого") == []


def test_find_by_title_uses_partial_match(books):
    assert [b.title for b in find_by_title(books, "преступление")] == ["Преступление и наказание"]


def test_find_by_genre(books):
    assert len(find_by_genre(books, "РОМАН")) == 2


def test_find_by_years_includes_both_boundaries(books):
    assert [b.year for b in find_by_years(books, 1866, 1869)] == [1869, 1866]


def test_find_by_years_empty_collection():
    assert find_by_years([], 1, 2025) == []


def test_delete_book_removes_one_based_position(books):
    removed = delete_book(books, 2)
    assert removed.title == "Преступление и наказание"
    assert len(books) == 2


@pytest.mark.parametrize("number", [0, -1, 4, 100])
def test_delete_book_invalid_number_returns_none_without_change(books, number):
    original = books.copy()
    assert delete_book(books, number) is None
    assert books == original


def test_mark_as_read_sets_status_and_rating(books):
    result = mark_as_read(books, 2, 3)
    assert result is books[1]
    assert result.is_read is True
    assert result.rating == 3


@pytest.mark.parametrize("number", [0, 4, -2])
def test_mark_as_read_invalid_number_returns_none(books, number):
    assert mark_as_read(books, number, 5) is None


def test_sort_books_by_author_does_not_mutate_original(books):
    original = books.copy()
    result = sort_books(books, "author")
    assert [b.author for b in result] == sorted(b.author for b in books)
    assert books == original


def test_sort_books_by_year_descending(books):
    assert [b.year for b in sort_books(books, "year", reverse=True)] == [1943, 1869, 1866]


def test_sort_books_by_rating(books):
    assert [b.rating for b in sort_books(books, "rating")] == [0, 4, 5]


def test_get_genres_returns_unique_set(books):
    assert get_genres(books) == {"роман", "сказка"}


def test_count_by_author(books):
    assert count_by_author(books)["Лев Толстой"] == 1


def test_count_by_genre(books):
    assert count_by_genre(books)["роман"] == 2


def test_average_rating_ignores_unread_books(books):
    assert average_rating(books) == 4.5


def test_average_rating_returns_none_without_rated_read_books():
    assert average_rating([Book("А", "Б", 2000, "Г")]) is None


def test_build_report_for_empty_library():
    assert build_report([]) == ["Всего книг: 0"]


def test_build_report_contains_statistics(books):
    report = build_report(books)
    assert "Всего книг: 3" in report
    assert "Прочитано: 2 из 3 (67%)" in report
    assert "Средняя оценка: 4.5" in report
    assert "Самая старая книга: Преступление и наказание (1866)" in report
    assert "Самая новая книга: Маленький принц (1943)" in report
