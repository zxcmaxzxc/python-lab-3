# -*- coding: utf-8 -*-
import pytest
import os
import sqlite3
from core.database import FactDatabase
from core.exceptions import DatabaseError, FactNotFoundError

@pytest.fixture
def test_db(tmp_path):
    db_path = tmp_path / "test_facts.db"
    return FactDatabase(str(db_path))

def test_init_db_creates_tables(test_db):
    with sqlite3.connect(test_db.db_name) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        assert "facts" in tables
        assert "logs" in tables

def test_get_random_fact(test_db):
    fact = test_db.get_random_fact()
    assert "category" in fact
    assert "text" in fact
    assert isinstance(fact["text"], str)

def test_add_fact(test_db):
    test_db.add_fact("Тест", "Это тестовый факт.")
    with sqlite3.connect(test_db.db_name) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT text FROM facts WHERE category='Тест'")
        row = cursor.fetchone()
        assert row[0] == "Это тестовый факт."
