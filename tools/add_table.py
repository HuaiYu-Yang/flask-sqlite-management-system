import sqlite3
from datetime import datetime
from pathlib import Path

# 连接已有的 SQLite 数据库（如果不存在则创建）
TASKS_DB_PATH = Path(__file__).resolve().parent.parent / "tasks.db"
conn = sqlite3.connect(TASKS_DB_PATH)
cursor = conn.cursor()

# 创建坐标表（position_data）
cursor.execute("""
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
""")

# 创建车辆状态表（vehicle_status）
cursor.execute("""
CREATE TABLE IF NOT EXISTS vehicle_status (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    status TEXT CHECK(status IN ('待机', '工作', '返航'))
)
""")

# 创建航点任务表（waypoint_tasks）
cursor.execute("""
CREATE TABLE IF NOT EXISTS waypoint_tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    remaining_waypoints INTEGER,
    current_target INTEGER,
    selected_task TEXT
)
""")

# 插入一些示例数据
now = datetime.now().isoformat()

# 示例坐标数据
cursor.execute("""
INSERT INTO position_data (timestamp, x, y, z, qx, qy, qz, qw)
VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (now, 1.0, 2.0, 3.0, 0.0, 0.0, 0.0, 1.0))

# 示例车辆状态数据
cursor.execute("""
INSERT INTO vehicle_status (timestamp, status)
VALUES (?, ?)
""", (now, '待机'))

# 示例航点任务数据
cursor.execute("""
INSERT INTO waypoint_tasks (timestamp, remaining_waypoints, current_target, selected_task)
VALUES (?, ?, ?, ?)
""", (now, 5, 2, '2号'))

# 提交事务并关闭连接
conn.commit()
conn.close()
