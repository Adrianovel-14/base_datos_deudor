#!/usr/bin/env python
"""
Backfill the `interes` column in `credito` by extracting a percentage from the
`descripcion` field (pattern like 'Interés: 12%'). If none found, sets 12.00.

Usage:
  python tools\backfill_interes.py
"""
import re
import sys
import os
import getpass
import mysql.connector

# Asegurar que el paquete 'app' es importable cuando se ejecuta desde tools/
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.config import ConfigManager, DatabaseConfig

cfg = ConfigManager.load_db_config()
if not isinstance(cfg, DatabaseConfig):
    cfg = DatabaseConfig()

pwd = cfg.to_dict().get('password') if hasattr(cfg, 'to_dict') else None
if not pwd:
    pwd = getpass.getpass("DB password (leave empty if none): ")

conn = mysql.connector.connect(
    host=cfg.host, port=cfg.port, user=cfg.user, password=pwd, database=cfg.database
)
cur = conn.cursor(dictionary=True)

cur.execute("SELECT codigo_credito, descripcion FROM credito")
rows = cur.fetchall()

updated = 0
for r in rows:
    cid = r['codigo_credito']
    desc = r.get('descripcion') or ''
    m = re.search(r'Inter[ií]s[:\s]*([0-9]+(?:\.[0-9]+)?)%', desc)
    if m:
        val = float(m.group(1))
    else:
        val = 12.0
    try:
        cur2 = conn.cursor()
        cur2.execute("UPDATE credito SET interes = %s WHERE codigo_credito = %s", (val, cid))
        conn.commit()
        updated += 1
    except Exception as e:
        print(f"Failed to update {cid}: {e}")

print(f"Backfilled interes for {updated} rows.")
conn.close()
