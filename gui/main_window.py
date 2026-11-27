# -*- coding: utf-8 -*-
import logging
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QLabel, QLineEdit, QComboBox, QMessageBox
)
import pyqtgraph as pg
from core.database import FactDatabase
from core.exceptions import AppError

# Настройка логирования в файл
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s",
)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Генератор фактов (Вариант 11)")
        self.resize(900, 600)

        self.db = FactDatabase()

        self._setup_menu()
        self._setup_ui()
        self.update_chart()

    def _setup_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("Файл")
        exit_action = file_menu.addAction("Выход")
        exit_action.triggered.connect(self.close)

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Левая часть (Управление и таблица)
        left_layout = QVBoxLayout()

        # Кнопка генерации
        self.btn_generate = QPushButton("Сгенерировать случайный факт")
        self.btn_generate.clicked.connect(self.generate_fact)
        left_layout.addWidget(self.btn_generate)

        # Таблица фактов
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Категория", "Факт"])
        self.table.horizontalHeader().setStretchLastSection(True)
        left_layout.addWidget(self.table)

        # Блок добавления нового факта
        left_layout.addWidget(QLabel("Добавить свой факт:"))
        add_layout = QHBoxLayout()
        self.input_category = QComboBox()
        self.input_category.setEditable(True)
        self.input_category.addItems(
            ["Наука", "История", "Космос", "Животные", "Технологии", "Другое"]
        )
        self.input_text = QLineEdit()
        self.input_text.setPlaceholderText("Текст факта...")
        self.btn_add = QPushButton("Добавить")
        self.btn_add.clicked.connect(self.add_custom_fact)

        add_layout.addWidget(self.input_category)
        add_layout.addWidget(self.input_text)
        add_layout.addWidget(self.btn_add)
        left_layout.addLayout(add_layout)

        # Правая часть (График)
        right_layout = QVBoxLayout()
        right_layout.addWidget(QLabel("График активности (вызовы по категориям):"))
        self.graph_widget = pg.PlotWidget()
        self.graph_widget.setBackground("w")
        self.graph_widget.setLabel("left", "Количество вызовов")
        self.graph_widget.setLabel("bottom", "Категория")
        right_layout.addWidget(self.graph_widget)

        main_layout.addLayout(left_layout, stretch=2)
        main_layout.addLayout(right_layout, stretch=1)

    def generate_fact(self):
        try:
            fact = self.db.get_random_fact()
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(fact["category"]))
            self.table.setItem(row, 1, QTableWidgetItem(fact["text"]))

            # Логируем
            self.db.log_action(f"Generated fact in {fact['category']}")
            logging.info(f"Сгенерирован факт: {fact['text']}")

            self.update_chart()
        except AppError as e:
            QMessageBox.critical(self, "Ошибка", str(e))
            logging.error(f"Ошибка генерации: {e}")

    def add_custom_fact(self):
        category = self.input_category.currentText().strip()
        text = self.input_text.text().strip()

        if not category or not text:
            QMessageBox.warning(self, "Внимание", "Заполните категорию и текст факта!")
            return

        try:
            self.db.add_fact(category, text)
            self.input_text.clear()
            QMessageBox.information(self, "Успех", "Факт успешно добавлен!")
            logging.info(f"Добавлен факт: {text}")
        except AppError as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def update_chart(self):
        self.graph_widget.clear()
        stats = self.db.get_stats()
        if not stats:
            return

        categories = [row[0] for row in stats]
        counts = [row[1] for row in stats]
        positions = list(range(len(categories)))

        bar_item = pg.BarGraphItem(
            x=positions,
            height=counts,
            width=0.6,
            brush="b",
        )
        self.graph_widget.addItem(bar_item)

        axis = self.graph_widget.getAxis("bottom")
        axis.setTicks([list(zip(positions, categories))])