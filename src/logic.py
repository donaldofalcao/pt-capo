import os
import sqlite3
from stress_pt import word_stressed
from scansion_pt import scan_verse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LEMMA_DB = os.path.join(BASE_DIR, 'data', 'db', 'lemma_finder.db')
RHYMER_DB = os.path.join(BASE_DIR, 'data', 'db', 'rhymer.db')

def get_db_connection(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def get_lemma(form):
    conn = get_db_connection(LEMMA_DB)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT DISTINCT lemma AS LEMMA, cgram AS CGRAM FROM db_table WHERE form = ?",
            (form,)
        )
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()

def get_rhymes(form, cgram):
    conn = get_db_connection(RHYMER_DB)
    try:
        cursor = conn.cursor()
        if cgram and not form:
            cursor.execute(
                "SELECT form, cgram FROM db_table WHERE cgram = ? ORDER BY form",
                (cgram,)
            )
        elif cgram:
            escaped_form = form[::-1].replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
            cursor.execute(
                "SELECT form, cgram FROM db_table WHERE reversed_form LIKE ? ESCAPE '\\' AND cgram = ? ORDER BY form",
                (escaped_form + '%', cgram)
            )
        else:
            escaped_form = form[::-1].replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
            cursor.execute(
                "SELECT form, cgram FROM db_table WHERE reversed_form LIKE ? ESCAPE '\\' ORDER BY form",
                (escaped_form + '%',)
            )
        rows = cursor.fetchall()
        return [f"{r['form']} ({r['cgram']})" for r in rows]
    finally:
        conn.close()

def split_word_syllables(word):
    processed_word = word_stressed(word)
    raw_syllables = processed_word.split('|')
    return [
        {'text': syl.replace('"', ''), 'tonic': '"' in syl}
        for syl in raw_syllables
    ]
