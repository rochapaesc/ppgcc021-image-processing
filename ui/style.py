STYLESHEET = """
* { font-family: Courier; font-size: 10px; }

QMainWindow, QWidget { background-color: #1e1e1e; color: #d4d4d4; }

/* ── Biblioteca ── */
QWidget#library_panel { background-color: #252526; }

QLabel#library_header {
    color: #858585; font-size: 9px; font-weight: bold; letter-spacing: 1px;
    padding: 6px 10px; background-color: #2d2d30; border-bottom: 1px solid #3e3e42;
}

QTreeWidget#library_tree {
    background-color: #252526; border: none; color: #d4d4d4; outline: 0;
}
QTreeWidget#library_tree::item { padding: 4px 6px; }
QTreeWidget#library_tree::item:hover    { background-color: #2a2d2e; }
QTreeWidget#library_tree::item:selected { background-color: #094771; color: #fff; }
QTreeWidget#library_tree::branch        { background-color: #252526; }

/* ── Painéis de imagem ── */
QLabel#panel_title {
    color: #858585; font-size: 9px; font-weight: bold; letter-spacing: 1px;
    padding: 4px 8px; background-color: #2d2d30; border-bottom: 1px solid #3e3e42;
}
QScrollArea#img_scroll { border: none; background-color: #111111; }
QLabel#img_label { background-color: #111111; color: #3e3e42; font-size: 18px; }

/* ── Separadores ── */
QFrame#divider { background-color: #3e3e42; }

/* ── Tabs do painel inferior ── */
QTabWidget::pane { border-top: 1px solid #3e3e42; background-color: #252526; }
QTabBar::tab {
    background-color: #2d2d30; color: #858585;
    padding: 5px 14px; border: none; border-right: 1px solid #3e3e42; font-size: 9px;
}
QTabBar::tab:selected { background-color: #252526; color: #d4d4d4; border-top: 1px solid #007acc; }
QTabBar::tab:hover    { background-color: #2a2d2e; color: #d4d4d4; }

/* ── GroupBox ── */
QGroupBox {
    color: #858585; font-size: 9px; font-weight: bold;
    border: 1px solid #3e3e42; border-radius: 3px;
    margin-top: 10px; padding-top: 10px;
}
QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }

/* ── Controles ── */
QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #3c3c3c; color: #d4d4d4;
    border: 1px solid #555; border-radius: 2px; padding: 2px 5px; min-width: 60px;
}
QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus { border-color: #007acc; }
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
    background-color: #4a4a4a; border: none; width: 14px;
}
QComboBox::drop-down { border: none; background: #4a4a4a; width: 18px; }
QComboBox QAbstractItemView {
    background-color: #252526; color: #d4d4d4;
    selection-background-color: #094771; border: 1px solid #555;
}

QRadioButton { color: #d4d4d4; spacing: 5px; }
QLabel { color: #d4d4d4; }
QLabel#lbl_param { color: #858585; font-size: 9px; }

/* ── Botões ── */
QPushButton {
    background-color: #0e639c; color: #fff; border: none;
    border-radius: 2px; padding: 5px 14px; font-size: 10px;
}
QPushButton:hover   { background-color: #1177bb; }
QPushButton:pressed { background-color: #094771; }
QPushButton:disabled { background-color: #3c3c3c; color: #666; }

QPushButton#btn_flat {
    background-color: transparent; color: #858585;
    border: 1px solid #3e3e42; border-radius: 2px; padding: 4px 10px;
}
QPushButton#btn_flat:hover { color: #d4d4d4; border-color: #858585; background-color: #2a2d2e; }

/* ── Header ── */
QWidget#header { background-color: #252526; border-bottom: 1px solid #3e3e42; }
QLabel#app_title { color: #d4d4d4; font-size: 13px; font-weight: bold; }
QLabel#app_sub   { color: #858585; font-size: 9px; }

/* ── Status ── */
QStatusBar { background-color: #007acc; color: #fff; font-size: 9px; }
QStatusBar::item { border: none; }

/* ── Scroll ── */
QScrollBar:vertical, QScrollBar:horizontal { background: #1e1e1e; width: 8px; height: 8px; }
QScrollBar::handle { background: #424242; border-radius: 4px; }
QScrollBar::add-line, QScrollBar::sub-line { background: none; }
"""