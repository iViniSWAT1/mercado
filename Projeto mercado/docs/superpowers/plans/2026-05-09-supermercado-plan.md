# Supermercado - Sistema de Caixa Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Criar sistema de caixa de supermercado com interface PySide6, banco SQLite e funcionalidades básicas de PDV.

**Architecture:** Projeto modular em Python com PySide6 para interface gráfica. Banco SQLite para persistência local. Separação clara entre database/, ui/ e domain logic.

**Tech Stack:** Python 3, PySide6, SQLite3

---

## File Structure

```
supermercado/
├── main.py                     # Entry point, app initialization
├── database/
│   ├── __init__.py
│   ├── connection.py           # SQLite connection singleton
│   ├── models.py               # Data classes (Produto, Venda, ItemVenda)
│   └── repositories.py         # CRUD operations
├── ui/
│   ├── __init__.py
│   ├── main_window.py          # Main window with layout
│   ├── widgets/
│   │   ├── __init__.py
│   │   ├── product_panel.py   # Right panel - current product
│   │   └── cart_panel.py       # Left panel - shopping cart
│   └── dialogs/
│       ├── __init__.py
│       └── product_search.py   # Product search dialog
├── requirements.txt
└── tests/
    ├── __init__.py
    ├── test_models.py
    ├── test_repositories.py
    └── test_integration.py
```

---

## Tasks

### Task 1: Setup Projeto e Dependências

**Files:**
- Create: `supermercado/requirements.txt`
- Create: `supermercado/main.py`

- [ ] **Step 1: Create requirements.txt**

```
PySide6>=6.6.0
```

- [ ] **Step 2: Create main.py com estrutura básica**

```python
import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Caixa - Supermercado")
        self.setGeometry(100, 100, 1024, 768)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()

        left_panel = QLabel("Carrinho (vazio)")
        right_panel = QLabel("Produto Atual")

        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 1)

        central_widget.setLayout(main_layout)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Commit**

```bash
cd supermercado
git init
git add requirements.txt main.py
git commit -m "feat: setup projeto supermercado com PySide6"
```

---

### Task 2: Database - Connection e Models

**Files:**
- Create: `supermercado/database/__init__.py`
- Create: `supermercado/database/connection.py`
- Create: `supermercado/database/models.py`

- [ ] **Step 1: Create database/__init__.py**

```python
from .connection import get_db, init_db
from .models import Produto, Venda, ItemVenda

