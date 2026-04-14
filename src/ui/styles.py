"""Modern dark theme stylesheet for the application."""

DARK_THEME = """
/* ===== Global ===== */
* {
    font-family: "Segoe UI", "Microsoft YaHei UI", "Noto Sans SC", sans-serif;
}

QWidget {
    background-color: #1a1b2e;
    color: #e0e0e8;
}

/* ===== Main Window ===== */
QMainWindow {
    background-color: #1a1b2e;
}

/* ===== Labels ===== */
QLabel {
    color: #e0e0e8;
    font-size: 13px;
    background: transparent;
}

QLabel#titleLabel {
    font-size: 22px;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: 1px;
}

QLabel#subtitleLabel {
    font-size: 12px;
    color: #8888aa;
    letter-spacing: 0.5px;
}

QLabel#sectionLabel {
    font-size: 14px;
    font-weight: 600;
    color: #a8b4ff;
    padding: 8px 0 4px 0;
}

QLabel#statusLabel {
    font-size: 11px;
    color: #6c6c8a;
    padding: 2px 8px;
}

/* ===== Inputs ===== */
QLineEdit {
    background-color: #252640;
    border: 1px solid #353560;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 13px;
    color: #e0e0e8;
    selection-background-color: #5b6abf;
}

QLineEdit:focus {
    border-color: #6c7bff;
    background-color: #2a2b4a;
}

QLineEdit:hover {
    border-color: #4a4a7a;
}

QLineEdit[echoMode="2"] {
    font-family: monospace;
    letter-spacing: 2px;
}

/* ===== ComboBox ===== */
QComboBox {
    background-color: #252640;
    border: 1px solid #353560;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 13px;
    color: #e0e0e8;
    min-width: 200px;
}

QComboBox:hover {
    border-color: #4a4a7a;
}

QComboBox:focus {
    border-color: #6c7bff;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #8888aa;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #252640;
    border: 1px solid #353560;
    border-radius: 6px;
    padding: 4px;
    selection-background-color: #3a3b6e;
    color: #e0e0e8;
    outline: none;
}

/* ===== Buttons ===== */
QPushButton {
    background-color: #353560;
    border: 1px solid #454580;
    border-radius: 8px;
    padding: 10px 22px;
    font-size: 13px;
    font-weight: 500;
    color: #e0e0e8;
    min-height: 18px;
}

QPushButton:hover {
    background-color: #404075;
    border-color: #5555a0;
}

QPushButton:pressed {
    background-color: #2d2d55;
}

QPushButton#primaryButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #5b6abf, stop:1 #7b68ee);
    border: none;
    color: #ffffff;
    font-weight: 600;
    padding: 12px 32px;
}

QPushButton#primaryButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6b7acf, stop:1 #8b78fe);
}

QPushButton#primaryButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #4b5aaf, stop:1 #6b58de);
}

QPushButton#dangerButton {
    background-color: #5a2d3a;
    border-color: #7a3d4a;
    color: #ff8a9e;
}

QPushButton#dangerButton:hover {
    background-color: #6a3d4a;
}

QPushButton#iconButton {
    background: transparent;
    border: none;
    padding: 6px;
    border-radius: 6px;
    font-size: 16px;
    min-width: 32px;
    min-height: 32px;
}

QPushButton#iconButton:hover {
    background-color: #353560;
}

QPushButton#smallButton {
    padding: 6px 14px;
    font-size: 12px;
    border-radius: 6px;
}

/* ===== GroupBox ===== */
QGroupBox {
    background-color: #20213a;
    border: 1px solid #2d2d50;
    border-radius: 12px;
    margin-top: 8px;
    padding: 20px 16px 16px 16px;
    font-size: 13px;
    font-weight: 600;
    color: #a8b4ff;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 8px;
    color: #a8b4ff;
}

/* ===== ScrollArea ===== */
QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #404070;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #5555a0;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background: transparent;
    height: 6px;
}

QScrollBar::handle:horizontal {
    background: #404070;
    border-radius: 3px;
}

/* ===== TextEdit ===== */
QTextEdit, QPlainTextEdit {
    background-color: #252640;
    border: 1px solid #353560;
    border-radius: 8px;
    padding: 10px;
    font-size: 13px;
    color: #e0e0e8;
    selection-background-color: #5b6abf;
}

QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #6c7bff;
}

/* ===== Slider ===== */
QSlider::groove:horizontal {
    height: 4px;
    background: #353560;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    width: 16px;
    height: 16px;
    margin: -6px 0;
    background: #6c7bff;
    border-radius: 8px;
}

QSlider::handle:horizontal:hover {
    background: #8b9aff;
}

QSlider::sub-page:horizontal {
    background: #5b6abf;
    border-radius: 2px;
}

/* ===== CheckBox ===== */
QCheckBox {
    spacing: 8px;
    font-size: 13px;
    color: #e0e0e8;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #454580;
    border-radius: 4px;
    background: #252640;
}

QCheckBox::indicator:checked {
    background: #5b6abf;
    border-color: #6c7bff;
}

QCheckBox::indicator:hover {
    border-color: #6c7bff;
}

/* ===== Tab Widget ===== */
QTabWidget::pane {
    border: 1px solid #2d2d50;
    border-radius: 8px;
    background: #20213a;
    top: -1px;
}

QTabBar::tab {
    background: transparent;
    color: #8888aa;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: 500;
    border-bottom: 2px solid transparent;
    margin-right: 4px;
}

QTabBar::tab:selected {
    color: #a8b4ff;
    border-bottom-color: #6c7bff;
}

QTabBar::tab:hover:!selected {
    color: #c0c0d8;
}

/* ===== ToolTip ===== */
QToolTip {
    background-color: #2d2d50;
    border: 1px solid #454580;
    border-radius: 6px;
    padding: 6px 10px;
    color: #e0e0e8;
    font-size: 12px;
}

/* ===== Separator ===== */
QFrame[frameShape="4"] {
    color: #2d2d50;
    max-height: 1px;
}

QFrame[frameShape="5"] {
    color: #2d2d50;
    max-width: 1px;
}
"""

