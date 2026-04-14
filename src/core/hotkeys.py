"""Global hotkey manager using pynput."""
from pynput import keyboard


class HotkeyManager:
    """Register and manage global hotkeys."""

    def __init__(self):
        self._listener = None
        self._toggle_hotkey = "ctrl+alt+q"
        self._capture_hotkey = "ctrl+alt+s"
        self.on_toggle = None
        self.on_capture = None
        self.on_status = None

    def _emit_status(self, text: str):
        if callable(self.on_status):
            self.on_status(text)

    def _to_pynput_format(self, hotkey: str) -> str:
        mapping = {
            "ctrl": "<ctrl>",
            "alt": "<alt>",
            "shift": "<shift>",
            "cmd": "<cmd>",
            "win": "<cmd>",
            "super": "<cmd>",
        }
        parts = [part.strip().lower() for part in hotkey.split("+") if part.strip()]
        converted = [mapping.get(part, part) for part in parts]
        return "+".join(converted)

    def start(self, toggle_hotkey: str, capture_hotkey: str):
        self.stop()
        self._toggle_hotkey = toggle_hotkey
        self._capture_hotkey = capture_hotkey
        try:
            bindings = {
                self._to_pynput_format(toggle_hotkey): self._on_toggle,
                self._to_pynput_format(capture_hotkey): self._on_capture,
            }
            self._listener = keyboard.GlobalHotKeys(bindings)
            self._listener.start()
            self._emit_status(f"全局快捷键已启用: {toggle_hotkey} / {capture_hotkey}")
        except Exception as e:
            self._emit_status(f"快捷键注册失败: {e}")

    def stop(self):
        if self._listener:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None

    def restart(self, toggle_hotkey: str, capture_hotkey: str):
        self.start(toggle_hotkey, capture_hotkey)

    def _on_toggle(self):
        if callable(self.on_toggle):
            self.on_toggle()

    def _on_capture(self):
        if callable(self.on_capture):
            self.on_capture()
