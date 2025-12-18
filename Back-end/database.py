import sqlite3
import os
import logging

logger = logging.getLogger(__name__)

DATABASE_FILE = 'security.db' # Changed from 'passwords.db' to a more general name

def get_db_connection():
    """Establishes and returns a database connection."""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    return conn

def init_db():
    """Initializes the database schema."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create user table (for authentication)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, -- Storing hashed password
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create passwords table (for password manager)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER, -- Link to user table
            website TEXT NOT NULL,
            username TEXT NOT NULL,
            password_hash TEXT NOT NULL, -- Hashed password for storage
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES user(id)
        )
    ''')
    
    # Add other tables if needed for firewall rules, scanner logs, etc.
    # For simplicity, firewall rules and scanner logs might be file-based or in-memory for this example.

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully.")

if __name__ == '__main__':
    # This block runs only if database.py is executed directly
    if os.path.exists(DATABASE_FILE):
        os.remove(DATABASE_FILE) # Clean up old db for fresh start
        logger.info(f"Removed existing database: {DATABASE_FILE}")
    init_db()
    logger.info("Database setup complete.")

