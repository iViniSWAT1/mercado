"""
Dataclasses for database models.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Produto:
    """Product model."""
    id: Optional[int] = None
    codigo_barras: str = ""
    nome: str = ""
    preco: float = 0.0
    tipo_venda: str = "unidade"  # 'unidade', 'peso', 'volume'
    quantidade_estoque: float = 0.0
    categoria: str = ""
    ativo: bool = True

    def em_estoque(self, quantidade: float = 1.0) -> bool:
        """Check if product has sufficient stock for the given quantity."""
        return self.ativo and self.quantidade_estoque >= quantidade


@dataclass
class ItemVenda:
    """Sale item model."""
    id: Optional[int] = None
    venda_id: Optional[int] = None
    produto_id: Optional[int] = None
    quantidade: float = 0.0
    preco_unitario: float = 0.0

    @property
    def subtotal(self) -> float:
        """Calculate the subtotal for this item."""
        return round(self.quantidade * self.preco_unitario, 2)


@dataclass
class Venda:
    """Sale model."""
    id: Optional[int] = None
    data_hora: datetime = field(default_factory=datetime.now)
    status: str = "pendente"  # 'pendente', 'concluida', 'cancelada'
    itens: list[ItemVenda] = field(default_factory=list)

    @property
    def total(self) -> float:
        """Calculate the total from all items."""
        return round(sum(item.subtotal for item in self.itens), 2)

    def adicionar_item(self, item: ItemVenda) -> None:
        """Add an item to the sale."""
        self.itens.append(item)