import os
import sqlite3
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager
from config import config

DB_PATH = Path(__file__).parent / 'database.db'


def get_db_connection():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db_connection():
    """Context manager for database connections."""
    conn = get_db_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Initialize database tables."""
    with db_connection() as conn:
        cursor = conn.cursor()
        # Drop existing tables to ensure clean schema (dev only)
        cursor.execute('DROP TABLE IF EXISTS location_pings')
        cursor.execute('DROP TABLE IF EXISTS users')

        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                whatsapp TEXT NOT NULL,
                hide_number BOOLEAN NOT NULL DEFAULT 0,
                enable_location BOOLEAN NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                is_completed BOOLEAN NOT NULL DEFAULT 0
            )
        ''')
        cursor.execute('''
            CREATE TABLE location_pings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                finder_phone TEXT,
                finder_message TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        cursor.execute('CREATE INDEX idx_users_user_id ON users(user_id)')
        cursor.execute('CREATE INDEX idx_location_pings_user_id ON location_pings(user_id)')
        cursor.execute('CREATE INDEX idx_users_is_completed ON users(is_completed)')
        conn.commit()


class User:
    """User model with database operations."""

    def __init__(self, id=None, user_id=None, name=None, phone=None, whatsapp=None,
                 hide_number=False, enable_location=False, created_at=None, is_completed=False):
        self.id = id
        self.user_id = user_id
        self.name = name
        self.phone = phone
        self.whatsapp = whatsapp
        self.hide_number = bool(hide_number)
        self.enable_location = bool(enable_location)
        self.created_at = created_at
        self.is_completed = bool(is_completed)

    @classmethod
    def from_row(cls, row):
        """Create User from sqlite3 Row."""
        if row is None:
            return None
        return cls(
            id=row['id'],
            user_id=row['user_id'],
            name=row['name'],
            phone=row['phone'],
            whatsapp=row['whatsapp'],
            hide_number=row['hide_number'],
            enable_location=row['enable_location'],
            created_at=row['created_at'],
            is_completed=row['is_completed']
        )

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'phone': self.phone,
            'whatsapp': self.whatsapp,
            'hide_number': self.hide_number,
            'enable_location': self.enable_location,
            'created_at': self.created_at,
            'is_completed': self.is_completed
        }

    @staticmethod
    def get_by_user_id(user_id):
        with db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            return User.from_row(row)

    @staticmethod
    def get_by_id(db_id):
        with db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users WHERE id = ?', (db_id,))
            row = cursor.fetchone()
            return User.from_row(row)

    @staticmethod
    def get_all():
        with db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM users ORDER BY is_completed ASC, id DESC')
            rows = cursor.fetchall()
            return [User.from_row(row) for row in rows]

    @staticmethod
    def create(user_id, name, phone, whatsapp, hide_number, enable_location):
        created_at = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        with db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (user_id, name, phone, whatsapp, hide_number, enable_location, created_at, is_completed)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0)
            ''', (user_id, name, phone, whatsapp, hide_number, enable_location, created_at))
            # Get the inserted row directly
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            return User.from_row(row)

    def toggle_complete(self):
        new_status = 0 if self.is_completed else 1
        with db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE users SET is_completed = ? WHERE id = ?', (new_status, self.id))
        self.is_completed = bool(new_status)
        return self

    def delete(self):
        with db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM location_pings WHERE user_id = ?', (self.user_id,))
            cursor.execute('DELETE FROM users WHERE id = ?', (self.id,))
        return True


class LocationPing:
    """Location ping model."""

    def __init__(self, id=None, user_id=None, latitude=None, longitude=None,
                 finder_phone=None, finder_message=None, created_at=None):
        self.id = id
        self.user_id = user_id
        self.latitude = latitude
        self.longitude = longitude
        self.finder_phone = finder_phone
        self.finder_message = finder_message
        self.created_at = created_at

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            user_id=row['user_id'],
            latitude=row['latitude'],
            longitude=row['longitude'],
            finder_phone=row['finder_phone'],
            finder_message=row['finder_message'],
            created_at=row['created_at']
        )

    @staticmethod
    def create(user_id, latitude, longitude, finder_phone=None, finder_message=None):
        created_at = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        with db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO location_pings (user_id, latitude, longitude, finder_phone, finder_message, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, latitude, longitude, finder_phone, finder_message, created_at))
            return cursor.lastrowid

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'finder_phone': self.finder_phone,
            'finder_message': self.finder_message,
            'created_at': self.created_at
        }


# Initialize database on import
init_db()