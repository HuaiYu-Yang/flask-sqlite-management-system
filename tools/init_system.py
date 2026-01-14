import sqlite3
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from tools.database import init_db

DATA_DB = BASE_DIR / "data.db"
TASKS_DB = BASE_DIR / "tasks.db"


TASKS_SCHEMA = {
    "position_data": """
        CREATE TABLE IF NOT EXISTS position_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            x REAL,
            y REAL,
            z REAL,
            qx REAL,
            qy REAL,
            qz REAL,
            qw REAL
        )
    """,
    "vehicle_status": """
        CREATE TABLE IF NOT EXISTS vehicle_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            status TEXT CHECK(status IN ('待机', '工作', '返航'))
        )
    """,
    "waypoint_tasks": """
        CREATE TABLE IF NOT EXISTS waypoint_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            remaining_waypoints INTEGER,
            current_target INTEGER,
            selected_task TEXT
        )
    """,
}

DATA_SCHEMA = {
    "items": """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        )
    """,
    "users": """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT CHECK(role IN ('user', 'admin')) NOT NULL
        )
    """,
}


def ensure_tasks_db():
    conn = sqlite3.connect(TASKS_DB)
    cursor = conn.cursor()
    for ddl in TASKS_SCHEMA.values():
        cursor.execute(ddl)
    conn.commit()
    conn.close()

def ensure_data_db():
    init_db()


def drop_all_tables(conn):
    cursor = conn.cursor()
    tables = [
        row[0]
        for row in cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
    ]
    for table in tables:
        cursor.execute(f"DROP TABLE IF EXISTS {table}")
    conn.commit()


def recreate_schema(conn, schema_map):
    cursor = conn.cursor()
    for ddl in schema_map.values():
        cursor.execute(ddl)
    conn.commit()


def confirm_reset():
    print("警告: 将清空所有数据库数据，且不可恢复。")
    print("Warning: This will delete all data in all databases and cannot be undone.")
    answer = input("是否继续? / Continue? (yes/no): ").strip().lower()
    return answer in {"y", "yes"}


def main():
    ensure_data_db()
    ensure_tasks_db()

    if not confirm_reset():
        print("已取消 / Canceled.")
        return

    with sqlite3.connect(DATA_DB) as conn:
        drop_all_tables(conn)
        recreate_schema(conn, DATA_SCHEMA)
    with sqlite3.connect(TASKS_DB) as conn:
        drop_all_tables(conn)
        recreate_schema(conn, TASKS_SCHEMA)

    print("初始化完成，数据已清空 / Initialization complete, data cleared.")


if __name__ == "__main__":
    main()
