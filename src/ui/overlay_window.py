"""Stealth overlay popup window."""
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QLineEdit,
    QPushButton,
)

from src.ui.styles import OVERLAY_STYLE


class OverlayWindow(QWidget):
    """A subtle always-on-top overlay for AI responses."""

    capture_requested = Signal()
    send_requested = Signal(str)
    hide_requested = Signal()

    def __init__(self, config_manager):
        super().__init__()
        self.config = config_manager
        self._drag_pos = None
        self._build_ui()
        self._apply_window_flags()
        self._apply_geometry()
        self.setStyleSheet(OVERLAY_STYLE)
        self.setWindowOpacity(float(self.config.get("overlay_opacity", 0.92)))

    def _apply_window_flags(self):
        flags = (
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint
        )
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, False)

    def _build_ui(self):
        self.setObjectName("overlayRoot")
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.main_widget = QWidget()
        self.main_widget.setObjectName("overlayMain")
        outer_layout.addWidget(self.main_widget)

        layout = QVBoxLayout(self.main_widget)
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(8)

        self.title_label = QLabel("AI 助手")
        self.title_label.setObjectName("overlayTitle")
        header.addWidget(self.title_label)
        header.addStretch()

        self.close_button = QPushButton("×")
        self.close_button.setObjectName("overlayClose")
        self.close_button.setToolTip("隐藏弹窗")
        self.close_button.clicked.connect(self.hide_requested.emit)
        header.addWidget(self.close_button)
        layout.addLayout(header)

        self.response_edit = QTextEdit()
        self.response_edit.setObjectName("aiResponse")
        self.response_edit.setReadOnly(False)
        self.response_edit.setPlaceholderText("识别结果和 AI 回答会显示在这里...")
        self.response_edit.setMinimumHeight(280)
        layout.addWidget(self.response_edit)

        input_row = QHBoxLayout()
        input_row.setSpacing(8)

        self.input_edit = QLineEdit()
        self.input_edit.setObjectName("overlayInput")
        self.input_edit.setPlaceholderText("补充题目信息，按 Enter 发送")
        self.input_edit.returnPressed.connect(self._emit_send)
        input_row.addWidget(self.input_edit, 1)

        self.send_button = QPushButton("发送")
        self.send_button.setObjectName("overlayBtn")
        self.send_button.clicked.connect(self._emit_send)
        input_row.addWidget(self.send_button)
        layout.addLayout(input_row)

        action_row = QHBoxLayout()
        action_row.setSpacing(8)

        self.capture_button = QPushButton("截取屏幕")
        self.capture_button.setObjectName("overlayCapture")
        self.capture_button.clicked.connect(self.capture_requested.emit)
        action_row.addWidget(self.capture_button)

        self.copy_button = QPushButton("复制答案")
        self.copy_button.setObjectName("overlayBtn")
        self.copy_button.clicked.connect(self.copy_response)
        action_row.addWidget(self.copy_button)

        action_row.addStretch()
        layout.addLayout(action_row)

    def _apply_geometry(self):
        width = int(self.config.get("overlay_width", 420))
        height = int(self.config.get("overlay_height", 520))
        self.resize(width, height)
        self.move_to_corner()

    def move_to_corner(self):
        screen = self.screen()
        if screen is None and self.windowHandle() is not None:
            screen = self.windowHandle().screen()
        if not screen:
            screen = QApplication.primaryScreen()
        if not screen:
            return

        rect = screen.availableGeometry()
        margin = 24
        position = self.config.get("overlay_position", "bottom_right")

        if position == "top_right":
            x = rect.x() + rect.width() - self.width() - margin
            y = rect.y() + margin
        elif position == "top_left":
            x = rect.x() + margin
            y = rect.y() + margin
        elif position == "bottom_left":
            x = rect.x() + margin
            y = rect.y() + rect.height() - self.height() - margin
        else:
            x = rect.x() + rect.width() - self.width() - margin
            y = rect.y() + rect.height() - self.height() - margin

        self.move(x, y)

    def append_chunk(self, text: str):
        cursor = self.response_edit.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(text)
        self.response_edit.setTextCursor(cursor)
        self.response_edit.ensureCursorVisible()

    def set_response(self, text: str):
        self.response_edit.setPlainText(text)
        cursor = self.response_edit.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.response_edit.setTextCursor(cursor)

    def clear_response(self):
        self.response_edit.clear()

    def set_status_text(self, text: str):
        self.title_label.setText(text)
        QTimer.singleShot(3000, lambda: self.title_label.setText("AI 助手"))

    def _emit_send(self):
        text = self.input_edit.text().strip()
        if not text:
            return
        self.send_requested.emit(text)
        self.input_edit.clear()

    def copy_response(self):
        QApplication.clipboard().setText(self.response_edit.toPlainText())
        self.set_status_text("已复制")

    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()
            self.activateWindow()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)
