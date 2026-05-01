import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

from PyQt5.QtWidgets import (
    QWidget, QTabWidget, QHBoxLayout, QVBoxLayout,
    QGroupBox, QPushButton, QLabel, QComboBox,
    QSpinBox, QDoubleSpinBox, QRadioButton, QButtonGroup,
)
from PyQt5.QtCore import Qt, pyqtSignal

import processing.at03_cores as at03


class BottomPanel(QWidget):

    request_potencia         = pyqtSignal(float)
    request_contraste        = pyqtSignal(int, int, int, int)
    request_bits             = pyqtSignal(int)
    request_equalizacao      = pyqtSignal()
    request_pseudocores      = pyqtSignal(str)
    request_gaussiano        = pyqtSignal(int, float)
    request_ordem            = pyqtSignal(str, int)
    request_laplaciano       = pyqtSignal()
    laplacian_display_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(175)
        self._build()
        self.set_enabled(False)

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._tabs = QTabWidget()
        self._tabs.addTab(self._tab_at01(), "AT 01 – Transformações de Intensidade")
        self._tabs.addTab(self._tab_at02(), "AT 02 – Histograma")
        self._tabs.addTab(self._tab_at03(), "AT 03 – Pseudocores")
        self._tabs.addTab(self._tab_at04(), "AT 04 – Suavização Gaussiana")
        self._tabs.addTab(self._tab_at05(), "AT 05 – Estatísticas de Ordem e Aguçamento")
        root.addWidget(self._tabs)

    # AT 01

    def _tab_at01(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(8, 4, 8, 4)
        h.setSpacing(8)
        h.addWidget(self._grp_potencia())
        h.addWidget(self._grp_contraste())
        h.addWidget(self._grp_bits())
        h.addStretch()
        return w

    def _grp_potencia(self) -> QGroupBox:
        gb = QGroupBox("Transformação de Potência  (s = r^γ,  c = 1)")
        h = QHBoxLayout(gb)
        h.setSpacing(8)

        h.addWidget(QLabel("γ:", objectName="lbl_param"))
        self._spin_gamma = QDoubleSpinBox()
        self._spin_gamma.setRange(0.01, 25.0)
        self._spin_gamma.setSingleStep(0.1)
        self._spin_gamma.setValue(1.0)
        self._spin_gamma.setDecimals(2)
        self._spin_gamma.setFixedWidth(70)
        h.addWidget(self._spin_gamma)

        btn = QPushButton("Aplicar")
        btn.clicked.connect(lambda: self.request_potencia.emit(self._spin_gamma.value()))
        h.addWidget(btn)
        return gb

    def _grp_contraste(self) -> QGroupBox:
        gb = QGroupBox("Alargamento de Contraste")
        h = QHBoxLayout(gb)
        h.setSpacing(6)

        self._c_spins = {}
        for name, default in [("r1", 70), ("s1", 0), ("r2", 200), ("s2", 255)]:
            h.addWidget(QLabel(f"{name}:", objectName="lbl_param"))
            sp = QSpinBox()
            sp.setRange(0, 255)
            sp.setValue(default)
            sp.setFixedWidth(50)
            h.addWidget(sp)
            self._c_spins[name] = sp

        btn = QPushButton("Aplicar")
        btn.clicked.connect(self._emit_contraste)
        h.addWidget(btn)
        return gb

    def _grp_bits(self) -> QGroupBox:
        gb = QGroupBox("Fatiamento por Plano de Bits")
        h = QHBoxLayout(gb)
        h.setSpacing(8)

        h.addWidget(QLabel("Plano:", objectName="lbl_param"))
        self._combo_plano = QComboBox()
        for i in range(7, -1, -1):
            suffix = "MSB" if i == 7 else "LSB" if i == 0 else f"2^{i}"
            self._combo_plano.addItem(f"{i}  ({suffix})", userData=i)
        h.addWidget(self._combo_plano)

        btn = QPushButton("Aplicar")
        btn.clicked.connect(
            lambda: self.request_bits.emit(self._combo_plano.currentData())
        )
        h.addWidget(btn)
        return gb

    def _emit_contraste(self):
        from PyQt5.QtWidgets import QMessageBox
        r1 = self._c_spins["r1"].value()
        s1 = self._c_spins["s1"].value()
        r2 = self._c_spins["r2"].value()
        s2 = self._c_spins["s2"].value()
        if r1 >= r2:
            QMessageBox.warning(self, "Parâmetros inválidos", "r1 deve ser menor que r2.")
            return
        self.request_contraste.emit(r1, s1, r2, s2)

    # AT 02

    def _tab_at02(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(8, 4, 8, 4)
        h.setSpacing(12)

        # botão
        btn = QPushButton("Equalizar Histograma")
        btn.clicked.connect(self.request_equalizacao.emit)
        btn.setFixedWidth(140)

        left = QVBoxLayout()
        left.addStretch()
        left.addWidget(btn)
        left.addStretch()
        h.addLayout(left)

        # histograma original
        self._fig_h_orig, self._ax_h_orig, canvas_orig = self._make_hist_canvas()
        col_orig = QVBoxLayout()
        col_orig.setSpacing(2)
        col_orig.addWidget(QLabel("Histograma – Original", objectName="lbl_param"))
        col_orig.addWidget(canvas_orig)
        h.addLayout(col_orig)

        # histograma equalizado
        self._fig_h_eq, self._ax_h_eq, canvas_eq = self._make_hist_canvas()
        col_eq = QVBoxLayout()
        col_eq.setSpacing(2)
        col_eq.addWidget(QLabel("Histograma – Equalizado", objectName="lbl_param"))
        col_eq.addWidget(canvas_eq)
        h.addLayout(col_eq)

        h.addStretch()
        return w

    @staticmethod
    def _make_hist_canvas():
        fig = Figure(figsize=(3.2, 1.2), facecolor="#252526")
        ax  = fig.add_subplot(111, facecolor="#1e1e1e")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor("#3e3e42")
        fig.tight_layout(pad=0.3)
        canvas = FigureCanvas(fig)
        canvas.setFixedSize(300, 110)
        return fig, ax, canvas

    def update_histograms(self, hist_orig: np.ndarray, hist_eq: np.ndarray):
        """Atualiza os dois histogramas com os dados da equalização."""
        for ax, fig, hist, color in [
            (self._ax_h_orig, self._fig_h_orig, hist_orig, "#4ec9b0"),
            (self._ax_h_eq,   self._fig_h_eq,   hist_eq,   "#569cd6"),
        ]:
            ax.clear()
            ax.bar(np.arange(256), hist, color=color, width=1.2, alpha=0.9)
            ax.set_xlim(0, 255)
            ax.set_facecolor("#1e1e1e")
            ax.tick_params(colors="#858585", labelsize=5)
            for sp in ax.spines.values():
                sp.set_edgecolor("#3e3e42")
            fig.tight_layout(pad=0.3)
            fig.canvas.draw_idle()

    # AT 03

    def _tab_at03(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(8, 4, 8, 4)
        h.setSpacing(10)

        gb = QGroupBox("Fatiamento por Intensidades – Pseudocores (Colormap)")
        row = QHBoxLayout(gb)
        row.setSpacing(10)

        row.addWidget(QLabel("Colormap:", objectName="lbl_param"))
        self._combo_cmap = QComboBox()
        for name in at03.COLORMAPS_DISPONIVEIS:
            self._combo_cmap.addItem(name)
        row.addWidget(self._combo_cmap)

        btn = QPushButton("Aplicar")
        btn.clicked.connect(
            lambda: self.request_pseudocores.emit(self._combo_cmap.currentText())
        )
        row.addWidget(btn)
        row.addStretch()

        h.addWidget(gb)
        h.addStretch()
        return w

    # AT 04

    def _tab_at04(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(8, 4, 8, 4)
        h.setSpacing(10)

        gb = QGroupBox("Filtro Gaussiano")
        row = QHBoxLayout(gb)
        row.setSpacing(10)

        row.addWidget(QLabel("Tamanho:", objectName="lbl_param"))
        self._combo_gsize = QComboBox()
        for k in range(3, 32, 2):
            self._combo_gsize.addItem(f"{k} × {k}", userData=k)
        self._combo_gsize.setCurrentIndex(1)   # 5×5
        row.addWidget(self._combo_gsize)

        row.addWidget(QLabel("σ:", objectName="lbl_param"))
        self._spin_sigma = QDoubleSpinBox()
        self._spin_sigma.setRange(0.1, 20.0)
        self._spin_sigma.setSingleStep(0.1)
        self._spin_sigma.setDecimals(2)
        self._spin_sigma.setValue(1.0)
        self._spin_sigma.setFixedWidth(70)
        row.addWidget(self._spin_sigma)

        btn = QPushButton("Aplicar")
        btn.clicked.connect(self._emit_gaussiano)
        row.addWidget(btn)
        row.addStretch()

        h.addWidget(gb)
        h.addStretch()
        return w

    def _emit_gaussiano(self):
        size  = self._combo_gsize.currentData()
        sigma = self._spin_sigma.value()
        self.request_gaussiano.emit(size, sigma)

    # AT 05

    def _tab_at05(self) -> QWidget:
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(8, 4, 8, 4)
        h.setSpacing(8)
        h.addWidget(self._grp_ordem())
        h.addWidget(self._grp_laplaciano())
        h.addStretch()
        return w

    def _grp_ordem(self) -> QGroupBox:
        gb = QGroupBox("Filtros de Estatísticas de Ordem")
        row = QHBoxLayout(gb)
        row.setSpacing(10)

        row.addWidget(QLabel("Filtro:", objectName="lbl_param"))
        self._combo_ordem = QComboBox()
        self._combo_ordem.addItem("Mediana", userData="mediana")
        self._combo_ordem.addItem("Máximo",  userData="maximo")
        self._combo_ordem.addItem("Mínimo",  userData="minimo")
        row.addWidget(self._combo_ordem)

        row.addWidget(QLabel("Janela:", objectName="lbl_param"))
        self._combo_osize = QComboBox()
        for k in range(3, 16, 2):
            self._combo_osize.addItem(f"{k} × {k}", userData=k)
        row.addWidget(self._combo_osize)

        btn = QPushButton("Aplicar")
        btn.clicked.connect(
            lambda: self.request_ordem.emit(
                self._combo_ordem.currentData(),
                self._combo_osize.currentData(),
            )
        )
        row.addWidget(btn)
        return gb

    def _grp_laplaciano(self) -> QGroupBox:
        gb = QGroupBox("Filtro Laplaciano  (máscara c/ centro negativo + diagonais)")
        h = QHBoxLayout(gb)
        h.setSpacing(12)

        # radio buttons: qual resultado exibir
        self._radio_group = QButtonGroup(self)
        self._radios = {}
        radio_layout = QVBoxLayout()
        radio_layout.setSpacing(2)
        for key, label in [
            ("sem_ajuste", "(a) Sem ajuste"),
            ("com_ajuste", "(b) Com ajuste"),
            ("agucado",    "(c) Aguçada"),
        ]:
            rb = QRadioButton(label)
            self._radio_group.addButton(rb)
            self._radios[key] = rb
            radio_layout.addWidget(rb)
        self._radios["agucado"].setChecked(True)
        self._radio_group.buttonClicked.connect(self._on_radio_changed)
        h.addLayout(radio_layout)

        btn = QPushButton("Aplicar")
        btn.clicked.connect(self.request_laplaciano.emit)
        h.addWidget(btn)
        return gb

    def _on_radio_changed(self):
        for key, rb in self._radios.items():
            if rb.isChecked():
                self.laplacian_display_changed.emit(key)
                break

    def selected_laplacian_key(self) -> str:
        for key, rb in self._radios.items():
            if rb.isChecked():
                return key
        return "agucado"

    def set_enabled(self, enabled: bool):
        self._tabs.setEnabled(enabled)