# ===== Overlay (Popup) specific styles =====
OVERLAY_STYLE = """
QWidget#overlayMain {
    background-color: rgba(22, 23, 40, 0.94);
    border: 1px solid rgba(60, 60, 120, 0.4);
    border-radius: 12px;
}

QLabel#overlayTitle {
    font-size: 11px;
    font-weight: 600;
    color: rgba(168, 180, 255, 0.8);
    background: transparent;
    padding: 0;
}

QTextEdit#aiResponse {
    background-color: rgba(30, 31, 55, 0.9);
    border: none;
    border-radius: 8px;
    padding: 10px 12px;
    font-size: 13px;
    color: #d8d8e8;
    line-height: 1.5;
    selection-background-color: #5b6abf;
}

QLineEdit#overlayInput {
    background-color: rgba(37, 38, 64, 0.9);
    border: 1px solid rgba(53, 53, 96, 0.6);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12px;
    color: #e0e0e8;
}

QLineEdit#overlayInput:focus {
    border-color: rgba(108, 123, 255, 0.6);
}

QPushButton#overlayBtn {
    background-color: rgba(53, 53, 96, 0.7);
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 11px;
    font-weight: 500;
    color: rgba(224, 224, 232, 0.9);
    min-height: 14px;
}

QPushButton#overlayBtn:hover {
    background-color: rgba(64, 64, 117, 0.8);
}

QPushButton#overlayCapture {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(91, 106, 191, 0.7), stop:1 rgba(123, 104, 238, 0.7));
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 11px;
    font-weight: 600;
    color: rgba(255, 255, 255, 0.95);
    min-height: 14px;
}

QPushButton#overlayCapture:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(107, 122, 207, 0.8), stop:1 rgba(139, 120, 254, 0.8));
}

QPushButton#overlayClose {
    background: transparent;
    border: none;
    color: rgba(136, 136, 170, 0.6);
    font-size: 14px;
    padding: 2px 6px;
    border-radius: 4px;
}

QPushButton#overlayClose:hover {
    background-color: rgba(90, 45, 58, 0.6);
    color: rgba(255, 138, 158, 0.8);
}

QScrollBar:vertical {
    background: transparent;
    width: 4px;
}

QScrollBar::handle:vertical {
    background: rgba(64, 64, 112, 0.5);
    border-radius: 2px;
}
"""
