"""
Repository classes for database CRUD operations.
"""

from datetime import datetime
from typing import Optional

from database.connection import get_db
from database.models import ItemVenda, Produto, Venda


class ProdutoRepository:
    """Repository for Produto (Product) database operations."""

    def buscar_por_codigo(self, codigo_barras: str) -> Optional[Produto]:
        """
        Search for a product by its barcode code.

        Args:
            codigo_barras: The barcode to search for.

        Returns:
            Produto if found, None otherwise.
        """
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM produtos WHERE codigo_barras = ?",
                (codigo_barras,)
            )
            row = cursor.fetchone()
            if row:
                return self._row_to_produto(row)
            return None

    def buscar_por_nome(self, termo: str) -> list[Produto]:
        """
        Search for products by name (LIKE %termo%).

        Args:
            termo: The search term.

        Returns:
            List of matching products.
        """
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM produtos WHERE nome LIKE ? ORDER BY nome",
                (f"%{termo}%",)
            )
            return [self._row_to_produto(row) for row in cursor.fetchall()]

    def listar_todos(self) -> list[Produto]:
        """
        List all active products.

        Returns:
            List of all products.
        """
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM produtos ORDER BY nome")
            return [self._row_to_produto(row) for row in cursor.fetchall()]

    def criar(self, produto: Produto) -> int:
        """
        Create a new product.

        Args:
            produto: The product to create.

        Returns:
            The id of the created product.
        """
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO produtos (codigo_barras, nome, preco, tipo_venda, quantidade_estoque, categoria, ativo)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    produto.codigo_barras,
                    produto.nome,
                    produto.preco,
                    produto.tipo_venda,
                    produto.quantidade_estoque,
                    produto.categoria,
                    1 if produto.ativo else 0,
                )
            )
            conn.commit()
            return cursor.lastrowid

    def atualizar_estoque(self, produto_id: int, quantidade: float) -> None:
        """
        Update the stock quantity for a product.

        Args:
            produto_id: The product id.
            quantidade: The new quantity (absolute value, not delta).
        """
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE produtos SET quantidade_estoque = ? WHERE id = ?",
                (quantidade, produto_id)
            )
            conn.commit()

    @staticmethod
    def _row_to_produto(row) -> Produto:
        """Convert a database row to a Produto object."""
        return Produto(
            id=row["id"],
            codigo_barras=row["codigo_barras"],
            nome=row["nome"],
            preco=row["preco"],
            tipo_venda=row["tipo_venda"],
            quantidade_estoque=row["quantidade_estoque"],
            categoria=row["categoria"] or "",
            ativo=bool(row["ativo"]),
        )


class VendaRepository:
    """Repository for Venda (Sale) database operations."""

    def criar_venda(self, venda: Venda) -> int:
        """
        Create a new sale with all its items atomically.

        Args:
            venda: The sale to create.

        Returns:
            The id of the created sale.
        """
        with get_db() as conn:
            cursor = conn.cursor()
            # Use the calculated total from the property
            total = venda.total
            data_hora = venda.data_hora.strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute(
                """
                INSERT INTO vendas (data_hora, total, status)
                VALUES (?, ?, ?)
                """,
                (data_hora, total, venda.status)
            )
            venda_id = cursor.lastrowid

            # Insert all items
            for item in venda.itens:
                cursor.execute(
                    """
                    INSERT INTO itens_venda (venda_id, produto_id, quantidade, preco_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (venda_id, item.produto_id, item.quantidade, item.preco_unitario, item.subtotal)
                )

            conn.commit()
            return venda_id

    def listar_vendas_por_data(self, data: str) -> list[Venda]:
        """
        List all sales for a specific date.

        Args:
            data: Date in format "YYYY-MM-DD".

        Returns:
            List of sales on that date.
        """
        with get_db() as conn:
            cursor = conn.cursor()
            # Fetch all sales for the date
            cursor.execute(
                """
                SELECT * FROM vendas
                WHERE date(data_hora) = date(?)
                ORDER BY data_hora DESC
                """,
                (data,)
            )
            vendas = [self._row_to_venda(row) for row in cursor.fetchall()]

            if not vendas:
                return vendas

            # Fetch all items for these sales in one query (fixes N+1)
            venda_ids = [v.id for v in vendas]
            placeholders = ",".join("?" * len(venda_ids))
            cursor.execute(
                f"SELECT * FROM itens_venda WHERE venda_id IN ({placeholders})",
                venda_ids
            )
            itens_por_venda: dict[int, list[ItemVenda]] = {}
            for row in cursor.fetchall():
                item = self._row_to_item(row)
                if item.venda_id not in itens_por_venda:
                    itens_por_venda[item.venda_id] = []
                itens_por_venda[item.venda_id].append(item)

            # Assign items to each sale
            for venda in vendas:
                venda.itens = itens_por_venda.get(venda.id, [])

            return vendas

    def _buscar_itens(self, venda_id: int) -> list[ItemVenda]:
        """
        Search for items of a sale (private method).

        Args:
            venda_id: The sale id.

        Returns:
            List of items for that sale.
        """
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM itens_venda WHERE venda_id = ?",
                (venda_id,)
            )
            return [self._row_to_item(row) for row in cursor.fetchall()]

    @staticmethod
    def _row_to_venda(row) -> Venda:
        """Convert a database row to a Venda object."""
        return Venda(
            id=row["id"],
            data_hora=datetime.fromisoformat(row["data_hora"]),
            status=row["status"],
            itens=[],
        )

    @staticmethod
    def _row_to_item(row) -> ItemVenda:
        """Convert a database row to an ItemVenda object."""
        return ItemVenda(
            id=row["id"],
            venda_id=row["venda_id"],
            produto_id=row["produto_id"],
            quantidade=row["quantidade"],
            preco_unitario=row["preco_unitario"],
        )