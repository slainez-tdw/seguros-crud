"""
Database connection module for RDS PostgreSQL via RDS Proxy.
Connection is created once at module import and reused across Lambda invocations.
"""
import os
from contextlib import contextmanager
from typing import Optional
import psycopg
from psycopg.rows import dict_row

# Environment variables
DB_CONNECTION = os.environ.get("DB_CONNECTION", "")  # Full connection string (optional)
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_DATABASE = os.environ.get("DB_DATABASE", "seguros")
DB_USERNAME = os.environ.get("DB_USERNAME", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

# Global connection - initialized once and reused
_connection: Optional[psycopg.Connection] = None


def get_connection_string() -> str:
    """
    Build connection string from environment variables.
    Prefer DB_CONNECTION if provided, otherwise build from individual params.
    """
    if DB_CONNECTION:
        return DB_CONNECTION
    
    return f"host={DB_HOST} port={DB_PORT} dbname={DB_DATABASE} user={DB_USERNAME} password={DB_PASSWORD}"


def get_connection() -> psycopg.Connection:
    """
    Get or create the global database connection.
    This connection is reused across Lambda invocations (warm starts).
    """
    global _connection
    
    if _connection is None or _connection.closed:
        conn_string = get_connection_string()
        _connection = psycopg.connect(
            conn_string,
            row_factory=dict_row,  # Return rows as dicts
            autocommit=False,  # Explicit transaction control
        )
    
    return _connection


@contextmanager
def get_cursor():
    """
    Context manager for getting a cursor from the global connection.
    Usage:
        with get_cursor() as cur:
            cur.execute("SELECT * FROM table")
            rows = cur.fetchall()
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield cur
    finally:
        cur.close()


@contextmanager
def transaction():
    """
    Context manager for explicit transactions.
    Usage:
        with transaction() as cur:
            cur.execute("INSERT ...")
            cur.execute("UPDATE ...")
        # Auto-commits on success, rolls back on exception
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def close_connection():
    """
    Close the global connection. Useful for cleanup or testing.
    """
    global _connection
    if _connection and not _connection.closed:
        _connection.close()
        _connection = None
