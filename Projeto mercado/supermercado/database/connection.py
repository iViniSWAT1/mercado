"""
Database connection and table initialization for SQLite.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "supermercado.db"


def get_db() -> sqlite3.Connection:
    """
    Get a database connection.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """
    Initialize the database with required tables.
    """
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_barras TEXT UNIQUE NOT NULL,
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            tipo_venda TEXT NOT NULL CHECK(tipo_venda IN ('unidade', 'peso')),
            quantidade_estoque REAL NOT NULL DEFAULT 0,
            categoria TEXT,
            ativo INTEGER NOT NULL DEFAULT 1
        )
    """)

    # Create vendas table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            total REAL NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'confirmada' CHECK(status IN ('pendente', 'concluida', 'cancelada', 'confirmada'))
        )
    """)

    # Create itens_venda table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itens_venda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id INTEGER NOT NULL,
            produto_id INTEGER NOT NULL,
            quantidade REAL NOT NULL,
            preco_unitario REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (venda_id) REFERENCES vendas(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        )
    """)

    conn.commit()