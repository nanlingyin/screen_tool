"""Main settings window for Screen AI Assistant."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QComboBox,
    QGroupBox,
    QScrollArea,
    QFrame,
    QSlider,
    QCheckBox,
    QMessageBox,
)

from src.ui.styles import DARK_THEME


class MainWindow(QMainWindow):
    """Modern settings and control window."""

    save_requested = Signal(dict)
    fetch_models_requested = Signal(str, str)
    test_connection_requested = Signal(str, str)
    show_overlay_requested = Signal()
    capture_requested = Signal()
    hotkey_changed = Signal(str, str)

    def __init__(self, config_manager):
        super().__init__()
        self.config = config_manager
        self._build_ui()
        self._load_config()
        self.setStyleSheet(DARK_THEME)

    def _build_ui(self):
        self.setWindowTitle("Screen AI Assistant")
        self.resize(820, 720)
        self.setMinimumSize(720, 620)

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        root_layout.addWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)

        title = QLabel("Screen AI Assistant")
        title.setObjectName("titleLabel")
        layout.addWidget(title)

        subtitle = QLabel("实时截屏识别 + 隐蔽弹窗回答")
        subtitle.setObjectName("subtitleLabel")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        api_group = QGroupBox("API 配置")
        api_layout = QVBoxLayout(api_group)
        api_layout.setSpacing(12)

        self.url_input = self._make_labeled_input(api_layout, "API URL", "输入 OpenAI 兼容接口地址")
        self.key_input = self._make_labeled_input(api_layout, "API Key", "输入 API Key", password=True)

        model_label = QLabel("模型")
        api_layout.addWidget(model_label)
        model_row = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.setMinimumHeight(42)
        model_row.addWidget(self.model_combo, 1)

        self.fetch_models_btn = QPushButton("获取模型")
        self.fetch_models_btn.setObjectName("smallButton")
        model_row.addWidget(self.fetch_models_btn)
        api_layout.addLayout(model_row)

        api_btn_row = QHBoxLayout()
        self.test_btn = QPushButton("测试连接")
        self.test_btn.setObjectName("smallButton")
        self.save_btn = QPushButton("保存配置")
        self.save_btn.setObjectName("primaryButton")
        api_btn_row.addWidget(self.test_btn)
        api_btn_row.addStretch()
        api_btn_row.addWidget(self.save_btn)
        api_layout.addLayout(api_btn_row)
        layout.addWidget(api_group)

        overlay_group = QGroupBox("弹窗设置")
        overlay_layout = QVBoxLayout(overlay_group)
        overlay_layout.setSpacing(12)

        self.toggle_hotkey_input = self._make_labeled_input(overlay_layout, "显示/隐藏快捷键", "例如 ctrl+alt+q")
        self.capture_hotkey_input = self._make_labeled_input(overlay_layout, "立即截图快捷键", "例如 ctrl+alt+s")

        position_label = QLabel("弹窗位置")
        overlay_layout.addWidget(position_label)
        self.position_combo = QComboBox()
        self.position_combo.addItems(["bottom_right", "bottom_left", "top_right", "top_left"])
        self.position_combo.setMinimumHeight(42)
        overlay_layout.addWidget(self.position_combo)

        opacity_label_row = QHBoxLayout()
        opacity_label = QLabel("弹窗透明度")
        self.opacity_value = QLabel("92%")
        self.opacity_value.setObjectName("statusLabel")
        opacity_label_row.addWidget(opacity_label)
        opacity_label_row.addStretch()
        opacity_label_row.addWidget(self.opacity_value)
        overlay_layout.addLayout(opacity_label_row)

        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(55, 100)
        self.opacity_slider.valueChanged.connect(lambda v: self.opacity_value.setText(f"{v}%"))
        overlay_layout.addWidget(self.opacity_slider)

        self.auto_capture_check = QCheckBox("显示弹窗后自动截图识别")
        overlay_layout.addWidget(self.auto_capture_check)
        layout.addWidget(overlay_group)

        action_group = QGroupBox("快速操作")
        action_layout = QHBoxLayout(action_group)
        action_layout.setSpacing(12)

        self.show_overlay_btn = QPushButton("显示弹窗")
        self.show_overlay_btn.setObjectName("primaryButton")
        action_layout.addWidget(self.show_overlay_btn)

        self.capture_btn = QPushButton("立即截图并识别")
        action_layout.addWidget(self.capture_btn)
        layout.addWidget(action_group)

        self.status_label = QLabel("就绪")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)
        layout.addStretch()

        self.fetch_models_btn.clicked.connect(self._emit_fetch_models)
        self.test_btn.clicked.connect(self._emit_test_connection)
        self.save_btn.clicked.connect(self._emit_save)
        self.show_overlay_btn.clicked.connect(self.show_overlay_requested.emit)
        self.capture_btn.clicked.connect(self.capture_requested.emit)

    def _make_labeled_input(self, parent_layout, label_text, placeholder, password=False):
        label = QLabel(label_text)
        parent_layout.addWidget(label)
        input_widget = QLineEdit()
        input_widget.setPlaceholderText(placeholder)
        input_widget.setMinimumHeight(42)
        if password:
            input_widget.setEchoMode(QLineEdit.EchoMode.Password)
        parent_layout.addWidget(input_widget)
        return input_widget

    def _load_config(self):
        self.url_input.setText(self.config.get("api_url", ""))
        self.key_input.setText(self.config.get("api_key", ""))
        self.toggle_hotkey_input.setText(self.config.get("hotkey_toggle", "ctrl+alt+q"))
        self.capture_hotkey_input.setText(self.config.get("hotkey_capture", "ctrl+alt+s"))
        self.position_combo.setCurrentText(self.config.get("overlay_position", "bottom_right"))
        opacity = int(float(self.config.get("overlay_opacity", 0.92)) * 100)
        self.opacity_slider.setValue(opacity)
        self.auto_capture_check.setChecked(bool(self.config.get("auto_capture_on_show", False)))

        models = self.config.get("available_models", [])
        self.model_combo.clear()
        if models:
            self.model_combo.addItems(models)
        saved_model = self.config.get("model", "")
        if saved_model:
            if self.model_combo.findText(saved_model) == -1:
                self.model_combo.addItem(saved_model)
            self.model_combo.setCurrentText(saved_model)

    def _emit_fetch_models(self):
        url = self.url_input.text().strip()
        key = self.key_input.text().strip()
        self.fetch_models_requested.emit(url, key)

    def _emit_test_connection(self):
        url = self.url_input.text().strip()
        key = self.key_input.text().strip()
        self.test_connection_requested.emit(url, key)

    def _emit_save(self):
        data = {
            "api_url": self.url_input.text().strip(),
            "api_key": self.key_input.text().strip(),
            "model": self.model_combo.currentText().strip(),
            "available_models": [self.model_combo.itemText(i) for i in range(self.model_combo.count())],
            "hotkey_toggle": self.toggle_hotkey_input.text().strip() or "ctrl+alt+q",
            "hotkey_capture": self.capture_hotkey_input.text().strip() or "ctrl+alt+s",
            "overlay_position": self.position_combo.currentText(),
            "overlay_opacity": self.opacity_slider.value() / 100,
            "auto_capture_on_show": self.auto_capture_check.isChecked(),
        }
        self.save_requested.emit(data)
        self.hotkey_changed.emit(data["hotkey_toggle"], data["hotkey_capture"])

    def set_models(self, models: list[str]):
        current = self.model_combo.currentText()
        self.model_combo.clear()
        self.model_combo.addItems(models)
        if current and self.model_combo.findText(current) != -1:
            self.model_combo.setCurrentText(current)
        elif models:
            self.model_combo.setCurrentIndex(0)

    def set_status(self, text: str):
        self.status_label.setText(text)

    def show_info(self, title: str, text: str):
        QMessageBox.information(self, title, text)

    def show_error(self, title: str, text: str):
        QMessageBox.critical(self, title, text)
