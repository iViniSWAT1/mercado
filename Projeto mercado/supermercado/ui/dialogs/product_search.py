from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QTableWidget,
                               QTableWidgetItem, QHeaderView)
from database.repositories import ProdutoRepository


class ProductSearchDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.produto_selecionado = None
        self.repo = ProdutoRepository()
        self._setup_ui()
        self._buscar()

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
            produtos = self.repo.listar_todos()
        else:
            produtos = self.repo.buscar_por_nome(termo)
        self.tabela.setRowCount(len(produtos))

        for i, prod in enumerate(produtos):
            self.tabela.setItem(i, 0, QTableWidgetItem(prod.codigo_barras))
            self.tabela.setItem(i, 1, QTableWidgetItem(prod.nome))
            self.tabela.setItem(i, 2, QTableWidgetItem(f"R$ {prod.preco:.2f}"))

    def _selecionar(self):
        row = self.tabela.currentRow()
        if row >= 0:
            codigo = self.tabela.item(row, 0).text()
            self.produto_selecionado = self.repo.buscar_por_codigo(codigo)
            self.accept()