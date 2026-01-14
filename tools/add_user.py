import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

DATA_DB_PATH = Path(__file__).resolve().parent.parent / "data.db"


def add_user(username, password, role):
    conn = sqlite3.connect(DATA_DB_PATH)
    conn.execute(
        'INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
        (username, generate_password_hash(password), role)
    )
    conn.commit()
    conn.close()
    print(f'用户 {username} 添加成功，身份: {role}')

if __name__ == '__main__':
    import sys
    if len(sys.argv) != 4:
        print("用法: python tools/add_user.py 用户名 密码 角色(user/admin)")
    else:
        add_user(sys.argv[1], sys.argv[2], sys.argv[3])
