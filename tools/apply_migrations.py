#!/usr/bin/env python
"""
Apply SQL migrations in the `migrations/` folder to the configured MySQL database.
This script reads DB config from `app.config.ConfigManager` if available, otherwise
uses defaults from `app.config.DatabaseConfig`. It will prompt for a password if
one is not set.

Usage (Windows cmd):
  python tools\apply_migrations.py

"""
import os
import sys
import glob
import getpass
import mysql.connector

# Asegurar que el paquete 'app' es importable cuando se ejecuta desde tools/
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.config import ConfigManager, DatabaseConfig

# Load saved config if exists
cfg = ConfigManager.load_db_config()
if not isinstance(cfg, DatabaseConfig):
    cfg = DatabaseConfig()

print("Database target:")
print(f" host={cfg.host} port={cfg.port} user={cfg.user} database={cfg.database}")

pwd = cfg.to_dict().get('password') if hasattr(cfg, 'to_dict') else None
if not pwd:
    pwd = getpass.getpass("DB password (leave empty if none): ")

migrations_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'migrations')
if not os.path.isdir(migrations_dir):
    print("No migrations folder found at:", migrations_dir)
    raise SystemExit(1)

sql_files = sorted(glob.glob(os.path.join(migrations_dir, '*.sql')))
if not sql_files:
    print("No migration files found in", migrations_dir)
    raise SystemExit(0)

conn = None
try:
    conn = mysql.connector.connect(
        host=cfg.host,
        port=cfg.port,
        user=cfg.user,
        password=pwd,
        database=cfg.database,
        autocommit=False,
    )
    cursor = conn.cursor()

    for sql_file in sql_files:
        print("Applying:", os.path.basename(sql_file))
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql = f.read()
        try:
            for stmt in [s.strip() for s in sql.split(';') if s.strip()]:
                cursor.execute(stmt)
            conn.commit()
            print(" OK")
        except Exception as e:
            conn.rollback()
            print(" Failed:", e)
            raise

    print("All migrations applied.")
finally:
    if conn:
        conn.close()
