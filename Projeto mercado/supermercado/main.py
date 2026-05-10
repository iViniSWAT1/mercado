import sys
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout,
                               QVBoxLayout, QLabel, QLineEdit, QPushButton,
                               QMessageBox, QSplitter)
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut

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

        self.produto_repo = ProdutoRepository()
        self.venda_repo = VendaRepository()

        self._setup_ui()
        self._setup_shortcuts()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        splitter = QSplitter()

        self.cart_panel = CartPanel()
        self.cart_panel.finalizar_venda.connect(self._finalizar_venda)
        self.cart_panel.remover_item.connect(self._remover_item)
        splitter.addWidget(self.cart_panel)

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

        right_layout.addStretch()

        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        main_layout = QHBoxLayout()
        main_layout.addWidget(splitter)
        central_widget.setLayout(main_layout)

    def _setup_shortcuts(self):
        shortcut = QShortcut(QKeySequence(Qt.Key_Return), self)
        shortcut.activated.connect(self._finalizar_venda)

        shortcut_f5 = QShortcut(QKeySequence("F5"), self)
        shortcut_f5.activated.connect(self._finalizar_venda)

    def _buscar_por_codigo(self):
        codigo = self.input_codigo.text().strip()
        if not codigo:
            return

        produto = self.produto_repo.buscar_por_codigo(codigo)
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
        venda = Venda(
            data_hora=datetime.now(),
            status="confirmada"
        )

        for item in itens:
            item_venda = ItemVenda(
                produto_id=item["produto_id"],
                quantidade=item["quantidade"],
                preco_unitario=item["preco_unitario"]
            )
            venda.itens.append(item_venda)

        self.venda_repo.criar_venda(venda)

        for item in itens:
            produto = self.produto_repo.buscar_por_codigo(item["codigo_barras"])
            if produto:
                novo_estoque = produto.quantidade_estoque - item["quantidade"]
                self.produto_repo.atualizar_estoque(produto.id, novo_estoque)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()