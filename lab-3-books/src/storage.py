# Чтение и запись файлов: данные (books.json) и отчёт (report.txt)
import json
import os
import shutil
from datetime import datetime

from library import Book

# Пути считаем от места, где лежит этот скрипт
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
DATA_FILE = os.path.join(DATA_DIR, "books.json")
BROKEN_FILE = os.path.join(DATA_DIR, "books_broken.json")
REPORT_FILE = os.path.join(DATA_DIR, "report.txt")


def check_record(item):
    # Проверяем одну запись из файла. Если всё хорошо - возвращаем Book, иначе None
    if not isinstance(item, dict):
        return None

    author = item.get("author")
    title = item.get("title")
    genre = item.get("genre")
    year = item.get("year")
    is_read = item.get("is_read")
    rating = item.get("rating")

    if not (isinstance(author, str) and isinstance(title, str) and isinstance(genre, str)):
        return None
    if author.strip() == "" or title.strip() == "":
        return None
    if type(year) is not int or year < 1:
        return None
    if type(is_read) is not bool:
        return None
    if type(rating) is not int or rating < 0 or rating > 5:
        return None

    if genre.strip() == "":
        genre = "не указан"
    return Book(author.strip(), title.strip(), year, genre.strip(), is_read, rating)


def load_books():
    # Читаем книги из файла. Если файла нет - возвращаем пустой список
    books = []

    if not os.path.exists(DATA_FILE):
        print("Файл с данными не найден, начинаем с пустой библиотеки.")
        return books

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        # Файл испорчен. Делаем копию, чтобы случайно не затереть его при сохранении
        print("Файл с данными повреждён, начинаем с пустой библиотеки.")
        try:
            shutil.copy(DATA_FILE, BROKEN_FILE)
            print("Копия сохранена в файл books_broken.json")
        except OSError:
            pass
        return books
    except (OSError, UnicodeDecodeError):
        print("Не удалось прочитать файл с данными.")
        return books

    if not isinstance(data, list):
        print("Файл с данными имеет неверный формат, начинаем с пустой библиотеки.")
        return books

    for number, item in enumerate(data, start=1):
        book = check_record(item)
        if book is None:
            print("Запись", number, "в файле повреждена, пропускаем её.")
        else:
            books.append(book)

    return books


def save_books(books):
    # Записываем все книги в файл. Возвращает True, если всё получилось
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        data = [book.to_dict() for book in books]
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        return True
    except OSError:
        print("Ошибка: не удалось сохранить данные в файл.")
        return False


def save_report(lines):
    # Записываем отчёт в текстовый файл
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(REPORT_FILE, "w", encoding="utf-8") as file:
            file.write("Отчёт от " + datetime.now().strftime("%d.%m.%Y") + "\n")
            for line in lines:
                file.write(line + "\n")
        return True
    except OSError:
        print("Ошибка: не удалось записать отчёт в файл.")
        return False
