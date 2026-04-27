import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
from datetime import datetime

DEFAULT_QUOTES = [
    {"text": "Я мыслю, следовательно, существую.", "author": "Декарт", "topic": "Философия"},
    {"text": "Знание - сила.", "author": "Бэкон", "topic": "Мудрость"},
    {"text": "Всё гениальное просто.", "author": "Чехов", "topic": "Жизнь"},
    {"text": "Дорогу осилит идущий.", "author": "Сенека", "topic": "Мотивация"},
    {"text": "Человек - это звучит гордо.", "author": "Горький", "topic": "Человек"},
]


class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор цитат")
        self.root.geometry("650x550")

        self.quotes = DEFAULT_QUOTES.copy()
        self.history = []
        self.history_file = "quote_history.json"

        self.load_history()
        self.create_widgets()
        self.update_history_list()

    def create_widgets(self):
        main = ttk.Frame(self.root, padding="10")
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Текущая цитата:", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        self.quote_text = tk.Text(main, height=4, wrap=tk.WORD, font=("Arial", 11))
        self.quote_text.pack(fill=tk.X, pady=5)
        self.quote_text.config(state=tk.DISABLED)

        btn_frame = ttk.Frame(main)
        btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(btn_frame, text="Сгенерировать", command=self.generate_quote).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Сохранить", command=self.save_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Загрузить", command=self.load_history).pack(side=tk.LEFT, padx=5)

        add_frame = ttk.LabelFrame(main, text="Добавить цитату", padding="5")
        add_frame.pack(fill=tk.X, pady=10)

        ttk.Label(add_frame, text="Текст:").grid(row=0, column=0, sticky=tk.W)
        self.new_quote = tk.Text(add_frame, height=2, width=55, wrap=tk.WORD)
        self.new_quote.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(add_frame, text="Автор:").grid(row=1, column=0, sticky=tk.W)
        self.new_author = ttk.Entry(add_frame, width=45)
        self.new_author.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(add_frame, text="Тема:").grid(row=2, column=0, sticky=tk.W)
        self.new_topic = ttk.Entry(add_frame, width=45)
        self.new_topic.grid(row=2, column=1, padx=5, pady=2)

        ttk.Button(add_frame, text="Добавить", command=self.add_quote).grid(row=3, column=1, sticky=tk.W, pady=5)

        filter_frame = ttk.LabelFrame(main, text="Фильтр", padding="5")
        filter_frame.pack(fill=tk.X, pady=10)

        ttk.Label(filter_frame, text="Автор:").grid(row=0, column=0, sticky=tk.W)
        self.filter_author = ttk.Entry(filter_frame, width=30)
        self.filter_author.grid(row=0, column=1, padx=5)
        self.filter_author.bind("<KeyRelease>", lambda e: self.update_history_list())

        ttk.Label(filter_frame, text="Тема:").grid(row=1, column=0, sticky=tk.W)
        self.filter_topic = ttk.Entry(filter_frame, width=30)
        self.filter_topic.grid(row=1, column=1, padx=5)
        self.filter_topic.bind("<KeyRelease>", lambda e: self.update_history_list())

        ttk.Button(filter_frame, text="Сброс", command=self.clear_filters).grid(row=2, column=1, sticky=tk.W, pady=5)

        ttk.Label(main, text="История:", font=("Arial", 10, "bold")).pack(anchor=tk.W)

        list_frame = ttk.Frame(main)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        scroll = ttk.Scrollbar(list_frame)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.history_list = tk.Listbox(list_frame, yscrollcommand=scroll.set, height=10)
        self.history_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.config(command=self.history_list.yview)
        self.history_list.bind("<Double-Button-1>", self.show_selected_quote)

    def generate_quote(self):
        if not self.quotes:
            messagebox.showwarning("Нет цитат", "Добавьте цитату")
            return

        quote = random.choice(self.quotes)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.history.append({
            "quote": quote.copy(),
            "timestamp": timestamp
        })

        self.display_quote(quote)
        self.update_history_list()
        self.save_history()

    def display_quote(self, quote):
        self.quote_text.config(state=tk.NORMAL)
        self.quote_text.delete(1.0, tk.END)
        text = '"' + quote["text"] + '"\n\n— ' + quote["author"] + "  |  Тема: " + quote["topic"]
        self.quote_text.insert(1.0, text)
        self.quote_text.config(state=tk.DISABLED)

    def add_quote(self):
        text = self.new_quote.get(1.0, tk.END).strip()
        author = self.new_author.get().strip()
        topic = self.new_topic.get().strip()

        if not text:
            messagebox.showerror("Ошибка", "Текст не может быть пустым")
            return
        if not author:
            messagebox.showerror("Ошибка", "Автор не может быть пустым")
            return
        if not topic:
            messagebox.showerror("Ошибка", "Тема не может быть пустой")
            return

        self.quotes.append({"text": text, "author": author, "topic": topic})

        self.new_quote.delete(1.0, tk.END)
        self.new_author.delete(0, tk.END)
        self.new_topic.delete(0, tk.END)

        messagebox.showinfo("Успех", "Цитата добавлена")

    def update_history_list(self):
        self.history_list.delete(0, tk.END)

        author_filter = self.filter_author.get().strip().lower()
        topic_filter = self.filter_topic.get().strip().lower()

        history_copy = self.history.copy()
        history_copy.reverse()

        for entry in history_copy:
            quote = entry["quote"]
            timestamp = entry["timestamp"]

            if author_filter and author_filter not in quote["author"].lower():
                continue
            if topic_filter and topic_filter not in quote["topic"].lower():
                continue

            display = "[" + timestamp + "] \"" + quote["text"][:40] + "...\" — " + quote["author"]
            self.history_list.insert(tk.END, display)

    def clear_filters(self):
        self.filter_author.delete(0, tk.END)
        self.filter_topic.delete(0, tk.END)
        self.update_history_list()

    def show_selected_quote(self, event):
        selection = self.history_list.curselection()
        if not selection:
            return

        index = len(self.history) - 1 - selection[0]
        if 0 <= index < len(self.history):
            quote = self.history[index]["quote"]
            self.display_quote(quote)

            msg = '"' + quote["text"] + '"\n\nАвтор: ' + quote["author"] + "\nТема: " + quote["topic"]
            messagebox.showinfo("Цитата", msg)

    def save_history(self):
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2)
        except:
            messagebox.showerror("Ошибка", "Не удалось сохранить")

    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    self.history = json.load(f)
                self.update_history_list()
                if self.history:
                    self.display_quote(self.history[-1]["quote"])
            except:
                messagebox.showerror("Ошибка", "Не удалось загрузить")
        else:
            self.history = []


if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()