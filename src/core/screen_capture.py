"""Screen capture module using mss for fast cross-platform capture."""
import base64
import io
from datetime import datetime

from PIL import Image
import mss

from src.core.config import CONFIG_DIR


CAPTURE_DIR = CONFIG_DIR / "captures"


class ScreenCapture:
    """Fast screen capture using mss."""

    def __init__(self):
        self.last_capture_path = ""

    def _image_to_base64_and_save(self, img: Image.Image) -> str:
        CAPTURE_DIR.mkdir(parents=True, exist_ok=True)

        buffer = io.BytesIO()
        img.save(buffer, format="PNG", optimize=True)
        png_bytes = buffer.getvalue()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        capture_path = CAPTURE_DIR / f"capture_{timestamp}.png"
        latest_path = CAPTURE_DIR / "latest.png"

        capture_path.write_bytes(png_bytes)
        latest_path.write_bytes(png_bytes)
        self.last_capture_path = str(capture_path)
        self._cleanup_old_captures()

        return base64.b64encode(png_bytes).decode("utf-8")

    def _cleanup_old_captures(self, keep_latest: int = 20):
        captures = sorted(
            CAPTURE_DIR.glob("capture_*.png"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )
        for old_file in captures[keep_latest:]:
            try:
                old_file.unlink()
            except OSError:
                pass

    def capture_full_screen(self, monitor_index: int = 0) -> str:
        """Capture full screen, save locally, and return base64 encoded PNG."""
        with mss.mss() as sct:
            monitors = sct.monitors
            # monitors[0] is the virtual screen (all monitors combined)
            # monitors[1] is the first real monitor, etc.
            target = monitors[monitor_index] if 0 <= monitor_index < len(monitors) else monitors[0]
            screenshot = sct.grab(target)

        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")

        max_dim = 1920
        if img.width > max_dim or img.height > max_dim:
            ratio = min(max_dim / img.width, max_dim / img.height)
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img = img.resize(new_size, Image.LANCZOS)

        return self._image_to_base64_and_save(img)

    def capture_region(self, left: int, top: int, width: int, height: int) -> str:
        """Capture a specific region, save locally, and return base64 encoded PNG."""
        region = {"left": left, "top": top, "width": width, "height": height}
        with mss.mss() as sct:
            screenshot = sct.grab(region)

        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        return self._image_to_base64_and_save(img)

    def get_monitor_count(self) -> int:
        """Get number of available monitors."""
        with mss.mss() as sct:
            return len(sct.monitors) - 1  # Exclude virtual monitor

    def get_monitor_info(self) -> list[dict]:
        """Get information about all monitors."""
        info = []
        with mss.mss() as sct:
            for i, monitor in enumerate(sct.monitors):
                if i == 0:
                    continue
                info.append({
                    "index": i,
                    "left": monitor["left"],
                    "top": monitor["top"],
                    "width": monitor["width"],
                    "height": monitor["height"],
                })
        return info
