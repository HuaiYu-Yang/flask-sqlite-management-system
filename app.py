import sqlite3
import os
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from tools.database import get_db_connection, get_tasks_connection, init_db
import glob

app = Flask(__name__)
app.secret_key = 'your_secret_key_here' # 请替换成你的密钥

BASE_DIR = Path(__file__).parent
ALLOWED_DIRS = {
    "当前目录": str(BASE_DIR),
    "上一级目录": str(BASE_DIR.parent),
    "数据库目录": str(BASE_DIR / "databases"),
}


# 允许未登录访问的路由
@app.before_request
def require_login():
    allowed_routes = ['login', 'do_login', 'static']
    if request.endpoint not in allowed_routes and 'user' not in session:
        return redirect(url_for('login'))

@app.route('/', methods=['GET'])
def login():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def do_login():
    username = request.form['username']
    password = request.form['password']
    role = request.form['role']

    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ? AND role = ?', (username, role)).fetchone()
    conn.close()

    if user and check_password_hash(user['password'], password):
        session['user'] = user['username']
        session['role'] = user['role']
        if user['role'] == 'admin':
            return redirect('/admin')
        else:
            return redirect('/')
    else:
        return '登录失败，用户名或密码错误'

def get_all_dbs(path=None):
    if path is None:
        path = str(BASE_DIR)
    return [f for f in os.listdir(path) if f.endswith('.db') and os.path.isfile(os.path.join(path, f))]

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin')
def admin():
    db_dir_key = request.args.get('db_dir', '当前目录')
    db_dir = ALLOWED_DIRS.get(db_dir_key, str(BASE_DIR))

    dbs = get_all_dbs(db_dir)
    current_db_name = request.args.get('db')
    current_db = os.path.join(db_dir, current_db_name) if current_db_name else None 
    current_table = request.args.get('table')
    search = request.args.get('search', '').strip()
    tables, fields, data = [], [], []

    if current_db and os.path.exists(current_db):
        conn = sqlite3.connect(current_db)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        tables = [row['name'] for row in cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )]

        if current_table and current_table in tables:
            cursor.execute(f"PRAGMA table_info({current_table})")
            fields = [row['name'] for row in cursor.fetchall()]

            if search:
                conditions = " OR ".join([f"{f} LIKE ?" for f in fields if f != 'id'])
                values = [f"%{search}%"] * len([f for f in fields if f != 'id'])
                cursor.execute(f"SELECT * FROM {current_table} WHERE {conditions}", values)
            else:
                cursor.execute(f"SELECT * FROM {current_table}")

            data = cursor.fetchall()

        conn.close()

    return render_template('admin.html',
                           current_db_path=current_db,
                           allowed_dirs=ALLOWED_DIRS,
                           selected_dir=db_dir_key,
                           dbs=dbs,
                           current_db=current_db_name,
                           tables=tables,
                           current_table=current_table,
                           fields=fields,
                           data=data,
                           search=search)
@app.route('/edit')
def edit_record():
    db = request.args.get('db')
    table = request.args.get('table')
    record_id = request.args.get('id')

    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(f"PRAGMA table_info({table})")
    fields = [row['name'] for row in cursor.fetchall()]

    cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (record_id,))
    record = cursor.fetchone()
    conn.close()

    return render_template('edit.html', db=db, table=table, record=record, fields=fields)

@app.route('/update', methods=['POST'])
def update_record():
    db = request.form.get('db')
    table = request.form.get('table')
    record_id = request.form.get('id')

    fields = [key for key in request.form.keys() if key not in ['db', 'table', 'id']]
    values = [request.form[f] for f in fields]
    sql = f"UPDATE {table} SET {', '.join([f'{f} = ?' for f in fields])} WHERE id = ?"

    conn = sqlite3.connect(db)
    cursor = conn.cursor()
    cursor.execute(sql, values + [record_id])
    conn.commit()
    conn.close()

    return redirect(url_for('admin', db=db, table=table))

@app.route('/add', methods=['POST'])
def add_record():
    db = request.args.get('db')
    table = request.args.get('table')
    if not db or not table:
        return '缺少数据库或表名', 400

    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    # 构造插入语句
    fields = [key for key in request.form.keys()]
    values = [request.form[key] for key in fields]
    sql = f"INSERT INTO {table} ({','.join(fields)}) VALUES ({','.join(['?']*len(values))})"
    cursor.execute(sql, values)
    conn.commit()
    conn.close()

    return redirect(url_for('admin', db=db, table=table))

@app.route('/delete')
def delete_record():
    db = request.args.get('db')
    table = request.args.get('table')
    record_id = request.args.get('id')
    if not all([db, table, record_id]):
        return '缺少参数', 400

    conn = sqlite3.connect(db)
    cursor = conn.cursor()
    cursor.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()

    return redirect(url_for('admin', db=db, table=table))

# ----------------------------------------
@app.route('/viewer')
def index():
    conn = get_tasks_connection()

    position = conn.execute('SELECT * FROM position_data ORDER BY timestamp DESC LIMIT 1').fetchone()
    vehicle_status = conn.execute('SELECT * FROM vehicle_status ORDER BY timestamp DESC LIMIT 1').fetchone()
    waypoint_tasks = conn.execute('SELECT * FROM waypoint_tasks ORDER BY timestamp DESC LIMIT 1').fetchone()
    conn.close()

    def safe_row(row, defaults):
        if row is None:
            return defaults
        return {**defaults, **dict(row)}

    # fallback defaults
    position = safe_row(position, {
        'x': 0, 'y': 0, 'z': 0,
        'qx': 0, 'qy': 0, 'qz': 0, 'qw': 1
    })
    vehicle_status = safe_row(vehicle_status, {
        'timestamp': '无', 'status': '未知'
    })
    waypoint_tasks = safe_row(waypoint_tasks, {
        'remaining_waypoints': 0,
        'current_target': '无',
        'selected_task': '无',
        'timestamp': '无'
    })

    # 尝试加载地图
    map_meta = None
    map_image_url = None
    import os, yaml
    map_yaml_path = os.path.join('static', 'map', 'map.yaml')
    if os.path.exists(map_yaml_path):
        with open(map_yaml_path) as f:
            map_meta = yaml.safe_load(f)
        map_image_url = url_for('static', filename='map/' + map_meta['image'])

    return render_template(
        'index.html',
        position_data=position,
        vehicle_status=vehicle_status,
        waypoint_tasks=waypoint_tasks,
        map_meta=map_meta,
        map_image_url=map_image_url
    )

if __name__ == '__main__':
    init_db()
    app.run(debug=True,port=2000)