__all__ = ["get_db", "init_db", "Produto", "Venda", "ItemVenda"]
```

- [ ] **Step 2: Create database/connection.py**

```python
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "supermercado.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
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
            categoria TEXT DEFAULT '',
            ativo INTEGER NOT NULL DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'confirmada'
        )
    """)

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
    conn.close()
```

- [ ] **Step 3: Create database/models.py**

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Produto:
    id: Optional[int] = None
    codigo_barras: str = ""
    nome: str = ""
    preco: float = 0.0
    tipo_venda: str = "unidade"
    quantidade_estoque: float = 0.0
    categoria: str = ""
    ativo: int = 1

    def em_estoque(self, quantidade: float) -> bool:
        return self.quantidade_estoque >= quantidade


@dataclass
class ItemVenda:
    id: Optional[int] = None
    venda_id: Optional[int] = None
    produto_id: int = 0
    quantidade: float = 0.0
    preco_unitario: float = 0.0
    subtotal: float = 0.0

    def calcular_subtotal(self):
        self.subtotal = self.quantidade * self.preco_unitario
        return self.subtotal


@dataclass
class Venda:
    id: Optional[int] = None
    data_hora: str = ""
    total: float = 0.0
    status: str = "confirmada"
    itens: list[ItemVenda] = None

    def __post_init__(self):
        if self.itens is None:
            self.itens = []

    def calcular_total(self):
        self.total = sum(item.subtotal for item in self.itens)
        return self.total
```

- [ ] **Step 4: Commit**

```bash
git add database/
git commit -m "feat: add database connection e models"
```

---

### Task 3: Database - Repositories (CRUD)

**Files:**
- Create: `supermercado/database/repositories.py`

- [ ] **Step 1: Create database/repositories.py**

```python
from .connection import get_db
from .models import Produto, Venda, ItemVenda


class ProdutoRepository:
    @staticmethod
    def buscar_por_codigo(codigo_barras: str) -> Produto | None:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM produtos WHERE codigo_barras = ? AND ativo = 1", (codigo_barras,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return Produto(**dict(row))
        return None

    @staticmethod
    def buscar_por_nome(termo: str) -> list[Produto]:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM produtos WHERE nome LIKE ? AND ativo = 1 ORDER BY nome",
            (f"%{termo}%",)
        )
        rows = cursor.fetchall()
        conn.close()
        return [Produto(**dict(row)) for row in rows]

    @staticmethod
    def listar_todos() -> list[Produto]:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM produtos WHERE ativo = 1 ORDER BY nome")
        rows = cursor.fetchall()
        conn.close()
        return [Produto(**dict(row)) for row in rows]

    @staticmethod
    def criar(produto: Produto) -> int:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO produtos (codigo_barras, nome, preco, tipo_venda, quantidade_estoque, categoria, ativo)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (produto.codigo_barras, produto.nome, produto.preco, produto.tipo_venda,
             produto.quantidade_estoque, produto.categoria, produto.ativo)
        )
        conn.commit()
        produto_id = cursor.lastrowid
        conn.close()
        return produto_id

    @staticmethod
    def atualizar_estoque(produto_id: int, quantidade: float):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE produtos SET quantidade_estoque = ? WHERE id = ?",
            (quantidade, produto_id)
        )
        conn.commit()
        conn.close()


class VendaRepository:
    @staticmethod
    def criar_venda(venda: Venda) -> int:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO vendas (data_hora, total, status) VALUES (?, ?, ?)",
            (venda.data_hora, venda.total, venda.status)
        )
        venda_id = cursor.lastrowid

        for item in venda.itens:
            cursor.execute(
                """INSERT INTO itens_venda (venda_id, produto_id, quantidade, preco_unitario, subtotal)
                   VALUES (?, ?, ?, ?, ?)""",
                (venda_id, item.produto_id, item.quantidade, item.preco_unitario, item.subtotal)
            )

        conn.commit()
        conn.close()
        return venda_id

    @staticmethod
    def listar_vendas_por_data(data: str) -> list[Venda]:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM vendas WHERE data_hora LIKE ? ORDER BY data_hora DESC",
            (f"{data}%",)
        )
        rows = cursor.fetchall()
        conn.close()

        vendas = []
        for row in rows:
            venda = Venda(**dict(row))
            venda.itens = VendaRepository._buscar_itens(venda.id)
            vendas.append(venda)
        return vendas

    @staticmethod
    def _buscar_itens(venda_id: int) -> list[ItemVenda]:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM itens_venda WHERE venda_id = ?", (venda_id,))
        rows = cursor.fetchall()
        conn.close()
        return [ItemVenda(**dict(row)) for row in rows]
```

- [ ] **Step 2: Commit**

```bash
git add database/repositories.py
git commit -m "feat: add repositories para Produto e Venda"
```

---

### Task 4: UI - Product Panel (Painel Direito)

**Files:**
- Create: `supermercado/ui/widgets/__init__.py`
- Create: `supermercado/ui/widgets/product_panel.py`

- [ ] **Step 1: Create ui/widgets/__init__.py**

```python
from .product_panel import ProductPanel
from .cart_panel import CartPanel

__all__ = ["ProductPanel", "CartPanel"]
```

- [ ] **Step 2: Create ui/widgets/product_panel.py**

```python
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QMessageBox)
from PySide6.QtCore import Signal


class ProductPanel(QWidget):
    produto_adicionado = Signal(dict)

    def __init__(self):
        super().__init__()
        self.produto_atual = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        titulo = QLabel("PRODUTO ATUAL")
        titulo.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(titulo)

        self.lbl_codigo = QLabel("Código: -")
        self.lbl_nome = QLabel("Nome: -")
        self.lbl_preco = QLabel("Preço: R$ 0,00")
        self.lbl_tipo = QLabel("Tipo: -")
        self.lbl_estoque = QLabel("Estoque: -")

        for lbl in [self.lbl_codigo, self.lbl_nome, self.lbl_preco, self.lbl_tipo, self.lbl_estoque]:
            lbl.setStyleSheet("font-size: 12px;")
            layout.addWidget(lbl)

        layout.addSpacing(10)

        form_layout = QHBoxLayout()
        form_layout.addWidget(QLabel("Qtd:"))
        self.input_qtd = QLineEdit()
        self.input_qtd.setText("1")
        self.input_qtd.setFixedWidth(80)
        form_layout.addWidget(self.input_qtd)
        layout.addLayout(form_layout)

        self.btn_adicionar = QPushButton("ADICIONAR AO CARRINHO")
        self.btn_adicionar.setEnabled(False)
        self.btn_adicionar.clicked.connect(self._adicionar_ao_carrinho)
        layout.addWidget(self.btn_adicionar)

        layout.addStretch()
        self.setLayout(layout)

    def set_produto(self, produto):
        self.produto_atual = produto
        self.lbl_codigo.setText(f"Código: {produto.codigo_barras}")
        self.lbl_nome.setText(f"Nome: {produto.nome}")
        self.lbl_preco.setText(f"Preço: R$ {produto.preco:.2f}")
        self.lbl_tipo.setText(f"Tipo: {produto.tipo_venda}")

        tipo_texto = "kg" if produto.tipo_venda == "peso" else "unidades"
        self.lbl_estoque.setText(f"Estoque: {produto.quantidade_estoque} {tipo_texto}")
        self.btn_adicionar.setEnabled(True)

    def limpar(self):
        self.produto_atual = None
        self.lbl_codigo.setText("Código: -")
        self.lbl_nome.setText("Nome: -")
        self.lbl_preco.setText("Preço: R$ 0,00")
        self.lbl_tipo.setText("Tipo: -")
        self.lbl_estoque.setText("Estoque: -")
        self.btn_adicionar.setEnabled(False)
        self.input_qtd.setText("1")

    def _adicionar_ao_carrinho(self):
        if not self.produto_atual:
            return

        try:
            quantidade = float(self.input_qtd.text())
        except ValueError:
            QMessageBox.warning(self, "Erro", "Quantidade inválida")
            return

        if quantidade <= 0:
            QMessageBox.warning(self, "Erro", "Quantidade deve ser maior que zero")
            return

        if not self.produto_atual.em_estoque(quantidade):
            tipo_texto = "kg" if self.produto_atual.tipo_venda == "peso" else "unidades"
            QMessageBox.warning(
                self, "Erro",
                f"Estoque insuficiente!\nDisponível: {self.produto_atual.quantidade_estoque} {tipo_texto}"
            )
            return

        item = {
            "produto_id": self.produto_atual.id,
            "codigo_barras": self.produto_atual.codigo_barras,
            "nome": self.produto_atual.nome,
            "quantidade": quantidade,
            "preco_unitario": self.produto_atual.preco,
            "tipo_venda": self.produto_atual.tipo_venda,
            "subtotal": quantidade * self.produto_atual.preco
        }

        self.produto_adicionado.emit(item)
        self.limpar()
```

- [ ] **Step 3: Commit**

```bash
git add ui/widgets/
git commit -m "feat: add ProductPanel widget"
```

---

### Task 5: UI - Cart Panel (Painel Esquerdo)

**Files:**
- Create: `supermercado/ui/widgets/cart_panel.py`

- [ ] **Step 1: Create ui/widgets/cart_panel.py**

```python
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
                               QTableWidgetItem, QPushButton, QLabel, QHeaderView)
from PySide6.QtCore import Signal


class CartPanel(QWidget):
    remover_item = Signal(int)
    finalizar_venda = Signal()

    def __init__(self):
        super().__init__()
        self.itens = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)

        titulo = QLabel("CARRINHO")
        titulo.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(titulo)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(5)
        self.tabela.setHorizontalHeaderLabels(["Código", "Nome", "Qtd", "Preço", "Subtotal"])
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.tabela)

        self.lbl_total = QLabel("TOTAL: R$ 0,00")
        self.lbl_total.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(self.lbl_total)

        self.btn_remover = QPushButton("REMOVER SELECIONADO")
        self.btn_remover.clicked.connect(self._on_remover)
        layout.addWidget(self.btn_remover)

        self.btn_finalizar = QPushButton("FINALIZAR VENDA (Enter)")
        self.btn_finalizar.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        self.btn_finalizar.clicked.connect(self._on_finalizar)
        layout.addWidget(self.btn_finalizar)

        self.setLayout(layout)

    def adicionar_item(self, item):
        self.itens.append(item)
        self._atualizar_tabela()
        self._atualizar_total()

    def remover_item_por_index(self, index):
        if 0 <= index < len(self.itens):
            self.itens.pop(index)
            self._atualizar_tabela()
            self._atualizar_total()

    def _atualizar_tabela(self):
        self.tabela.setRowCount(len(self.itens))
        for i, item in enumerate(self.itens):
            self.tabela.setItem(i, 0, QTableWidgetItem(item["codigo_barras"]))
            self.tabela.setItem(i, 1, QTableWidgetItem(item["nome"]))

            tipo_sigla = "kg" if item["tipo_venda"] == "peso" else "un"
            qtd_txt = f"{item['quantidade']:.3f} {tipo_sigla}" if item["tipo_venda"] == "peso" else f"{int(item['quantidade'])}"
            self.tabela.setItem(i, 2, QTableWidgetItem(qtd_txt))

            self.tabela.setItem(i, 3, QTableWidgetItem(f"R$ {item['preco_unitario']:.2f}"))
            self.tabela.setItem(i, 4, QTableWidgetItem(f"R$ {item['subtotal']:.2f}"))

    def _atualizar_total(self):
        total = sum(item["subtotal"] for item in self.itens)
        self.lbl_total.setText(f"TOTAL: R$ {total:.2f}")

    def _on_remover(self):
        row = self.tabela.currentRow()
        if row >= 0:
            self.remover_item.emit(row)

    def _on_finalizar(self):
        if self.itens:
            self.finalizar_venda.emit()

    def limpar(self):
        self.itens = []
        self._atualizar_tabela()
        self._atualizar_total()

    def get_total(self) -> float:
        return sum(item["subtotal"] for item in self.itens)

    def get_itens(self) -> list:
        return self.itens.copy()
```

- [ ] **Step 2: Commit**

```bash
git add ui/widgets/cart_panel.py
git commit -m "feat: add CartPanel widget"
```

---

### Task 6: UI - Product Search Dialog

**Files:**
- Create: `supermercado/ui/dialogs/__init__.py`
- Create: `supermercado/ui/dialogs/product_search.py`

- [ ] **Step 1: Create ui/dialogs/__init__.py**

```python
from .product_search import ProductSearchDialog

__all__ = ["ProductSearchDialog"]
```

- [ ] **Step 2: Create ui/dialogs/product_search.py**

```python
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QTableWidget,
                               QTableWidgetItem, QHeaderView)
from database.repositories import ProdutoRepository


class ProductSearchDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.produto_selecionado = None
        self._setup_ui()

    def _setup_ui(self):
        self.setWindowTitle("Buscar Produto")
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout()

        titulo = QLabel("Buscar Produto por Nome")
        titulo.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(titulo)

        search_layout = QHBoxLayout()
        self.input_busca = QLineEdit()
        self.input_busca.setPlaceholderText("Digite o nome do produto...")
        self.input_busca.textChanged.connect(self._buscar)
        search_layout.addWidget(self.input_busca)

        btn_buscar = QPushButton("Buscar")
        btn_buscar.clicked.connect(self._buscar)
        search_layout.addWidget(btn_buscar)

        layout.addLayout(search_layout)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(3)
        self.tabela.setHorizontalHeaderLabels(["Código", "Nome", "Preço"])
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tabela.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabela.doubleClicked.connect(self._selecionar)
        layout.addWidget(self.tabela)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_selecionar = QPushButton("Selecionar")
        btn_selecionar.clicked.connect(self._selecionar)
        btn_layout.addWidget(btn_selecionar)

        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancelar)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def _buscar(self):
        termo = self.input_busca.text()
        if len(termo) < 1:
            self.tabela.setRowCount(0)
            return

        produtos = ProdutoRepository.buscar_por_nome(termo)
        self.tabela.setRowCount(len(produtos))

        for i, prod in enumerate(produtos):
            self.tabela.setItem(i, 0, QTableWidgetItem(prod.codigo_barras))
            self.tabela.setItem(i, 1, QTableWidgetItem(prod.nome))
            self.tabela.setItem(i, 2, QTableWidgetItem(f"R$ {prod.preco:.2f}"))

    def _selecionar(self):
        row = self.tabela.currentRow()
        if row >= 0:
            codigo = self.tabela.item(row, 0).text()
            self.produto_selecionado = ProdutoRepository.buscar_por_codigo(codigo)
            self.accept()
```

- [ ] **Step 3: Commit**

```bash
git add ui/dialogs/
git commit -m "feat: add ProductSearchDialog"
```

---

### Task 7: UI - Main Window (Integrar tudo)

**Files:**
- Modify: `supermercado/main.py`

- [ ] **Step 1: Update main.py**

```python
import sys
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout,
                               QVBoxLayout, QLabel, QLineEdit, QPushButton,
                               QMessageBox, QShortcut)
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence

from database import init_db
from database.models import Venda, ItemVenda
from database.repositories import ProdutoRepository, VendaRepository
from ui.widgets import ProductPanel, CartPanel
from ui.dialogs import ProductSearchDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Caixa - Supermercado")
        self.setGeometry(100, 100, 1024, 768)

        init_db()

        self._setup_ui()
        self._setup_shortcuts()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()

        self.cart_panel = CartPanel()
        self.cart_panel.finalizar_venda.connect(self._finalizar_venda)
        self.cart_panel.remover_item.connect(self._remover_item)
        main_layout.addWidget(self.cart_panel, 1)

        right_widget = QWidget()
        right_layout = QVBoxLayout()

        search_layout = QHBoxLayout()
        self.input_codigo = QLineEdit()
        self.input_codigo.setPlaceholderText("Código de barras ou digite para buscar...")
        self.input_codigo.returnPressed.connect(self._buscar_por_codigo)
        search_layout.addWidget(self.input_codigo)

        btn_busca = QPushButton("Buscar")
        btn_busca.clicked.connect(self._abrir_busca)
        search_layout.addWidget(btn_busca)

        right_layout.addLayout(search_layout)

        self.product_panel = ProductPanel()
        self.product_panel.produto_adicionado.connect(self._on_produto_adicionado)
        right_layout.addWidget(self.product_panel)

        right_widget.setLayout(right_layout)
        main_layout.addWidget(right_widget, 1)

        central_widget.setLayout(main_layout)

    def _setup_shortcuts(self):
        shortcut = QShortcut(QKeySequence(Qt.Key_Return), self)
        shortcut.activated.connect(self._finalizar_venda)

        shortcut_busca = QShortcut(QKeySequence("F5"), self)
        shortcut_busca.activated.connect(self._finalizar_venda)

    def _buscar_por_codigo(self):
        codigo = self.input_codigo.text().strip()
        if not codigo:
            return

        produto = ProdutoRepository.buscar_por_codigo(codigo)
        if produto:
            self.product_panel.set_produto(produto)
            self.input_codigo.clear()
        else:
            QMessageBox.warning(self, "Não encontrado", f"Produto com código '{codigo}' não encontrado")

    def _abrir_busca(self):
        dialog = ProductSearchDialog(self)
        if dialog.exec():
            produto = dialog.produto_selecionado
            if produto:
                self.product_panel.set_produto(produto)
                self.input_codigo.clear()

    def _on_produto_adicionado(self, item):
        self.cart_panel.adicionar_item(item)

    def _remover_item(self, index):
        self.cart_panel.remover_item_por_index(index)

    def _finalizar_venda(self):
        itens = self.cart_panel.get_itens()
        if not itens:
            QMessageBox.information(self, "Carrinho Vazio", "Adicione produtos antes de finalizar.")
            return

        reply = QMessageBox.question(
            self, "Confirmar Venda",
            "Confirmar que o pagamento foi recebido?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self._processar_venda(itens)
                self.cart_panel.limpar()
                self.product_panel.limpar()
                QMessageBox.information(self, "Sucesso", "Venda registrada com sucesso!")
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao processar venda: {str(e)}")

    def _processar_venda(self, itens):
        total = sum(item["subtotal"] for item in itens)

        venda = Venda(
            data_hora=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            total=total,
            status="confirmada"
        )

        for item in itens:
            item_venda = ItemVenda(
                produto_id=item["produto_id"],
                quantidade=item["quantidade"],
                preco_unitario=item["preco_unitario"],
                subtotal=item["subtotal"]
            )
            item_venda.calcular_subtotal()
            venda.itens.append(item_venda)

        VendaRepository.criar_venda(venda)

        for item in itens:
            produto = ProdutoRepository.buscar_por_codigo(item["codigo_barras"])
            if produto:
                novo_estoque = produto.quantidade_estoque - item["quantidade"]
                ProdutoRepository.atualizar_estoque(produto.id, novo_estoque)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Commit**

```bash
git add main.py
git commit -m "feat: integrate all components in MainWindow"
```

---

### Task 8: Script de Seed - Dados de Exemplo

**Files:**
- Create: `supermercado/seed.py`

- [ ] **Step 1: Create seed.py**

```python
from database import init_db
from database.models import Produto
from database.repositories import ProdutoRepository


def seed():
    init_db()

    produtos = [
        Produto(codigo_barras="7891000100101", nome="Arroz Branco 5kg", preco=28.90, tipo_venda="unidade", quantidade_estoque=100),
        Produto(codigo_barras="7891000100200", nome="Feijão Carioca 1kg", preco=12.50, tipo_venda="unidade", quantidade_estoque=150),
        Produto(codigo_barras="7891000100309", nome="Macarrão Espaguete 500g", preco=4.90, tipo_venda="unidade", quantidade_estoque=200),
        Produto(codigo_barras="7891000100408", nome="Óleo de Soja 900ml", preco=8.70, tipo_venda="unidade", quantidade_estoque=80),
        Produto(codigo_barras="7891000100507", nome="Açúcar Cristal 1kg", preco=6.50, tipo_venda="unidade", quantidade_estoque=120),
        Produto(codigo_barras="7891000100606", nome="Café Torrado 500g", preco=19.90, tipo_venda="unidade", quantidade_estoque=90),
        Produto(codigo_barras="7891000100705", nome="Picanha Bovina", preco=49.90, tipo_venda="peso", quantidade_estoque=50),
        Produto(codigo_barras="7891000100804", nome="Filé de Frango", preco=24.90, tipo_venda="peso", quantidade_estoque=60),
        Produto(codigo_barras="7891000100903", nome="Queijo Minas Frescal", preco=45.90, tipo_venda="peso", quantidade_estoque=25),
        Produto(codigo_barras="7891000101009", nome="Presunto Coentro", preco=38.90, tipo_venda="peso", quantidade_estoque=30),
        Produto(codigo_barras="7891000101108", nome="Leite Integral 1L", preco=5.90, tipo_venda="unidade", quantidade_estoque=200),
        Produto(codigo_barras="7891000101207", nome="Manteiga com Sal 200g", preco=12.90, tipo_venda="unidade", quantidade_estoque=100),
        Produto(codigo_barras="7891000101306", nome="Pão de Forma", preco=8.90, tipo_venda="unidade", quantidade_estoque=50),
        Produto(codigo_barras="7891000101405", nome="Sabonete Dove 100g", preco=6.90, tipo_venda="unidade", quantidade_estoque=150),
        Produto(codigo_barras="7891000101504", nome="Detergente 500ml", preco=4.50, tipo_venda="unidade", quantidade_estoque=100),
    ]

    for prod in produtos:
        try:
            ProdutoRepository.criar(prod)
            print(f"✓ Criado: {prod.nome}")
        except Exception as e:
            print(f"✗ Erro ao criar {prod.nome}: {e}")

    print("\nSeed completo!")


if __name__ == "__main__":
    seed()
```

- [ ] **Step 2: Commit**

```bash
git add seed.py
git commit -m "feat: add seed script com produtos de exemplo"
```

---

### Task 9: Testes Básicos

**Files:**
- Create: `supermercado/tests/__init__.py`
- Create: `supermercado/tests/test_models.py`
- Create: `supermercado/tests/test_repositories.py`

- [ ] **Step 1: Create tests/__init__.py**

```python
```

- [ ] **Step 2: Create tests/test_models.py**

```python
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


def test_item_venda_calcular_subtotal():
    item = ItemVenda(produto_id=1, quantidade=3, preco_unitario=10.0)
    assert item.calcular_subtotal() == 30.0
    assert item.subtotal == 30.0


def test_venda_calcular_total():
    item1 = ItemVenda(produto_id=1, quantidade=2, preco_unitario=10.0, subtotal=20.0)
    item2 = ItemVenda(produto_id=2, quantidade=1, preco_unitario=15.0, subtotal=15.0)
    venda = Venda(total=0.0, itens=[item1, item2])
    assert venda.calcular_total() == 35.0
    assert venda.total == 35.0
```

- [ ] **Step 3: Create tests/test_repositories.py**

```python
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
```

- [ ] **Step 4: Commit**

```bash
git add tests/
git commit -m "test: add basic unit tests"
```

---

## Self-Review Checklist

- [x] Spec coverage: todos os requisitos do design têm task correspondente
- [x] Placeholder scan: sem TBD, TODO ou placeholders
- [x] Type consistency: modelos e repositories consistente entre si
- [x] Commits atômicos por task

---

## Resumo das Tasks

| Task | Descrição |
|------|-----------|
| 1 | Setup projeto e dependências (requirements.txt, main.py vazio) |
| 2 | Database connection e models |
| 3 | Repositories (CRUD) |
| 4 | UI - ProductPanel |
| 5 | UI - CartPanel |
| 6 | UI - ProductSearchDialog |
| 7 | MainWindow (integração de tudo) |
| 8 | Seed script com dados de exemplo |
| 9 | Testes unitários |

---

**Plan complete and saved to `docs/superpowers/plans/2026-05-09-supermercado-plan.md`.**

---

**Opções de execução:**

**1. Subagent-Driven (recomendado)** - Dispatch subagent por task, review entre tasks

**2. Execução Inline** - Executar tasks diretamente nesta sessão

Qual abordagem prefere?