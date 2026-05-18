import sqlite3
from contextlib import closing
from datetime import datetime
from typing import List, Dict, Any

DATABASE = 'sora.db'

def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with closing(get_connection()) as conn:
        with conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message TEXT NOT NULL,
                    remind_at TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS daily_plans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task TEXT NOT NULL,
                    completed BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS conversation_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conv_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS rag_docs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doc_key TEXT UNIQUE NOT NULL,
                    content TEXT NOT NULL,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS api_keys (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    key TEXT UNIQUE NOT NULL,
                    allowed_levels TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS leaderboard (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_name TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    level INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

# Notes operations
def add_note(content: str) -> int:
    with closing(get_connection()) as conn:
        cursor = conn.execute('INSERT INTO notes (content) VALUES (?)', (content,))
        conn.commit()
        return cursor.lastrowid

def get_all_notes() -> List[Dict[str, Any]]:
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT * FROM notes ORDER BY created_at DESC')
        return [dict(row) for row in cursor.fetchall()]

def delete_note(note_id: int):
    with closing(get_connection()) as conn:
        conn.execute('DELETE FROM notes WHERE id = ?', (note_id,))
        conn.commit()

# Reminders operations
def add_reminder(message: str, remind_at: str) -> int:
    with closing(get_connection()) as conn:
        cursor = conn.execute('INSERT INTO reminders (message, remind_at) VALUES (?, ?)', (message, remind_at))
        conn.commit()
        return cursor.lastrowid

def get_all_reminders() -> List[Dict[str, Any]]:
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT * FROM reminders ORDER BY remind_at')
        return [dict(row) for row in cursor.fetchall()]

def delete_reminder(reminder_id: int):
    with closing(get_connection()) as conn:
        conn.execute('DELETE FROM reminders WHERE id = ?', (reminder_id,))
        conn.commit()

# Daily plans operations
def add_daily_plan(task: str) -> int:
    with closing(get_connection()) as conn:
        cursor = conn.execute('INSERT INTO daily_plans (task) VALUES (?)', (task,))
        conn.commit()
        return cursor.lastrowid

def get_all_daily_plans() -> List[Dict[str, Any]]:
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT * FROM daily_plans ORDER BY created_at DESC')
        return [dict(row) for row in cursor.fetchall()]

def update_daily_plan(plan_id: int, completed: bool):
    with closing(get_connection()) as conn:
        conn.execute('UPDATE daily_plans SET completed = ? WHERE id = ?', (completed, plan_id))
        conn.commit()

def delete_daily_plan(plan_id: int):
    with closing(get_connection()) as conn:
        conn.execute('DELETE FROM daily_plans WHERE id = ?', (plan_id,))
        conn.commit()

# Chat history operations
def add_chat_message(role: str, content: str):
    with closing(get_connection()) as conn:
        conn.execute('INSERT INTO chat_history (role, content) VALUES (?, ?)', (role, content))
        conn.commit()

def get_chat_history() -> List[Dict[str, Any]]:
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT * FROM chat_history ORDER BY created_at')
        return [dict(row) for row in cursor.fetchall()]

def clear_chat_history():
    with closing(get_connection()) as conn:
        conn.execute('DELETE FROM chat_history')
        conn.commit()

# Conversation-scoped chat operations
def add_conversation_message(conv_id: str, role: str, content: str, ts: str = None):
    with closing(get_connection()) as conn:
        if ts is None:
            conn.execute('INSERT INTO conversation_messages (conv_id, role, content) VALUES (?, ?, ?)', (conv_id, role, content))
        else:
            conn.execute('INSERT INTO conversation_messages (conv_id, role, content, created_at) VALUES (?, ?, ?, ?)', (conv_id, role, content, ts))
        conn.commit()

def get_conversation_history(conv_id: str, limit: int = None):
    q = 'SELECT conv_id, role, content, created_at FROM conversation_messages WHERE conv_id = ? ORDER BY created_at'
    params = (conv_id,)
    if limit:
        q = q + ' LIMIT ?'
        params = (conv_id, limit)
    with closing(get_connection()) as conn:
        cursor = conn.execute(q, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def clear_conversation(conv_id: str):
    with closing(get_connection()) as conn:
        conn.execute('DELETE FROM conversation_messages WHERE conv_id = ?', (conv_id,))
        conn.commit()

# RAG document helpers
def add_rag_doc(doc_key: str, content: str, metadata: str = None):
    with closing(get_connection()) as conn:
        cursor = conn.execute('INSERT OR REPLACE INTO rag_docs (doc_key, content, metadata) VALUES (?, ?, ?)', (doc_key, content, metadata))
        conn.commit()
        return cursor.lastrowid

def get_rag_doc_by_key(doc_key: str):
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT * FROM rag_docs WHERE doc_key = ?', (doc_key,))
        row = cursor.fetchone()
        return dict(row) if row else None

def list_rag_docs(limit: int = 100):
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT * FROM rag_docs ORDER BY created_at DESC LIMIT ?', (limit,))
        return [dict(r) for r in cursor.fetchall()]


# API key helpers
def create_api_key(key: str, allowed_levels: str = None):
    with closing(get_connection()) as conn:
        cursor = conn.execute('INSERT OR REPLACE INTO api_keys (key, allowed_levels) VALUES (?, ?)', (key, allowed_levels))
        conn.commit()
        return cursor.lastrowid

def get_api_key(key: str):
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT * FROM api_keys WHERE key = ?', (key,))
        row = cursor.fetchone()
        return dict(row) if row else None


# Leaderboard helpers
def add_score(player_name: str, score: int, level: int):
    with closing(get_connection()) as conn:
        cursor = conn.execute('INSERT INTO leaderboard (player_name, score, level) VALUES (?, ?, ?)', (player_name, score, level))
        conn.commit()
        return cursor.lastrowid

def top_scores(limit: int = 10):
    with closing(get_connection()) as conn:
        cursor = conn.execute('SELECT player_name, score, level, created_at FROM leaderboard ORDER BY score DESC LIMIT ?', (limit,))
        return [dict(r) for r in cursor.fetchall()]
