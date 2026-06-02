"""Qt stylesheet for the dark-mode interface."""

DARK_STYLESHEET = """
QMainWindow, QWidget {
    background: #15171b;
    color: #eef1f5;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QFrame#dropZone {
    border: 2px dashed #5b6472;
    border-radius: 8px;
    background: #1e2229;
    color: #c7d0dc;
    min-height: 86px;
}
QFrame#panel {
    background: #1b1f26;
    border: 1px solid #2d3440;
    border-radius: 8px;
}
QLabel#title {
    color: #ffffff;
    font-size: 20pt;
    font-weight: 700;
}
QLabel#muted {
    color: #aeb8c5;
}
QLineEdit, QTextEdit {
    background: #101318;
    border: 1px solid #343b48;
    border-radius: 6px;
    color: #f4f6f8;
    padding: 8px;
    selection-background-color: #2f80ed;
}
QLineEdit:focus, QTextEdit:focus {
    border-color: #2f80ed;
}
QPushButton {
    background: #2f80ed;
    border: 0;
    border-radius: 6px;
    color: #ffffff;
    font-weight: 600;
    padding: 9px 14px;
}
QPushButton:hover {
    background: #3f8ff8;
}
QPushButton:disabled {
    background: #394150;
    color: #8d96a4;
}
QPushButton#secondary {
    background: #2a303a;
    border: 1px solid #404956;
}
QPushButton#secondary:hover {
    background: #343b46;
}
QCheckBox {
    spacing: 8px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 1px solid #536071;
    background: #101318;
}
QCheckBox::indicator:checked {
    background: #2f80ed;
    border-color: #2f80ed;
}
QProgressBar {
    background: #101318;
    border: 1px solid #343b48;
    border-radius: 6px;
    color: #ffffff;
    height: 18px;
    text-align: center;
}
QProgressBar::chunk {
    background: #2f80ed;
    border-radius: 5px;
}
QListWidget {
    background: #101318;
    border: 1px solid #343b48;
    border-radius: 8px;
    padding: 8px;
}
QListWidget::item {
    color: #e9edf2;
    margin: 6px;
}
QScrollBar:vertical {
    background: #15171b;
    width: 12px;
}
QScrollBar::handle:vertical {
    background: #414a58;
    border-radius: 6px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
"""

