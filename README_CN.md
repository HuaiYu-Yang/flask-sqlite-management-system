# Flask SQLite 管理系统

[English](README.md)

![Python](https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.x-000000?logo=flask&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

一个轻量的 Flask 应用，用于登录后管理 SQLite 数据库，支持浏览与基础增删改查。

## 功能
- 登录与角色权限（`admin` 或 `user`）。
- 从允许的目录中列出 `.db` 文件。
- 浏览表结构与数据。
- 关键字搜索（排除 `id` 字段）。
- 记录的新增、编辑、删除。

## 运行环境
- Python 3.8+
- 依赖包：见 `requirements.txt`

## 快速开始
1) 安装依赖：
```bash
pip install -r requirements.txt
```
2) 创建用户：
```bash
python tools/add_user.py admin your_password admin
```
3) 启动服务：
```bash
python app.py
```
4) 打开：`http://127.0.0.1:2000`

## 使用说明
- 使用 `tools/add_user.py` 创建的账号登录。
- 管理页可选择数据库目录与 `.db` 文件。
- 选择表后可查看数据、搜索、编辑、新增或删除记录。
- 如需生成 `tasks.db` 的示例表与数据，可执行：
```bash
python tools/add_table.py
```
- 如需设置开机自启动（或取消），可执行：
```bash
python tools/autostart_setup.py
python tools/autostart_setup.py --remove
```
- 如需初始化并清空数据库（会提示确认），可执行：
```bash
python tools/init_system.py
```

## 允许的数据库目录
在 `app.py` 中配置：
- `.`（当前目录）
- `../databases`（可自行创建并放入 `.db` 文件）

## 项目结构
- `app.py`: Flask 路由与页面逻辑
- `tools/database.py`: 初始化与连接
- `tools/add_user.py`: 创建登录用户
- `tools/add_table.py`: 生成 `tasks.db` 的示例表与数据
- `tools/init_system.py`: 初始化表结构并可清空所有数据
- `tools/autostart_setup.py`: 自启动设置工具
- `data.db`: 主数据库（用户、示例表）
- `tasks.db`: 示例数据库（参考结构）
- `templates/`、`static/`: 前端模板与静态资源

## Tools
`tools/` 目录为辅助脚本：
- `tools/add_user.py`: 创建登录用户
- `tools/add_table.py`: 生成 `tasks.db` 示例表与数据
- `tools/init_system.py`: 初始化表结构并可清空所有数据
- `tools/autostart_setup.py`: 设置或移除自启动

## 备注
- 该工具适合本地使用，请勿直接暴露到公网。
- 实际使用前请修改 `app.secret_key`。
- `tasks.db` 仅为示例结构，可按需要自行设计。

## 许可证
MIT
