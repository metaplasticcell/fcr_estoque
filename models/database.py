import sqlite3
from pathlib import Path

class Database:
    def __init__(self):
        base = Path(__file__).resolve().parents[1]
        self.data_dir = base / "data"
        self.data_dir.mkdir(exist_ok=True)
        self.db_path = self.data_dir / "fcr_estoque.db"
        self._ensure_schema()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_schema(self):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    descricao TEXT NOT NULL,
                    ncm TEXT NOT NULL CHECK (length(ncm) = 8),
                    categoria TEXT NOT NULL CHECK (categoria IN (
                        'brinquedos',
                        'utensílios domésticos',
                        'informática',
                        'material escolar'
                    )),
                    quantidade INTEGER NOT NULL CHECK (quantidade >= 0),
                    preco_compra_unit REAL NOT NULL CHECK (preco_compra_unit >= 0),
                    preco_venda_unit REAL NOT NULL CHECK (preco_venda_unit >= 0),
                    preco_compra_total REAL NOT NULL,
                    preco_venda_total REAL NOT NULL,
                    created_at TEXT,
                    updated_at TEXT
                );
                """
            )
            conn.commit()
