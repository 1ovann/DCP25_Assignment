import sqlite3

# connect to sqlite database
def get_connection():
    conn = sqlite3.connect('tunes.db')
    return conn

# setup the database table
def setup_database():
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

# save a single tune to database
def save_tune(tune):
    conn = get_connection()
    cursor = conn.cursor()
    
    # insert the tune data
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

# count how many tunes are in the database
def get_tune_count():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM tunes')
    count = cursor.fetchone()[0]
    conn.close()
    return count
