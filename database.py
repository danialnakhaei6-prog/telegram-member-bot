import sqlite3
import os

from config import DATABASE_PATH


def get_connection():
    os.makedirs(
        os.path.dirname(DATABASE_PATH),
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            poem_id INTEGER NOT NULL,
            poem_title TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, poem_id)
        )
    """)

    connection.commit()

    connection.close()


def register_user(user_id, username, first_name):

    connection = get_connection()

    connection.execute("""
        INSERT INTO users (
            user_id,
            username,
            first_name
        )
        VALUES (?, ?, ?)

        ON CONFLICT(user_id)
        DO UPDATE SET
            username = excluded.username,
            first_name = excluded.first_name
    """, (user_id, username, first_name))

    connection.commit()

    connection.close()


def add_favorite(user_id, poem_id, poem_title):

    connection = get_connection()

    try:

        connection.execute("""
            INSERT OR IGNORE INTO favorites (
                user_id,
                poem_id,
                poem_title
            )
            VALUES (?, ?, ?)
        """, (user_id, poem_id, poem_title))

        connection.commit()

    finally:

        connection.close()


def get_favorites(user_id):

    connection = get_connection()

    try:

        cursor = connection.execute("""
            SELECT poem_id, poem_title
            FROM favorites
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,))

        return cursor.fetchall()

    finally:

        connection.close()


def remove_favorite(user_id, poem_id):

    connection = get_connection()

    try:

        connection.execute("""
            DELETE FROM favorites
            WHERE user_id = ?
            AND poem_id = ?
        """, (user_id, poem_id))

        connection.commit()

    finally:

        connection.close()
