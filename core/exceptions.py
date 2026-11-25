# -*- coding: utf-8 -*-

class AppError(Exception):
    """Базовое исключение приложения."""
    pass

class FactNotFoundError(AppError):
    """Факт не найден в базе данных."""
    pass

class DatabaseError(AppError):
    """Ошибка при работе с базой данных."""
    pass
