import pytest
import tempfile
import os
from database.models import Produto
from database.repositories import ProdutoRepository
import database.connection as conn_module


@pytest.fixture(autouse=True)
def setup_temp_db():
    original_db_path = conn_module.DB_PATH
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        conn_module.DB_PATH = f.name

    from database.connection import init_db
    init_db()

    yield

    conn_module.DB_PATH = original_db_path
    try:
        os.unlink(conn_module.DB_PATH)
    except:
        pass


def test_criar_e_buscar_produto():
    prod = Produto(
        codigo_barras="123456789",
        nome="Produto Teste",
        preco=10.50,
        tipo_venda="unidade",
        quantidade_estoque=50
    )
    produto_id = ProdutoRepository.criar(prod)

    encontrado = ProdutoRepository.buscar_por_codigo("123456789")
    assert encontrado is not None
    assert encontrado.nome == "Produto Teste"
    assert encontrado.preco == 10.50
    assert encontrado.quantidade_estoque == 50


def test_buscar_por_nome():
    prod = Produto(
        codigo_barras="987654321",
        nome="Produto de Exemplo",
        preco=5.00,
        tipo_venda="unidade",
        quantidade_estoque=20
    )
    ProdutoRepository.criar(prod)

    resultados = ProdutoRepository.buscar_por_nome("Exemplo")
    assert len(resultados) >= 1
    assert any(p.nome == "Produto de Exemplo" for p in resultados)


def test_atualizar_estoque():
    prod = Produto(
        codigo_barras="111222333",
        nome="Produto Estoque",
        preco=3.00,
        tipo_venda="peso",
        quantidade_estoque=10.5
    )
    produto_id = ProdutoRepository.criar(prod)

    ProdutoRepository.atualizar_estoque(produto_id, 8.0)

    atualizado = ProdutoRepository.buscar_por_codigo("111222333")
    assert atualizado.quantidade_estoque == 8.0