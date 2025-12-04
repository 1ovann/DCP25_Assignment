"""
Database operations for ABC Tunes application.

Handles SQLite connection, table setup, and data storage.
"""

import sqlite3
from typing import Dict, Optional


def get_connection() -> sqlite3.Connection:
    """
    Create connection to SQLite database.
    
    Returns:
        sqlite3.Connection: Active database connection
    """
    conn = sqlite3.connect('tunes.db')
    return conn


def setup_database() -> None:
    """
    Create the tunes table in the database.
    
    Drops existing table first to prevent duplicates when reloading data.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # drop old table first so we don't get duplicates when reloading
    cursor.execute('DROP TABLE IF EXISTS tunes')
    
    # create the tunes table with all the fields we need
    cursor.execute('''
        CREATE TABLE tunes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tune_number INTEGER,
            title TEXT,
            tune_type TEXT,
            key_signature TEXT,
            book_number INTEGER,
            full_notation TEXT
        )
    ''')
    
    conn.commit()
    conn.close()


def save_tune(tune: Dict[str, Optional[str]]) -> None:
    """
    Save a single tune to the database.
    
    Args:
        tune: Dictionary containing tune metadata
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # insert the tune data - using ? placeholders for safety
    cursor.execute('''
        INSERT INTO tunes (tune_number, title, tune_type, key_signature, book_number, full_notation)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        tune['tune_number'],
        tune['title'],
        tune['tune_type'],
        tune['key_signature'],
        tune['book_number'],
        tune['full_notation']
    ))
    
    conn.commit()
    conn.close()


def get_tune_count() -> int:
    """
    Get total number of tunes in database.
    
    Returns:
        int: Count of tunes
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM tunes')
    count = cursor.fetchone()[0]  # fetchone() returns a tuple
    conn.close()
    return count
