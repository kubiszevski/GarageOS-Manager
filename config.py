import os
import sys
import sqlite3
import unicodedata
import winreg
from contextlib import contextmanager

def get_desktop_path():
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders")
        desktop, _ = winreg.QueryValueEx(key, "Desktop")
        return desktop
    except Exception:
        return os.path.join(os.path.expanduser("~"), "Desktop")

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, 'garage_os.db')
DESKTOP_PATH = get_desktop_path()

OS_FOLDER = os.path.join(DESKTOP_PATH, "OS_Loose_Auto_Eletrica")
BACKUP_FOLDER = os.path.join(DESKTOP_PATH, "Backups_Auto_Eletrica")

@contextmanager
def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row 
    con.execute("PRAGMA foreign_keys = ON;")
    
    try:
        yield con
        con.commit()
    except Exception as e:
        con.rollback()
        raise e
    finally:
        con.close()

def normalize(text: str) -> str:
    if text is None:
        return ""
    return ''.join(
        c for c in unicodedata.normalize('NFD', str(text))
        if unicodedata.category(c) != 'Mn'
    ).lower()