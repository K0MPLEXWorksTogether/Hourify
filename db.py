import sqlite3
from models import Task
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "hourify.db")

class TaskRepository:
    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self._initialize_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_name)

    def _initialize_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    hours_required REAL NOT NULL,
                    hours_logged REAL DEFAULT 0.0
                )
            ''')
            conn.commit()

    def create(self, task: Task):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO tasks (name, hours_required, hours_logged) VALUES (?, ?, ?)',
                (task.name, task.hours_required, task.hours_logged)
            )
            conn.commit()

    def update(self, name: str, new_name=None, new_hours_required=None):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if new_name:
                cursor.execute('UPDATE tasks SET name = ? WHERE name = ?', (new_name, name))
                name = new_name
            if new_hours_required is not None:
                cursor.execute('UPDATE tasks SET hours_required = ? WHERE name = ?', (new_hours_required, name))
            conn.commit()

    def delete(self, name: str):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM tasks WHERE name = ?', (name,))
            conn.commit()

    def get(self, name: str) -> Task | None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT name, hours_required, hours_logged FROM tasks WHERE name = ?', (name,))
            row = cursor.fetchone()
            return Task(*row) if row else None

    def list_all(self) -> list[Task]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT name, hours_required, hours_logged FROM tasks')
            rows = cursor.fetchall()
            return [Task(*row) for row in rows]

    def log_hours(self, name: str, hours: float):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE tasks
                SET hours_logged = hours_logged + ?
                WHERE name = ?
            ''', (hours, name))
            conn.commit()
