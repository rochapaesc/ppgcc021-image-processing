import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QFrame, QTreeWidget, QTreeWidgetItem, QFileDialog,
)
from PyQt5.QtGui  import QPixmap, QImage, QIcon, QColor
from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PIL import Image


IMG_EXTS = {".tif", ".tiff", ".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif"}


def _make_thumbnail(path: str, size: int = 36) -> QIcon:
    try:
        img = Image.open(path).convert("RGB")
        img.thumbnail((size, size), Image.LANCZOS)
        data = img.tobytes("raw", "RGB")
        qi = QImage(data, img.width, img.height, img.width * 3, QImage.Format_RGB888)
        return QIcon(QPixmap.fromImage(qi))
    except Exception:
        return QIcon()


class LibraryPanel(QWidget):
    image_selected = pyqtSignal(str)

    def __init__(self, imgs_root: str, parent=None):
        super().__init__(parent, objectName="library_panel")
        self._imgs_root = imgs_root
        self.setFixedWidth(240)
        self._build()
        self.refresh()

    def _build(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        v.addWidget(QLabel("BIBLIOTECA", objectName="library_header"))

        self._tree = QTreeWidget(objectName="library_tree")
        self._tree.setHeaderHidden(True)
        self._tree.setIconSize(QSize(34, 34))
        self._tree.setIndentation(14)
        self._tree.setAnimated(True)
        self._tree.itemClicked.connect(self._on_item_clicked)
        v.addWidget(self._tree, stretch=1)

        div = QFrame(objectName="divider")
        div.setFrameShape(QFrame.HLine)
        div.setFixedHeight(1)
        v.addWidget(div)

        btn = QPushButton("+ Procurar no disco…", objectName="btn_flat")
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(self._browse)
        wrap = QHBoxLayout()
        wrap.setContentsMargins(8, 6, 8, 6)
        wrap.addWidget(btn)
        v.addLayout(wrap)

    def refresh(self):
        self._tree.clear()

        if not os.path.isdir(self._imgs_root):
            item = QTreeWidgetItem(self._tree, ["imgs/ não encontrada"])
            item.setForeground(0, QColor("#f44747"))
            return

        for act_dir in sorted(os.listdir(self._imgs_root)):
            act_path = os.path.join(self._imgs_root, act_dir)
            if not os.path.isdir(act_path):
                continue

            images = sorted([
                f for f in os.listdir(act_path)
                if os.path.splitext(f)[1].lower() in IMG_EXTS
            ])
            if not images:
                continue

            label = (act_dir
                     .replace("Atividade Pratica ", "AP ")
                     .replace("Atividade Prática ", "AP "))
            parent = QTreeWidgetItem(self._tree, [label])
            parent.setForeground(0, QColor("#858585"))
            parent.setExpanded(True)
            f = parent.font(0)
            f.setBold(True)
            parent.setFont(0, f)

            for fname in images:
                fpath = os.path.join(act_path, fname)
                child = QTreeWidgetItem(parent, [fname])
                child.setData(0, Qt.UserRole, fpath)
                child.setIcon(0, _make_thumbnail(fpath))
                child.setToolTip(0, fpath)

    def _on_item_clicked(self, item: QTreeWidgetItem, _col: int):
        path = item.data(0, Qt.UserRole)
        if path and os.path.isfile(path):
            self.image_selected.emit(path)

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar Imagem", "",
            "Imagens (*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.gif *.webp);;"
            "Todos os arquivos (*.*)",
        )
        if path:
            self.image_selected.emit(path)