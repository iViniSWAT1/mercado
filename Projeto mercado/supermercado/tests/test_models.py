import pytest
from database.models import Produto, Venda, ItemVenda


def test_produto_em_estoque_unidade():
    prod = Produto(id=1, nome="Teste", quantidade_estoque=10, tipo_venda="unidade")
    assert prod.em_estoque(5) is True
    assert prod.em_estoque(10) is True
    assert prod.em_estoque(11) is False


def test_produto_em_estoque_peso():
    prod = Produto(id=1, nome="Carne", quantidade_estoque=5.5, tipo_venda="peso")
    assert prod.em_estoque(2.5) is True
    assert prod.em_estoque(5.5) is True
    assert prod.em_estoque(6.0) is False


def test_item_venda_subtotal():
    item = ItemVenda(produto_id=1, quantidade=3, preco_unitario=10.0)
    assert item.subtotal == 30.0


def test_venda_total():
    item1 = ItemVenda(produto_id=1, quantidade=2, preco_unitario=10.0)
    item2 = ItemVenda(produto_id=2, quantidade=1, preco_unitario=15.0)
    venda = Venda(total=0.0, itens=[item1, item2])
    assert venda.total == 35.0


def test_venda_com_itens_default_factory():
    venda = Venda(total=0.0)
    assert venda.itens == []
    assert isinstance(venda.itens, list)