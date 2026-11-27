# -*- coding: utf-8 -*-
import sqlite3
import random
from .exceptions import DatabaseError, FactNotFoundError


class FactDatabase:
    def __init__(self, db_name="facts.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS facts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT,
                        text TEXT
                    )
                ''')
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        action TEXT
                    )
                ''')
                # Добавляем базовые факты, если таблица пуста
                cursor.execute("SELECT COUNT(*) FROM facts")
                if cursor.fetchone()[0] == 0:
                    initial_facts = [
                        ("Наука", "Вода закипает при 100 градусах Цельсия на уровне моря."),
                        ("История", "Первая компьютерная программа была написана Адой Лавлейс в 1843 году."),
                        ("Космос", "На Венере день длится дольше, чем год."),
                        ("Животные", "У осьминогов три сердца."),
                        ("Технологии", "Первый жесткий диск весил более тонны.")
                    ]
                    cursor.executemany("INSERT INTO facts (category, text) VALUES (?, ?)", initial_facts)
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Ошибка инициализации БД: {e}")

    def get_random_fact(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT category, text FROM facts ORDER BY RANDOM() LIMIT 1")
                row = cursor.fetchone()
                if not row:
                    raise FactNotFoundError("В базе нет фактов.")
                return {"category": row[0], "text": row[1]}
        except sqlite3.Error as e:
            raise DatabaseError(f"Ошибка при получении факта: {e}")

    def add_fact(self, category: str, text: str):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO facts (category, text) VALUES (?, ?)", (category, text))
                conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Ошибка при добавлении факта: {e}")

    def log_action(self, action: str):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO logs (action) VALUES (?)", (action,))
                conn.commit()
        except sqlite3.Error:
            pass  # Логирование не должно ронять приложение

    def get_stats(self):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                prefix = "Generated fact in "
                cursor.execute(
                    """
                    SELECT SUBSTR(action, ?), COUNT(*)
                    FROM logs
                    WHERE action LIKE ?
                    GROUP BY SUBSTR(action, ?)
                    ORDER BY COUNT(*) DESC
                    """,
                    (len(prefix) + 1, f"{prefix}%", len(prefix) + 1),
                )
                return cursor.fetchall()
        except sqlite3.Error:
            return []
