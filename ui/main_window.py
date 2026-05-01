import os
import numpy as np
from PIL import Image

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QScrollArea, QSizePolicy,
    QFileDialog, QMessageBox, QStatusBar, QApplication, QPushButton,
)
from PyQt5.QtGui  import QPixmap, QImage
from PyQt5.QtCore import Qt

from ui.style         import STYLESHEET
from ui.library_panel import LibraryPanel
from ui.bottom_panel  import BottomPanel

import processing.at01_intensidade as at01
import processing.at02_histograma  as at02
import processing.at03_cores       as at03
import processing.at04_suavizacao  as at04
import processing.at05_agucamento  as at05

def _pil_to_qpixmap(img: Image.Image) -> QPixmap:
    rgb  = img.convert("RGB")
    data = rgb.tobytes("raw", "RGB")
    qi   = QImage(data, rgb.width, rgb.height, rgb.width * 3, QImage.Format_RGB888)
    return QPixmap.fromImage(qi)


def _hdiv() -> QFrame:
    f = QFrame(objectName="divider")
    f.setFrameShape(QFrame.HLine)
    f.setFixedHeight(1)
    return f


def _vdiv() -> QFrame:
    f = QFrame(objectName="divider")
    f.setFrameShape(QFrame.VLine)
    f.setFixedWidth(1)
    return f

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ImageLab – Processamento de Imagens")
        self.setMinimumSize(1100, 680)
        self.resize(1400, 800)
        self.setStyleSheet(STYLESHEET)

        self._original_pil: Image.Image | None = None
        self._result_pil:   Image.Image | None = None
        self._filepath = ""
        self._laplacian_results: dict = {}

        imgs_root = os.path.normpath(
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "imgs")
        )

        self._build_ui(imgs_root)
        self._connect_signals()
        self._center()

    def _build_ui(self, imgs_root: str):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._make_header())
        root.addWidget(_hdiv())

        # corpo: biblioteca + painéis de imagem
        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self._library = LibraryPanel(imgs_root)
        body.addWidget(self._library)
        body.addWidget(_vdiv())
        body.addLayout(self._make_canvas(), stretch=1)

        root.addLayout(body, stretch=1)
        root.addWidget(_hdiv())

        # painel de atividades (embaixo)
        self._bottom = BottomPanel()
        root.addWidget(self._bottom)

        self._statusbar = QStatusBar()
        self.setStatusBar(self._statusbar)
        self._status("Selecione uma imagem na biblioteca.")

    def _make_header(self) -> QWidget:
        w = QWidget(objectName="header")
        w.setFixedHeight(44)
        h = QHBoxLayout(w)
        h.setContentsMargins(14, 0, 14, 0)
        h.setSpacing(12)

        h.addWidget(QLabel("ImageLab", objectName="app_title"))
        h.addWidget(QLabel("Processamento de Imagens", objectName="app_sub"))
        h.addStretch()

        for label, slot, tip in [
            ("Salvar",   self._salvar,   "Salvar imagem atual"),
            ("Zerar",    self._zerar,    "Zerar todos os pixels"),
            ("Original", self._restaurar,"Restaurar imagem original"),
        ]:
            btn = QPushButton(label, objectName="btn_flat")
            btn.setToolTip(tip)
            btn.clicked.connect(slot)
            h.addWidget(btn)
            self.__dict__[f"_hbtn_{label}"] = btn

        return w

    def _make_canvas(self) -> QHBoxLayout:
        """Dois painéis de imagem lado a lado: Original | Resultado."""
        h = QHBoxLayout()
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        self._lbl_orig,   panel_orig   = self._image_panel("ORIGINAL")
        self._lbl_result, panel_result = self._image_panel("RESULTADO")

        h.addWidget(panel_orig,   stretch=1)
        h.addWidget(_vdiv())
        h.addWidget(panel_result, stretch=1)
        return h

    @staticmethod
    def _image_panel(title: str) -> tuple[QLabel, QWidget]:
        """Retorna (img_label, container_widget)."""
        panel = QWidget()
        v = QVBoxLayout(panel)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        title_lbl = QLabel(title, objectName="panel_title")
        v.addWidget(title_lbl)

        scroll = QScrollArea(objectName="img_scroll")
        scroll.setAlignment(Qt.AlignCenter)
        scroll.setWidgetResizable(False)

        img_lbl = QLabel(objectName="img_label")
        img_lbl.setAlignment(Qt.AlignCenter)
        img_lbl.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        img_lbl.setText("—")
        scroll.setWidget(img_lbl)

        v.addWidget(scroll, stretch=1)
        panel._scroll = scroll   # keep reference
        return img_lbl, panel

    def _connect_signals(self):
        self._library.image_selected.connect(self._load_image)

        bp = self._bottom
        bp.request_potencia.connect(self._ap_potencia)
        bp.request_contraste.connect(self._ap_contraste)
        bp.request_bits.connect(self._ap_bits)
        bp.request_equalizacao.connect(self._ap_equalizacao)
        bp.request_pseudocores.connect(self._ap_pseudocores)
        bp.request_gaussiano.connect(self._ap_gaussiano)
        bp.request_ordem.connect(self._ap_ordem)
        bp.request_laplaciano.connect(self._ap_laplaciano)
        bp.laplacian_display_changed.connect(self._trocar_resultado_laplaciano)

    def _render_panel(self, lbl: QLabel, img: Image.Image | None):
        if img is None:
            lbl.setText("—")
            lbl.setPixmap(QPixmap())
            return
        scroll = lbl.parent()
        # navega até o QScrollArea
        for candidate in lbl.parent().children():
            pass
        vp = lbl.parent().parent()
        # pega o viewport do scroll area que contém o label
        px = _pil_to_qpixmap(img)
        # encontra o scroll area
        sa = None
        p = lbl.parent()
        while p:
            if isinstance(p, QScrollArea):
                sa = p
                break
            p = p.parent()
        if sa is None:
            # fallback: usa parent direto
            w, h = 600, 400
        else:
            vp2 = sa.viewport()
            w, h = vp2.width() - 2, vp2.height() - 2

        scaled = px.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        lbl.setPixmap(scaled)
        lbl.resize(scaled.size())

    def _render_both(self):
        self._render_panel(self._lbl_orig,   self._original_pil)
        self._render_panel(self._lbl_result, self._result_pil)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render_both()

    def _load_image(self, path: str):
        try:
            img = Image.open(path).convert("RGB")
            self._original_pil = img.copy()
            self._result_pil   = None
            self._filepath     = path
            self._laplacian_results = {}
            self._render_both()
            self._bottom.set_enabled(True)
            self._status(f"Carregada: {os.path.basename(path)}  "
                         f"({img.width}×{img.height})")
        except Exception as exc:
            QMessageBox.critical(self, "Erro", str(exc))

    def _salvar(self):
        img = self._result_pil or self._original_pil
        if not img:
            return
        base = os.path.splitext(os.path.basename(self._filepath))[0] if self._filepath else "imagem"
        path, _ = QFileDialog.getSaveFileName(
            self, "Salvar Imagem", f"{base}_editada.png",
            "PNG (*.png);;JPEG (*.jpg);;BMP (*.bmp);;TIFF (*.tiff)"
        )
        if not path:
            return
        try:
            if path.lower().endswith((".jpg", ".jpeg")) and img.mode != "RGB":
                img = img.convert("RGB")
            img.save(path)
            self._status(f"Salvo: {os.path.basename(path)}")
        except Exception as exc:
            QMessageBox.critical(self, "Erro", str(exc))

    def _zerar(self):
        if not self._original_pil:
            return
        arr = np.zeros((self._original_pil.height, self._original_pil.width, 3), np.uint8)
        self._result_pil = Image.fromarray(arr, "RGB")
        self._render_both()
        self._status("Pixels zerados.")

    def _restaurar(self):
        if not self._original_pil:
            return
        self._result_pil = None
        self._render_both()
        self._status("Imagem original restaurada.")

    def _set_result(self, img: Image.Image, msg: str):
        self._result_pil = img
        self._render_both()
        self._status(msg)

    def _status(self, msg: str):
        self._statusbar.showMessage(f"  {msg}")

    def _center(self):
        s = QApplication.primaryScreen().availableGeometry()
        self.move((s.width() - self.width()) // 2, (s.height() - self.height()) // 2)

    # AT 01

    def _ap_potencia(self, gamma: float):
        if not self._original_pil:
            return
        self._set_result(
            at01.transformacao_potencia(self._original_pil, gamma),
            f"Transformação de Potência  γ = {gamma:.2f}",
        )

    def _ap_contraste(self, r1, s1, r2, s2):
        if not self._original_pil:
            return
        self._set_result(
            at01.alargamento_contraste(self._original_pil, r1, s1, r2, s2),
            f"Alargamento de Contraste  ({r1},{s1}) → ({r2},{s2})",
        )

    def _ap_bits(self, plano: int):
        if not self._original_pil:
            return
        suffix = "MSB" if plano == 7 else "LSB" if plano == 0 else f"2^{plano}"
        self._set_result(
            at01.fatiamento_plano_bits(self._original_pil, plano),
            f"Plano de Bits {plano} ({suffix})",
        )

    # AT 02

    def _ap_equalizacao(self):
        if not self._original_pil:
            return
        img_eq, hist_in, hist_out = at02.equalizar_histograma(self._original_pil)
        self._set_result(img_eq, "Equalização de Histograma aplicada.")
        self._bottom.update_histograms(hist_in, hist_out)

    # AT 03

    def _ap_pseudocores(self, colormap: str):
        if not self._original_pil:
            return
        self._set_result(
            at03.fatiamento_colormap(self._original_pil, colormap),
            f"Pseudocores – colormap: {colormap}",
        )

    # AT 04

    def _ap_gaussiano(self, size: int, sigma: float):
        if not self._original_pil:
            return
        self._status(f"Aplicando filtro Gaussiano {size}×{size}, σ={sigma:.2f}…")
        QApplication.processEvents()
        img_filt, _ = at04.aplicar_filtro_gaussiano(self._original_pil, size, sigma)
        self._set_result(img_filt, f"Gaussiano {size}×{size}  σ = {sigma:.2f}")

    # AT 05

    def _ap_ordem(self, tipo: str, size: int):
        if not self._original_pil:
            return
        nomes = {"maximo": "Máximo", "minimo": "Mínimo", "mediana": "Mediana"}
        self._status(f"Aplicando filtro de {nomes[tipo]} {size}×{size}…")
        QApplication.processEvents()
        fn = {
            "maximo":  at05.filtro_maximo,
            "minimo":  at05.filtro_minimo,
            "mediana": at05.filtro_mediana,
        }[tipo]
        self._set_result(fn(self._original_pil, size),
                         f"Filtro de {nomes[tipo]}  {size}×{size}")

    def _ap_laplaciano(self):
        if not self._original_pil:
            return
        self._status("Aplicando Laplaciano…")
        QApplication.processEvents()
        self._laplacian_results = at05.aplicar_laplaciano(self._original_pil)
        key = self._bottom.selected_laplacian_key()
        self._set_result(self._laplacian_results[key],
                         f"Laplaciano – {key.replace('_', ' ')}")

    def _trocar_resultado_laplaciano(self, key: str):
        if not self._laplacian_results:
            return
        self._set_result(self._laplacian_results[key],
                         f"Laplaciano – {key.replace('_', ' ')}")