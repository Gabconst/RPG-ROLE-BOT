import sqlite3
import os
from typing import Optional, Tuple, Any

# Define o caminho do banco de dados (suporta volume persistente via env var DB_PATH)
DB_PATH = os.getenv('DB_PATH', os.path.join(os.path.dirname(__file__), 'rpg_bot.db'))

def init_db() -> None:
    """Initializes the SQLite database and creates the characters table if it does not exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS characters (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            strength INTEGER DEFAULT 10,
            dexterity INTEGER DEFAULT 10,
            constitution INTEGER DEFAULT 10,
            intelligence INTEGER DEFAULT 10,
            wisdom INTEGER DEFAULT 10,
            charisma INTEGER DEFAULT 10,
            hp_max INTEGER DEFAULT 10,
            hp_current INTEGER DEFAULT 10
        )
    ''')
    conn.commit()
    conn.close()

def get_character(user_id: int) -> Optional[Tuple[Any, ...]]:
    """Retrieves character data for a given Discord user ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM characters WHERE user_id = ?', (user_id,))
    char = cursor.fetchone()
    conn.close()
    return char

def update_character(user_id: int, field: str, value: Any) -> None:
    """Updates a specific attribute field for a character, creating the record if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if character exists
    cursor.execute('SELECT 1 FROM characters WHERE user_id = ?', (user_id,))
    if not cursor.fetchone():
        cursor.execute('INSERT INTO characters (user_id) VALUES (?)', (user_id,))
    
    cursor.execute(f'UPDATE characters SET {field} = ? WHERE user_id = ?', (value, user_id))
    conn.commit()
    conn.close()

def get_modifier(value: int) -> int:
    """Calculates the D&D 5e ability modifier from an attribute score."""
    return (value - 10) // 2
