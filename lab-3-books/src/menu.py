# Меню и действия пользователя (ввод и вывод)
from datetime import datetime

import library
import storage


def show_menu():
    print()
    print("=== Библиотека книг ===")
    print("1. Показать все книги")
    print("2. Добавить книгу")
    print("3. Поиск")
    print("4. Отметить книгу прочитанной")
    print("5. Удалить книгу")
    print("6. Статистика")
    print("7. Сохранить отчёт в файл")
    print("0. Выход")


# ---------- ввод данных с проверкой ----------

def ask_text(question):
    # Спрашиваем строку, пока не введут что-то непустое
    while True:
        text = input(question).strip()
        if text != "":
            return text
        print("Строка не должна быть пустой, попробуйте ещё раз.")


def ask_number(question):
    # Спрашиваем целое число
    while True:
        text = input(question).strip()
        if text.isdigit():
            return int(text)
        print("Нужно ввести целое число, попробуйте ещё раз.")


def ask_year(question):
    # Год должен быть от 1 до текущего
    current_year = datetime.now().year
    while True:
        year = ask_number(question)
        if 1 <= year <= current_year:
            return year
        print("Год должен быть от 1 до", current_year)


def ask_rating(question):
    # Оценка от 1 до 5
    while True:
        rating = ask_number(question)
        if 1 <= rating <= 5:
            return rating
        print("Оценка должна быть от 1 до 5.")


def ask_years(question):
    # Можно ввести один год (1869) или диапазон (1860-1870)
    while True:
        text = input(question).strip()
        parts = text.split("-")

        if len(parts) == 1 and parts[0].isdigit():
            return int(parts[0]), int(parts[0])

        if len(parts) == 2 and parts[0].strip().isdigit() and parts[1].strip().isdigit():
            start = int(parts[0])
            end = int(parts[1])
            if start <= end:
                return start, end
            print("Начало диапазона больше конца, попробуйте ещё раз.")
        else:
            print("Введите год (например 1869) или диапазон (например 1860-1870).")


# ---------- вывод ----------

def print_books(books):
    # Выводим книги с номерами
    if len(books) == 0:
        print("Книг нет.")
        return
    for number, book in enumerate(books, start=1):
        print(f"{number}. {book}")


# ---------- действия из меню ----------

def show_action(books):
    print("Сортировать по:")
    print("1. порядку добавления")
    print("2. автору")
    print("3. названию")
    print("4. году (сначала старые)")
    print("5. оценке (сначала высокие)")
    choice = input("Выберите вариант: ").strip()

    if choice == "1":
        print_books(books)
    elif choice == "2":
        print_books(library.sort_books(books, "author"))
    elif choice == "3":
        print_books(library.sort_books(books, "title"))
    elif choice == "4":
        print_books(library.sort_books(books, "year"))
    elif choice == "5":
        print_books(library.sort_books(books, "rating", reverse=True))
    else:
        print("Такого варианта нет.")


def add_action(books):
    author = ask_text("Автор: ")
    title = ask_text("Название: ")

    if library.book_exists(books, author, title):
        print("Такая книга уже есть в библиотеке.")
        return

    year = ask_year("Год издания: ")

    genres = library.get_genres(books)
    if len(genres) > 0:
        print("Уже есть жанры:", ", ".join(sorted(genres)))
    genre = ask_text("Жанр: ").lower()

    library.add_book(books, author, title, year, genre)
    storage.save_books(books)
    print("Книга добавлена.")


def search_action(books):
    print("Искать по:")
    print("1. автору")
    print("2. названию")
    print("3. жанру")
    print("4. году или диапазону лет")
    choice = input("Выберите вариант: ").strip()

    if choice == "1":
        found = library.find_by_author(books, ask_text("Автор (или часть имени): "))
    elif choice == "2":
        found = library.find_by_title(books, ask_text("Название (или часть): "))
    elif choice == "3":
        found = library.find_by_genre(books, ask_text("Жанр: "))
    elif choice == "4":
        start, end = ask_years("Год или диапазон: ")
        found = library.find_by_years(books, start, end)
    else:
        print("Такого варианта нет.")
        return

    print("Найдено книг:", len(found))
    print_books(found)


def read_action(books):
    if len(books) == 0:
        print("Книг нет.")
        return
    print_books(books)
    number = ask_number("Номер прочитанной книги: ")
    if number < 1 or number > len(books):
        print("Книги с таким номером нет.")
        return
    rating = ask_rating("Ваша оценка (1-5): ")
    book = library.mark_as_read(books, number, rating)
    storage.save_books(books)
    print("Отмечено как прочитанная:", book.title)


def delete_action(books):
    if len(books) == 0:
        print("Книг нет, удалять нечего.")
        return
    print_books(books)
    number = ask_number("Номер книги для удаления: ")
    removed = library.delete_book(books, number)
    if removed is None:
        print("Книги с таким номером нет.")
    else:
        storage.save_books(books)
        print("Удалена книга:", removed.title)


def stats_action(books):
    for line in library.build_report(books):
        print(line)


def report_action(books):
    if storage.save_report(library.build_report(books)):
        print("Отчёт сохранён в файл data/report.txt")
