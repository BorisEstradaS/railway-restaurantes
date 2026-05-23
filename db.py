import os
import psycopg2
from psycopg2.extras import RealDictCursor
from urllib.parse import urlparse

def get_connection():
    """
    Supports both DATABASE_URL (Railway) and individual env vars (local).
    """
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        # Railway injects postgres:// — psycopg2 needs postgresql://
        if database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql://", 1)
        return psycopg2.connect(database_url)
    else:
        return psycopg2.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", 5432),
            dbname=os.getenv("POSTGRES_DB", "chatdb"),
            user=os.getenv("POSTGRES_USER", "admin"),
            password=os.getenv("POSTGRES_PASSWORD", "secret"),
        )


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id SERIAL PRIMARY KEY,
            role VARCHAR(20) NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


def save_message(role: str, content: str):
    """Persist a message to PostgreSQL."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO chat_history (role, content) VALUES (%s, %s)",
            (role, content)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[DB] Error saving message: {e}")


def get_history(limit: int = 30):
    """Retrieve the last N messages from PostgreSQL."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT role, content FROM chat_history ORDER BY created_at DESC LIMIT %s",
            (limit,)
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return list(reversed(rows))  # Chronological order
    except Exception as e:
        print(f"[DB] Error fetching history: {e}")
        return []


def clear_history():
    """Delete all chat history."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM chat_history")
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[DB] Error clearing history: {e}")
