# Design: Sistema de Caixa de Supermercado

**Data:** 2026-05-09
**Status:** Aprovado

---

## 1. Visão Geral

Sistema de gerenciamento e controle de caixa para supermercado, com interface PySide6 e banco SQLite. Permite que operadores registrem vendas scanneando produtos por código de barras, enquanto o administrador pode acompanhar operações via relatórios.

---

## 2. Stack Tecnológica

- **Linguagem:** Python 3
- **Interface:** PySide6
- **Banco de dados:** SQLite (arquivo local)
- **Controle de versão:** Git

---

## 3. Estrutura de Pastas

```
supermercado/
├── main.py                 # Ponto de entrada
├── database/
│   ├── __init__.py
│   ├── connection.py       # Conexão SQLite
│   ├── models.py           # Models (Produto, Venda, etc.)
│   └── repositories.py     # CRUD operations
├── ui/
│   ├── __init__.py
│   ├── main_window.py      # Janela principal
│   ├── widgets/
│   │   ├── __init__.py
│   │   ├── product_panel.py    # Painel de produto atual
│   │   └── cart_panel.py       # Carrinho/lista de compras
│   └── dialogs/
│       ├── __init__.py
│       └── product_search.py   # Busca de produtos
└── requirements.txt
```

---

## 4. Modelo de Dados

### 4.1 Produto
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | INTEGER | PK, autoincrement |
| codigo_barras | TEXT | Código único (scanner) |
| nome | TEXT | Nome do produto |
| preco | REAL | Preço unitário |
| tipo_venda | TEXT | "unidade" ou "peso" |
| quantidade_estoque | REAL | Qtd em estoque (unidades ou kg) |
| categoria | TEXT | Categoria do produto |
| ativo | INTEGER | 1=ativo, 0=inativo |

### 4.2 Venda
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | INTEGER | PK, autoincrement |
| data_hora | TEXT | Timestamp da venda |
| total | REAL | Valor total da venda |
| status | TEXT | "confirmada" |

### 4.3 ItemVenda
| Campo | Tipo | Descrição |
|-------|------|-----------|
| id | INTEGER | PK, autoincrement |
| venda_id | INTEGER | FK para Venda |
| produto_id | INTEGER | FK para Produto |
| quantidade | REAL | Qtd vendida (unidades ou kg) |
| preco_unitario | REAL | Preço no momento da venda |
| subtotal | REAL | quantidade × preco_unitario |

---

## 5. Interface de Caixa

### 5.1 Layout - Painel Dividido

```
┌─────────────────────────────────────────────────────────┐
│                      CAIXA                              │
├──────────────────────────┬─────────────────────────────┤
│                          │                             │
│   CARRINHO               │   PRODUTO ATUAL            │
│   ────────────           │   ────────────            │
│   Código │ Nome │ Qtd    │   Código: [___________]   │
│   001    │ Arroz│  2     │   Nome:   Arroz Branco    │
│   002    │ Feijão│ 1     │   Preço:  R$ 5,90         │
│   003    │ Macarrão│ 3   │   Tipo:   Unidade         │
│                          │   Qtd:    [___2___]        │
│                          │                             │
│                          │   [ADICIONAR]              │
│                          │                             │
├──────────────────────────┴─────────────────────────────┤
│                                                         │
│   TOTAL: R$ 45,70           [FINALIZAR VENDA]          │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 5.2 Comportamentos

1. **Leitura de código de barras:** Foca no campo código, aceita entrada do scanner
2. **Busca por nome:** Dialog popup para buscar produto por nome
3. **Adicionar ao carrinho:** Valida estoque antes de adicionar
4. **Remover item:** Botão ao lado de cada item no carrinho
5. **Alterar quantidade:** Permitir editar quantidade no carrinho
6. **Finalizar venda:**
   - Operador confirma que pagamento foi recebido
   - Sistema debita estoque
   - Sistema cria registro de venda + itens
   - Carrinho é limpo
   - Caixa pronto para próxima venda

---

## 6. Fluxo de Caixa

```
┌─────────────┐
│ Iniciar Caixa│
└──────┬──────┘
       │
       ▼
┌─────────────────┐    ┌──────────────────┐
│ Escanear/Digitar │───▶│ Produto encontrado │
│ Código Barras    │    └──────────────────┘
└─────────────────┘               │
       │                          ▼
       │                 ┌──────────────────┐
       │                 │ Estoque suficiente? │
       │                 └──────────────────┘
       │                    │            │
       │                   NÃO          SIM
       │                    │            │
       │                    ▼            ▼
       │            ┌──────────┐  ┌─────────────────┐
       │            │ Alerta   │  │ Adicionar ao    │
       │            │ Erro     │  │ Carrinho         │
       │            └──────────┘  └─────────────────┘
       │                                │
       │                                ▼
       │                         ┌──────────────────┐
       │                         │ Mais produtos?    │
       │                         └──────────────────┘
       │                            │         │
       │                           SIM        NÃO
       │                            │         │
       │                            ▼         │
       │                     ┌──────────┐    │
       │                     │ Voltar   │    │
       │                     │ ao início│    │
       │                     └──────────┘    │
       │                                      │
       │                                      ▼
       │                          ┌──────────────────┐
       │                          │ FINALIZAR VENDA  │
       │                          │ (tecla Enter/F5) │
       │                          └────────┬─────────┘
       │                                   │
       │                                   ▼
       │                          ┌──────────────────┐
       │                          │ Pagamento        │
       │                          │ Confirmado?      │
       │                          └────────┬─────────┘
       │                                   │
       │                                   ▼
       │                          ┌──────────────────┐
       │                          │ Debitar estoque  │
       │                          │ Criar registro   │
       │                          │ de venda         │
       │                          └────────┬─────────┘
       │                                   │
       │                                   ▼
       │                          ┌──────────────────┐
       │                          │ Carrinho limpo   │
       │                          │ Pronta nova vez  │
       │                          └──────────────────┘
```

---

## 7. Funcionalidades por Fase

### Fase 1 - Mínimo Viável
- [ ] Cadastro de produtos no banco
- [ ] Tela de caixa com painel dividido
- [ ] Busca por código de barras
- [ ] Busca por nome (dialog)
- [ ] Adicionar/remover itens do carrinho
- [ ] Finalizar venda (baixa estoque + registro)
- [ ] Interface PySide6 funcional

### Fase 2 - Expansões Futuras
- [ ] Relatórios para administrador
- [ ] Fechamento de caixa
- [ ] múltiplas formas de pagamento
- [ ] Controle de categorias
- [ ] Busca por período

---

## 8. Validações

1. **Estoque insuficiente:** Não permite adicionar ao carrinho
2. **Produto inativo:** Não aparece na busca
3. **Código duplicado:** Erro ao cadastrar
4. **Quantidade zero/negativa:** Ignorada

---

## 9. Notas de Implementação

- Produtos por peso: estoque em kg, quantidade em kg
- Produtos por unidade: estoque em unidades, quantidade inteira
- Ao confirmar venda: transação atômica (estoque + registro juntos)
- Interface responsiva com PySide6

---

## 10. Aprovação

Este documento serve como especificação base para o desenvolvimento. Qualquer mudança de escopo deve ser discutida antes da implementação.