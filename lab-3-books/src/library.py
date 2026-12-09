# Здесь класс Book и все операции со списком книг


class Book:
    # Одна книга в библиотеке
    def __init__(self, author, title, year, genre, is_read=False, rating=0):
        self.author = author
        self.title = title
        self.year = year
        self.genre = genre
        self.is_read = is_read  # прочитана или нет
        self.rating = rating    # оценка от 1 до 5 (0 - ещё не оценена)

    def to_dict(self):
        # Превращаем книгу в словарь, чтобы записать в json
        return {
            "author": self.author,
            "title": self.title,
            "year": self.year,
            "genre": self.genre,
            "is_read": self.is_read,
            "rating": self.rating,
        }

    def __str__(self):
        # Так книга будет выводиться на экран
        text = f"{self.author} - {self.title} ({self.year}), жанр: {self.genre}"
        if self.is_read and self.rating > 0:
            text += f" [прочитана, оценка {self.rating}]"
        elif self.is_read:
            text += " [прочитана]"
        else:
            text += " [не прочитана]"
        return text


# Поля, по которым можно сортировать
SORT_KEYS = {
    "author": lambda book: book.author.lower(),
    "title": lambda book: book.title.lower(),
    "year": lambda book: book.year,
    "rating": lambda book: book.rating,
}


def add_book(books, author, title, year, genre):
    # Добавляем новую книгу в список
    book = Book(author, title, year, genre)
    books.append(book)
    return book


def book_exists(books, author, title):
    # Проверяем, нет ли уже такой книги
    for book in books:
        if book.author.lower() == author.lower() and book.title.lower() == title.lower():
            return True
    return False


def find_by_author(books, text):
    text = text.lower()
    return [book for book in books if text in book.author.lower()]


def find_by_title(books, text):
    text = text.lower()
    return [book for book in books if text in book.title.lower()]


def find_by_genre(books, text):
    text = text.lower()
    return [book for book in books if text in book.genre.lower()]


def find_by_years(books, start, end):
    # Книги, изданные с года start по год end (включительно)
    return [book for book in books if start <= book.year <= end]


def delete_book(books, number):
    # Удаляем книгу по номеру (нумерация с 1), возвращаем удалённую книгу
    if number < 1 or number > len(books):
        return None
    return books.pop(number - 1)


def mark_as_read(books, number, rating):
    # Отмечаем книгу прочитанной и ставим оценку
    if number < 1 or number > len(books):
        return None
    book = books[number - 1]
    book.is_read = True
    book.rating = rating
    return book


def sort_books(books, field, reverse=False):
    # Возвращаем новый отсортированный список, сам список books не меняется
    return sorted(books, key=SORT_KEYS[field], reverse=reverse)


def get_genres(books):
    # Множество (set) всех жанров, которые есть в библиотеке
    return {book.genre for book in books}


def count_by_author(books):
    # Словарь: автор -> сколько у него книг
    counts = {}
    for book in books:
        counts[book.author] = counts.get(book.author, 0) + 1
    return counts


def count_by_genre(books):
    # Словарь: жанр -> сколько книг
    counts = {}
    for book in books:
        counts[book.genre] = counts.get(book.genre, 0) + 1
    return counts


def average_rating(books):
    # Средняя оценка по оценённым книгам (если оценок нет - None)
    ratings = [book.rating for book in books if book.is_read and book.rating > 0]
    if len(ratings) == 0:
        return None
    return sum(ratings) / len(ratings)


def build_report(books):
    # Собираем статистику в список строк (её можно и вывести, и записать в файл)
    lines = [f"Всего книг: {len(books)}"]
    if len(books) == 0:
        return lines

    read_count = len([book for book in books if book.is_read])
    percent = read_count / len(books) * 100
    lines.append(f"Прочитано: {read_count} из {len(books)} ({percent:.0f}%)")

    average = average_rating(books)
    if average is None:
        lines.append("Средняя оценка: оценок пока нет")
    else:
        lines.append(f"Средняя оценка: {average:.1f}")

    oldest = min(books, key=lambda book: book.year)
    newest = max(books, key=lambda book: book.year)
    lines.append(f"Самая старая книга: {oldest.title} ({oldest.year})")
    lines.append(f"Самая новая книга: {newest.title} ({newest.year})")

    lines.append("Книг по авторам:")
    for author, count in sorted(count_by_author(books).items()):
        lines.append(f"  {author}: {count}")

    lines.append("Книг по жанрам:")
    for genre, count in sorted(count_by_genre(books).items()):
        lines.append(f"  {genre}: {count}")

    return lines
