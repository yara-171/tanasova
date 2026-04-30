import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# Имя файла для хранения данных
DATA_FILE = "books.json"


class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker - Трекер прочитанных книг")
        self.root.geometry("850x600")
        self.root.resizable(True, True)

        # Список книг
        self.books = []
        
        # Жанры для выпадающего списка (определяем ДО создания интерфейса)
        self.genres_list = ["Художественная литература", "Детектив", "Фантастика",
                           "Научная литература", "Биография", "Поэзия", "Другое"]
        
        self.load_data()

        # Создание интерфейса
        self.create_input_frame()
        self.create_filter_frame()
        self.create_tree_view()
        self.create_button_frame()

        # Обновление таблицы
        self.refresh_treeview()

    def create_input_frame(self):
        """Форма для добавления книги"""
        input_frame = tk.LabelFrame(self.root, text="Добавить новую книгу", padx=10, pady=10, font=("Arial", 10, "bold"))
        input_frame.pack(pady=10, padx=10, fill=tk.X)

        # Название книги
        tk.Label(input_frame, text="Название книги:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.title_entry = tk.Entry(input_frame, width=30, font=("Arial", 10))
        self.title_entry.grid(row=0, column=1, pady=5, padx=5)

        # Автор
        tk.Label(input_frame, text="Автор:", font=("Arial", 10)).grid(row=0, column=2, sticky=tk.W, pady=5, padx=(10, 0))
        self.author_entry = tk.Entry(input_frame, width=25, font=("Arial", 10))
        self.author_entry.grid(row=0, column=3, pady=5, padx=5)

        # Жанр
        tk.Label(input_frame, text="Жанр:", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.genre_var = tk.StringVar()
        self.genre_combo = ttk.Combobox(input_frame, textvariable=self.genre_var, width=27, font=("Arial", 10))
        self.genre_combo['values'] = self.genres_list
        self.genre_combo.grid(row=1, column=1, pady=5, padx=5)

        # Количество страниц
        tk.Label(input_frame, text="Количество страниц:", font=("Arial", 10)).grid(row=1, column=2, sticky=tk.W, pady=5, padx=(10, 0))
        self.pages_entry = tk.Entry(input_frame, width=25, font=("Arial", 10))
        self.pages_entry.grid(row=1, column=3, pady=5, padx=5)

        # Кнопка добавления
        add_btn = tk.Button(input_frame, text="📚 Добавить книгу", command=self.add_book, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        add_btn.grid(row=2, column=0, columnspan=4, pady=10)

    def create_filter_frame(self):
        """Панель фильтрации"""
        filter_frame = tk.LabelFrame(self.root, text="Фильтрация книг", padx=10, pady=10, font=("Arial", 10, "bold"))
        filter_frame.pack(pady=5, padx=10, fill=tk.X)

        # Фильтр по жанру
        tk.Label(filter_frame, text="Фильтр по жанру:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.genre_filter_var = tk.StringVar(value="Все")
        self.genre_filter_combo = ttk.Combobox(filter_frame, textvariable=self.genre_filter_var, width=27, font=("Arial", 10))
        self.genre_filter_combo['values'] = ["Все"] + self.genres_list
        self.genre_filter_combo.grid(row=0, column=1, pady=5, padx=5)

        # Фильтр по количеству страниц
        tk.Label(filter_frame, text="Количество страниц:", font=("Arial", 10)).grid(row=0, column=2, sticky=tk.W, pady=5, padx=(10, 0))
        self.pages_filter_var = tk.StringVar(value="Все")
        self.pages_filter_combo = ttk.Combobox(filter_frame, textvariable=self.pages_filter_var, width=20, font=("Arial", 10))
        self.pages_filter_combo['values'] = ["Все", "> 200", "> 300", "> 400", "≤ 200"]
        self.pages_filter_combo.grid(row=0, column=3, pady=5, padx=5)

        # Кнопка применения фильтра
        filter_btn = tk.Button(filter_frame, text="🔍 Применить фильтр", command=self.refresh_treeview, bg="#2196F3", fg="white", font=("Arial", 10))
        filter_btn.grid(row=0, column=4, pady=5, padx=10)

        # Кнопка сброса фильтра
        reset_btn = tk.Button(filter_frame, text="❌ Сбросить фильтр", command=self.reset_filter, bg="#FF9800", fg="white", font=("Arial", 10))
        reset_btn.grid(row=0, column=5, pady=5, padx=5)

    def create_tree_view(self):
        """Таблица для отображения книг"""
        tree_frame = tk.Frame(self.root)
        tree_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        # Скроллбары
        scroll_y = tk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = tk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)

        # Treeview
        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Название", "Автор", "Жанр", "Страницы"),
                                 show="headings", yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        # Настройка колонок
        self.tree.heading("ID", text="ID")
        self.tree.heading("Название", text="Название книги")
        self.tree.heading("Автор", text="Автор")
        self.tree.heading("Жанр", text="Жанр")
        self.tree.heading("Страницы", text="Страницы")

        self.tree.column("ID", width=50, anchor=tk.CENTER)
        self.tree.column("Название", width=250)
        self.tree.column("Автор", width=200)
        self.tree.column("Жанр", width=150)
        self.tree.column("Страницы", width=100, anchor=tk.CENTER)

        # Упаковка
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

    def create_button_frame(self):
        """Кнопки управления"""
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10, padx=10, fill=tk.X)

        delete_btn = tk.Button(btn_frame, text="🗑 Удалить выбранную книгу", command=self.delete_book, bg="#f44336", fg="white", font=("Arial", 10))
        delete_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = tk.Button(btn_frame, text="🧹 Очистить все данные", command=self.clear_all_books, bg="#9E9E9E", fg="white", font=("Arial", 10))
        clear_btn.pack(side=tk.LEFT, padx=5)

        # Информационная метка
        self.info_label = tk.Label(self.root, text="", fg="green", font=("Arial", 9))
        self.info_label.pack(pady=5)

    def add_book(self):
        """Добавление новой книги"""
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_var.get().strip()
        pages = self.pages_entry.get().strip()

        # Проверка валидности
        if not title:
            messagebox.showwarning("Ошибка", "Название книги не может быть пустым!")
            return
        if not author:
            messagebox.showwarning("Ошибка", "Автор не может быть пустым!")
            return
        if not genre:
            messagebox.showwarning("Ошибка", "Выберите или введите жанр!")
            return
        if not pages:
            messagebox.showwarning("Ошибка", "Введите количество страниц!")
            return

        try:
            pages_num = int(pages)
            if pages_num <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка", "Количество страниц должно быть положительным числом!")
            return

        # Создание ID
        book_id = max([b["id"] for b in self.books], default=0) + 1

        # Добавление книги
        new_book = {
            "id": book_id,
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages_num
        }
        self.books.append(new_book)

        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.genre_var.set("")
        self.pages_entry.delete(0, tk.END)

        self.save_data()
        self.refresh_treeview()
        self.show_message(f"Книга '{title}' добавлена!", "green")

    def delete_book(self):
        """Удаление выбранной книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите книгу для удаления!")
            return

        # Получение ID книги
        item = self.tree.item(selected[0])
        book_id = item['values'][0]

        # Удаление
        book_title = next((b["title"] for b in self.books if b["id"] == book_id), "")
        self.books = [b for b in self.books if b["id"] != book_id]

        self.save_data()
        self.refresh_treeview()
        self.show_message(f"Книга '{book_title}' удалена!", "red")

    def clear_all_books(self):
        """Очистка всех данных"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить ВСЕ книги?"):
            self.books = []
            self.save_data()
            self.refresh_treeview()
            self.show_message("Все книги удалены!", "red")

    def refresh_treeview(self):
        """Обновление таблицы с учетом фильтров"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Получение фильтров
        genre_filter = self.genre_filter_var.get()
        pages_filter = self.pages_filter_var.get()

        # Фильтрация книг
        filtered_books = self.books.copy()

        # Фильтр по жанру
        if genre_filter != "Все":
            filtered_books = [b for b in filtered_books if b["genre"] == genre_filter]

        # Фильтр по страницам
        if pages_filter == "> 200":
            filtered_books = [b for b in filtered_books if b["pages"] > 200]
        elif pages_filter == "> 300":
            filtered_books = [b for b in filtered_books if b["pages"] > 300]
        elif pages_filter == "> 400":
            filtered_books = [b for b in filtered_books if b["pages"] > 400]
        elif pages_filter == "≤ 200":
            filtered_books = [b for b in filtered_books if b["pages"] <= 200]

        # Отображение книг
        for book in filtered_books:
            self.tree.insert("", tk.END, values=(
                book["id"],
                book["title"],
                book["author"],
                book["genre"],
                book["pages"]
            ))

        # Обновление информации о количестве
        self.info_label.config(text=f"Показано книг: {len(filtered_books)} из {len(self.books)}", fg="blue")

    def reset_filter(self):
        """Сброс фильтров"""
        self.genre_filter_var.set("Все")
        self.pages_filter_var.set("Все")
        self.refresh_treeview()
        self.show_message("Фильтры сброшены!", "orange")

    def show_message(self, message, color):
        """Показать временное сообщение"""
        self.info_label.config(text=message, fg=color)
        self.root.after(2000, lambda: self.info_label.config(text=f"Показано книг: {len(self.books)} из {len(self.books)}", fg="blue"))

    def save_data(self):
        """Сохранение данных в JSON"""
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.books, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные:\n{e}")

    def load_data(self):
        """Загрузка данных из JSON"""
        if not os.path.exists(DATA_FILE):
            self.books = []
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.books = json.load(f)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные:\n{e}")
            self.books = []


if __name__ == "__main__":
    root = tk.Tk()
    app = BookTracker(root)
    root.mainloop()