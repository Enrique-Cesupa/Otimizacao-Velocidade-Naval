import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "otimizacao_rotas.db"

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS simulacoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_hora TEXT NOT NULL,
                rota_nome TEXT NOT NULL,
                parametros_json TEXT NOT NULL,
                v_otimo REAL NOT NULL,
                custo_total_otimo REAL NOT NULL,
                economia_percentual REAL NOT NULL
            )
        """)

def salvar_simulacao(rota_nome: str, params: dict, resultado: dict) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO simulacoes (data_hora, rota_nome, parametros_json, v_otimo, custo_total_otimo, economia_percentual)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                rota_nome,
                json.dumps(params),
                resultado["v_otimo"],
                resultado["custo_total_otimo"],
                resultado["economia_percentual"]
            )
        )
        return cursor.lastrowid

def listar_simulacoes(limite: int = 10) -> list:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM simulacoes ORDER BY id DESC LIMIT ?", (limite,)
        ).fetchall()
        return [dict(row) for row in rows]