
import sqlite3
import json

from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "resumeiq.db"


# =====================================
# DATABASE CONNECTION
# =====================================

def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# =====================================
# INITIALIZE USERS TABLE
# =====================================

def init_users_table():

    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:

        connection.close()


# =====================================
# INITIALIZE ANALYSES TABLE
# =====================================

def init_db():

    init_users_table()

    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                filename TEXT NOT NULL,
                word_count INTEGER NOT NULL,
                match_score INTEGER NOT NULL,
                analysis_json TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                REFERENCES users(id)
            )
        """)

        # Check existing database columns

        columns = connection.execute(
            "PRAGMA table_info(analyses)"
        ).fetchall()

        column_names = [
            column["name"] for column in columns
        ]

        # Upgrade existing database safely

        if "user_id" not in column_names:

            connection.execute("""
                ALTER TABLE analyses
                ADD COLUMN user_id INTEGER
                REFERENCES users(id)
            """)

        # Create index for faster history queries

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_analyses_user_id
            ON analyses(user_id)
        """)

        connection.commit()

    finally:

        connection.close()


# =====================================
# CREATE USER
# =====================================

def create_user(full_name, email, password_hash):

    connection = get_connection()

    try:

        cursor = connection.execute("""
            INSERT INTO users (
                full_name,
                email,
                password_hash
            )
            VALUES (?, ?, ?)
        """, (
            full_name,
            email.strip().lower(),
            password_hash
        ))

        connection.commit()

        return cursor.lastrowid

    finally:

        connection.close()


# =====================================
# GET USER BY EMAIL
# =====================================

def get_user_by_email(email):

    connection = get_connection()

    try:

        user = connection.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (
            email.strip().lower(),
        )).fetchone()

        return dict(user) if user else None

    finally:

        connection.close()


# =====================================
# GET USER BY ID
# =====================================

def get_user_by_id(user_id):

    connection = get_connection()

    try:

        user = connection.execute("""
            SELECT
                id,
                full_name,
                email,
                created_at
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

        return dict(user) if user else None

    finally:

        connection.close()


# =====================================
# SAVE USER-SPECIFIC ANALYSIS
# =====================================

def save_analysis(filename, word_count, analysis, user_id):

    if user_id is None:

        raise ValueError("User ID is required.")

    connection = get_connection()

    try:

        cursor = connection.execute("""
            INSERT INTO analyses (
                user_id,
                filename,
                word_count,
                match_score,
                analysis_json
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            filename,
            word_count,
            analysis["match_score"],
            json.dumps(analysis)
        ))

        connection.commit()

        return cursor.lastrowid

    finally:

        connection.close()


# =====================================
# GET USER-SPECIFIC HISTORY
# =====================================

def get_history(user_id):

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                id,
                filename,
                word_count,
                match_score,
                created_at
            FROM analyses
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


# =====================================
# GET INDIVIDUAL USER REPORT
# =====================================

def get_analysis(analysis_id, user_id):

    connection = get_connection()

    try:

        row = connection.execute("""
            SELECT *
            FROM analyses
            WHERE id = ?
            AND user_id = ?
        """, (
            analysis_id,
            user_id
        )).fetchone()

        if row is None:

            return None

        return {
            "id": row["id"],
            "filename": row["filename"],
            "word_count": row["word_count"],
            "analysis": json.loads(
                row["analysis_json"]
            ),
            "created_at": row["created_at"],
            "status": "success"
        }

    finally:

        connection.close()


# =====================================
# DELETE USER-SPECIFIC REPORT
# =====================================

def delete_analysis(analysis_id, user_id):

    connection = get_connection()

    try:

        cursor = connection.execute("""
            DELETE FROM analyses
            WHERE id = ?
            AND user_id = ?
        """, (
            analysis_id,
            user_id
        ))

        connection.commit()

        return cursor.rowcount > 0

    finally:

        connection.close()


# =====================================
# INITIALIZE DATABASE
# =====================================

if __name__ == "__main__":

    init_db()

    print("ResumeIQ AI database updated successfully!")
