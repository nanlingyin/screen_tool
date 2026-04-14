"""Configuration manager for Screen AI Assistant."""
import json
from pathlib import Path


CONFIG_DIR = Path.home() / ".screen_ai_assistant"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "api_url": "https://api.openai.com",
    "api_key": "",
    "model": "",
    "available_models": [],
    "hotkey_toggle": "ctrl+alt+q",
    "hotkey_capture": "ctrl+alt+s",
    "overlay_opacity": 0.92,
    "overlay_position": "bottom_right",
    "overlay_width": 420,
    "overlay_height": 520,
    "theme": "dark",
    "font_size": 13,
    "auto_capture_on_show": False,
    "silent_hotkey_capture": True,
}


class ConfigManager:
    """Manages application configuration with file persistence."""

    def __init__(self):
        self._config = DEFAULT_CONFIG.copy()
        self._load()

    def _load(self):
        """Load configuration from file."""
        try:
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                self._config.update(saved)
        except (json.JSONDecodeError, IOError):
            pass

    def save(self):
        """Save configuration to file."""
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)

    def get(self, key, default=None):
        return self._config.get(key, default)

    def set(self, key, value):
        self._config[key] = value

    def get_all(self):
        return self._config.copy()

    def update(self, data: dict):
        self._config.update(data)
        self.save()
