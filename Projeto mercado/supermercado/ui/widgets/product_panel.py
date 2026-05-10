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