from typing import List, Dict, Any
from .database import Database

class ProductModel:
    def __init__(self, db: Database):
        self.db = db

    def create_product(self, data: Dict[str, Any]) -> int:
        with self.db.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO products (
                    descricao, ncm, categoria, quantidade,
                    preco_compra_unit, preco_venda_unit,
                    preco_compra_total, preco_venda_total,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["descricao"],
                    data["ncm"],
                    data["categoria"],
                    data["quantidade"],
                    data["preco_compra_unit"],
                    data["preco_venda_unit"],
                    data["preco_compra_total"],
                    data["preco_venda_total"],
                    data.get("created_at"),
                    data.get("updated_at"),
                ),
            )
            conn.commit()
            return cur.lastrowid

    def update_product(self, product_id: int, data: Dict[str, Any]) -> None:
        with self.db.connect() as conn:
            conn.execute(
                """
                UPDATE products SET
                    descricao = ?,
                    ncm = ?,
                    categoria = ?,
                    quantidade = ?,
                    preco_compra_unit = ?,
                    preco_venda_unit = ?,
                    preco_compra_total = ?,
                    preco_venda_total = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    data["descricao"],
                    data["ncm"],
                    data["categoria"],
                    data["quantidade"],
                    data["preco_compra_unit"],
                    data["preco_venda_unit"],
                    data["preco_compra_total"],
                    data["preco_venda_total"],
                    data["updated_at"],
                    product_id,
                ),
            )
            conn.commit()

    def delete_product(self, product_id: int) -> None:
        with self.db.connect() as conn:
            conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
            conn.commit()

    def get_products(self, filters: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        filters = filters or {}
        sql = "SELECT * FROM products"
        clauses = []
        params = []

        if "descricao" in filters:
            clauses.append("LOWER(descricao) LIKE ?")
            params.append(f"%{filters['descricao'].lower()}%")
        if "categoria" in filters:
            clauses.append("categoria = ?")
            params.append(filters["categoria"])
        if "ncm" in filters:
            clauses.append("ncm LIKE ?")
            params.append(f"%{filters['ncm']}%")

        if clauses:
            sql += " WHERE " + " AND ".join(clauses)

        sql += " ORDER BY id DESC"

        with self.db.connect() as conn:
            cur = conn.execute(sql, params)
            rows = cur.fetchall()
            return [dict(row) for row in rows]

    def get_product(self, product_id: int) -> Dict[str, Any] | None:
        with self.db.connect() as conn:
            cur = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            row = cur.fetchone()
            return dict(row) if row else None
