"""Importa processos de um CSV (planilha de controle do PJe) para a seção Processos.

Uso:  python importar_processos.py caminho\\processos.csv [--perfil "Dr. João Alves de Lacerda"] [--sistema "PJe TJCE 1º grau"] [--grau "1º grau"]
Idempotente: rodar de novo atualiza/ignora pelo número CNJ, sem duplicar.
"""
import argparse
import csv
import os
from pathlib import Path

if not os.getenv('DATABASE_URL') and Path('.env').exists():
    for line in Path('.env').read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            key, value = line.split('=', 1)
            os.environ.setdefault(key.strip(), value.strip())

from app import init, db, import_process_rows

parser = argparse.ArgumentParser()
parser.add_argument('csv_path')
parser.add_argument('--perfil', default='Dr. João Alves de Lacerda')
parser.add_argument('--sistema', default='PJe TJCE 1º grau')
parser.add_argument('--grau', default='1º grau')
args = parser.parse_args()

with open(args.csv_path, encoding='utf-8-sig', newline='') as fh:
    rows = list(csv.DictReader(fh, delimiter=';'))

init()
with db() as c:
    responsible = c.execute("SELECT id FROM users WHERE name LIKE ? AND role IN ('admin','staff') LIMIT 1", ('%João Alves de Lacerda%',)).fetchone()
    stats = import_process_rows(c, rows, actor_id=None, source='importado', court_system=args.sistema, degree=args.grau,
                                lawyer_profile=args.perfil, responsible_id=responsible['id'] if responsible else None)
print(len(rows), 'linhas lidas;', stats)
