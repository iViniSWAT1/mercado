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
            if item["tipo_venda"] == "peso":
                qtd_txt = f"{item['quantidade']:.3f} {tipo_sigla}"
            else:
                qtd_txt = f"{int(item['quantidade'])}"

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