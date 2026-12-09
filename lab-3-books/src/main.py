# Лабораторная работа №3. Библиотека книг
import menu
import storage


def main():
    books = storage.load_books()
    print("Загружено книг:", len(books))

    try:
        while True:
            menu.show_menu()
            choice = input("Выберите пункт: ").strip()

            if choice == "1":
                menu.show_action(books)
            elif choice == "2":
                menu.add_action(books)
            elif choice == "3":
                menu.search_action(books)
            elif choice == "4":
                menu.read_action(books)
            elif choice == "5":
                menu.delete_action(books)
            elif choice == "6":
                menu.stats_action(books)
            elif choice == "7":
                menu.report_action(books)
            elif choice == "0":
                break
            else:
                print("Такого пункта нет, выберите из списка.")
    except (KeyboardInterrupt, EOFError):
        print()  # если нажали Ctrl+C, выходим спокойно

    storage.save_books(books)
    print("Данные сохранены. До свидания!")


if __name__ == "__main__":
    main()
