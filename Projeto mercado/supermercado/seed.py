from database import init_db
from database.models import Produto
from database.repositories import ProdutoRepository


def seed():
    init_db()

    produtos = [
        Produto(codigo_barras="7891000100101", nome="Arroz Branco 5kg", preco=28.90, tipo_venda="unidade", quantidade_estoque=100, categoria="Alimentos"),
        Produto(codigo_barras="7891000100200", nome="Feijão Carioca 1kg", preco=12.50, tipo_venda="unidade", quantidade_estoque=150, categoria="Alimentos"),
        Produto(codigo_barras="7891000100309", nome="Macarrão Espaguete 500g", preco=4.90, tipo_venda="unidade", quantidade_estoque=200, categoria="Alimentos"),
        Produto(codigo_barras="7891000100408", nome="Óleo de Soja 900ml", preco=8.70, tipo_venda="unidade", quantidade_estoque=80, categoria="Alimentos"),
        Produto(codigo_barras="7891000100507", nome="Açúcar Cristal 1kg", preco=6.50, tipo_venda="unidade", quantidade_estoque=120, categoria="Alimentos"),
        Produto(codigo_barras="7891000100606", nome="Café Torrado 500g", preco=19.90, tipo_venda="unidade", quantidade_estoque=90, categoria="Alimentos"),
        Produto(codigo_barras="7891000100705", nome="Picanha Bovina", preco=49.90, tipo_venda="peso", quantidade_estoque=50, categoria="Carnes"),
        Produto(codigo_barras="7891000100804", nome="Filé de Frango", preco=24.90, tipo_venda="peso", quantidade_estoque=60, categoria="Carnes"),
        Produto(codigo_barras="7891000100903", nome="Queijo Minas Frescal", preco=45.90, tipo_venda="peso", quantidade_estoque=25, categoria="Laticínios"),
        Produto(codigo_barras="7891000101009", nome="Presunto Coentro", preco=38.90, tipo_venda="peso", quantidade_estoque=30, categoria="Laticínios"),
        Produto(codigo_barras="7891000101108", nome="Leite Integral 1L", preco=5.90, tipo_venda="unidade", quantidade_estoque=200, categoria="Laticínios"),
        Produto(codigo_barras="7891000101207", nome="Manteiga com Sal 200g", preco=12.90, tipo_venda="unidade", quantidade_estoque=100, categoria="Laticínios"),
        Produto(codigo_barras="7891000101306", nome="Pão de Forma", preco=8.90, tipo_venda="unidade", quantidade_estoque=50, categoria="Panificadora"),
        Produto(codigo_barras="7891000101405", nome="Sabonete Dove 100g", preco=6.90, tipo_venda="unidade", quantidade_estoque=150, categoria="Higiene"),
        Produto(codigo_barras="7891000101504", nome="Detergente 500ml", preco=4.50, tipo_venda="unidade", quantidade_estoque=100, categoria="Limpeza"),
    ]

    repo = ProdutoRepository()
    for prod in produtos:
        try:
            repo.criar(prod)
            print(f"[OK] Criado: {prod.nome}")
        except Exception as e:
            print(f"[ERRO] Falha ao criar {prod.nome}: {e}")

    print("\nSeed completo!")


if __name__ == "__main__":
    seed()