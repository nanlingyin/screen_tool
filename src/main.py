"""Desktop application implemented with customtkinter."""
import threading
import customtkinter as ctk
from tkinter import messagebox

from src.core.api_client import APIClient
from src.core.config import ConfigManager
from src.core.hotkeys import HotkeyManager
from src.core.screen_capture import ScreenCapture


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class OverlayWindow(ctk.CTkToplevel):
    def __init__(self, master, config_manager, on_capture, on_send):
        super().__init__(master)
        self.config = config_manager
        self.on_capture = on_capture
        self.on_send = on_send
        self.withdraw()
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.attributes("-alpha", float(self.config.get("overlay_opacity", 0.92)))
        self.configure(fg_color="#161728")
        self.drag_start = None
        self._build_ui()
        self._apply_geometry()
        self.bind("<ButtonPress-1>", self._start_drag)
        self.bind("<B1-Motion>", self._do_drag)

    def _build_ui(self):
        self.container = ctk.CTkFrame(self, fg_color="#161728", corner_radius=14, border_width=1, border_color="#3c3c78")
        self.container.pack(fill="both", expand=True, padx=1, pady=1)

        header = ctk.CTkFrame(self.container, fg_color="transparent")
        header.pack(fill="x", padx=10, pady=(8, 4))

        self.title_label = ctk.CTkLabel(header, text="AI 助手", text_color="#a8b4ff", font=("Microsoft YaHei UI", 12, "bold"))
        self.title_label.pack(side="left")

        self.close_btn = ctk.CTkButton(header, text="×", width=28, height=28, fg_color="transparent", hover_color="#5a2d3a", command=self.withdraw)
        self.close_btn.pack(side="right")

        self.response_box = ctk.CTkTextbox(self.container, fg_color="#1e1f37", text_color="#e0e0e8", corner_radius=10, wrap="word")
        self.response_box.pack(fill="both", expand=True, padx=10, pady=6)

        input_row = ctk.CTkFrame(self.container, fg_color="transparent")
        input_row.pack(fill="x", padx=10, pady=(0, 8))

        self.input_entry = ctk.CTkEntry(input_row, placeholder_text="补充题目信息，按 Enter 发送", height=36)
        self.input_entry.pack(side="left", fill="x", expand=True)
        self.input_entry.bind("<Return>", self._handle_return)

        self.send_btn = ctk.CTkButton(input_row, text="发送", width=72, height=36, command=self._emit_send)
        self.send_btn.pack(side="left", padx=(8, 0))

        action_row = ctk.CTkFrame(self.container, fg_color="transparent")
        action_row.pack(fill="x", padx=10, pady=(0, 10))

        self.capture_btn = ctk.CTkButton(action_row, text="截取屏幕", height=34, command=self.on_capture)
        self.capture_btn.pack(side="left")

        self.copy_btn = ctk.CTkButton(action_row, text="复制答案", height=34, width=90, fg_color="#353560", hover_color="#404075", command=self.copy_response)
        self.copy_btn.pack(side="left", padx=(8, 0))

    def _apply_geometry(self):
        width = int(self.config.get("overlay_width", 420))
        height = int(self.config.get("overlay_height", 520))
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        margin = 24
        position = self.config.get("overlay_position", "bottom_right")

        if position == "top_right":
            x, y = screen_w - width - margin, margin
        elif position == "top_left":
            x, y = margin, margin
        elif position == "bottom_left":
            x, y = margin, screen_h - height - margin - 50
        else:
            x, y = screen_w - width - margin, screen_h - height - margin - 50

        self.geometry(f"{width}x{height}+{x}+{y}")

    def show_overlay(self):
        self._apply_geometry()
        self.deiconify()
        self.lift()

    def toggle_visibility(self):
        if self.state() == "withdrawn":
            self.show_overlay()
        else:
            self.withdraw()

    def append_chunk(self, text: str):
        self.response_box.insert("end", text)
        self.response_box.see("end")

    def clear_response(self):
        self.response_box.delete("1.0", "end")

    def set_status_text(self, text: str):
        self.title_label.configure(text=text)
        self.after(3000, lambda: self.title_label.configure(text="AI 助手"))

    def set_capture_enabled(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        self.capture_btn.configure(state=state)

    def copy_response(self):
        text = self.response_box.get("1.0", "end").strip()
        self.clipboard_clear()
        self.clipboard_append(text)
        self.set_status_text("已复制")

    def _emit_send(self):
        text = self.input_entry.get().strip()
        if not text:
            return
        self.input_entry.delete(0, "end")
        self.on_send(text)

    def _handle_return(self, event):
        event.widget.after_idle(self._emit_send)
        return "break"

    def _start_drag(self, event):
        self.drag_start = (event.x_root, event.y_root, self.winfo_x(), self.winfo_y())

    def _do_drag(self, event):
        if not self.drag_start:
            return
        sx, sy, wx, wy = self.drag_start
        dx = event.x_root - sx
        dy = event.y_root - sy
        self.geometry(f"+{wx + dx}+{wy + dy}")


class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Screen AI Assistant")
        self.geometry("880x760")
        self.minsize(760, 640)

        self.config_manager = ConfigManager()
        self.api_client = APIClient(
            self.config_manager.get("api_url", "https://api.openai.com"),
            self.config_manager.get("api_key", ""),
        )
        self.screen_capture = ScreenCapture()
        self.hotkeys = HotkeyManager()
        self.overlay = OverlayWindow(self, self.config_manager, self.capture_and_ask, self.send_text_followup)
        self.capture_lock = threading.Lock()
        self.capture_in_progress = False

        self._build_ui()
        self._load_config()
        self._bind_hotkeys()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        outer = ctk.CTkFrame(self, fg_color="#1a1b2e")
        outer.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(outer, text="Screen AI Assistant", font=("Segoe UI", 28, "bold")).pack(anchor="w", padx=18, pady=(18, 4))
        ctk.CTkLabel(outer, text="实时截屏识别 + 隐蔽弹窗回答", text_color="#9aa0c8", font=("Microsoft YaHei UI", 13)).pack(anchor="w", padx=18, pady=(0, 16))

        api_card = ctk.CTkFrame(outer, corner_radius=16, fg_color="#20213a")
        api_card.pack(fill="x", padx=18, pady=8)
        ctk.CTkLabel(api_card, text="API 配置", font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w", padx=16, pady=(14, 10))

        self.url_entry = self._labeled_entry(api_card, "API URL", "输入 OpenAI 兼容接口地址")
        self.key_entry = self._labeled_entry(api_card, "API Key", "输入 API Key", show="*")

        ctk.CTkLabel(api_card, text="模型").pack(anchor="w", padx=16, pady=(8, 6))
        model_row = ctk.CTkFrame(api_card, fg_color="transparent")
        model_row.pack(fill="x", padx=16, pady=(0, 12))
        self.model_combo = ctk.CTkComboBox(model_row, values=[""], height=40)
        self.model_combo.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(model_row, text="获取模型", width=96, height=40, command=self.fetch_models).pack(side="left", padx=(8, 0))

        btn_row = ctk.CTkFrame(api_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 16))
        ctk.CTkButton(btn_row, text="测试连接", width=96, height=40, fg_color="#353560", hover_color="#404075", command=self.test_connection).pack(side="left")
        ctk.CTkButton(btn_row, text="保存配置", width=110, height=40, command=self.save_settings).pack(side="right")

        overlay_card = ctk.CTkFrame(outer, corner_radius=16, fg_color="#20213a")
        overlay_card.pack(fill="x", padx=18, pady=8)
        ctk.CTkLabel(overlay_card, text="弹窗设置", font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w", padx=16, pady=(14, 10))

        self.toggle_hotkey_entry = self._labeled_entry(overlay_card, "显示/隐藏快捷键", "例如 ctrl+alt+q")
        self.capture_hotkey_entry = self._labeled_entry(overlay_card, "立即截图快捷键", "例如 ctrl+alt+s")

        ctk.CTkLabel(overlay_card, text="弹窗位置").pack(anchor="w", padx=16, pady=(8, 6))
        self.position_combo = ctk.CTkComboBox(overlay_card, values=["bottom_right", "bottom_left", "top_right", "top_left"], height=40)
        self.position_combo.pack(fill="x", padx=16, pady=(0, 12))

        opacity_row = ctk.CTkFrame(overlay_card, fg_color="transparent")
        opacity_row.pack(fill="x", padx=16, pady=(0, 6))
        ctk.CTkLabel(opacity_row, text="弹窗透明度").pack(side="left")
        self.opacity_label = ctk.CTkLabel(opacity_row, text="92%", text_color="#a8b4ff")
        self.opacity_label.pack(side="right")

        self.opacity_slider = ctk.CTkSlider(overlay_card, from_=55, to=100, number_of_steps=45, command=self._on_opacity_change)
        self.opacity_slider.pack(fill="x", padx=16, pady=(0, 12))

        self.auto_capture_var = ctk.StringVar(value="off")
        self.auto_capture_checkbox = ctk.CTkCheckBox(overlay_card, text="显示弹窗后自动截图识别", onvalue="on", offvalue="off", variable=self.auto_capture_var)
        self.auto_capture_checkbox.pack(anchor="w", padx=16, pady=(0, 8))

        self.silent_hotkey_var = ctk.StringVar(value="on")
        self.silent_hotkey_checkbox = ctk.CTkCheckBox(overlay_card, text="快捷键截图时静默后台处理", onvalue="on", offvalue="off", variable=self.silent_hotkey_var)
        self.silent_hotkey_checkbox.pack(anchor="w", padx=16, pady=(0, 16))

        action_card = ctk.CTkFrame(outer, corner_radius=16, fg_color="#20213a")
        action_card.pack(fill="x", padx=18, pady=8)
        ctk.CTkLabel(action_card, text="快速操作", font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w", padx=16, pady=(14, 12))
        action_row = ctk.CTkFrame(action_card, fg_color="transparent")
        action_row.pack(fill="x", padx=16, pady=(0, 16))
        ctk.CTkButton(action_row, text="显示弹窗", height=42, command=self.show_overlay).pack(side="left")
        self.capture_main_btn = ctk.CTkButton(action_row, text="立即截图并识别", height=42, fg_color="#353560", hover_color="#404075", command=self.capture_and_ask)
        self.capture_main_btn.pack(side="left", padx=(10, 0))

        self.status_label = ctk.CTkLabel(outer, text="就绪", text_color="#9aa0c8")
        self.status_label.pack(anchor="w", padx=20, pady=(8, 10))

    def _labeled_entry(self, parent, label, placeholder, show=None):
        ctk.CTkLabel(parent, text=label).pack(anchor="w", padx=16, pady=(8, 6))
        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, height=40, show=show)
        entry.pack(fill="x", padx=16, pady=(0, 4))
        return entry

    def _load_config(self):
        self.url_entry.insert(0, self.config_manager.get("api_url", ""))
        self.key_entry.insert(0, self.config_manager.get("api_key", ""))
        self.toggle_hotkey_entry.insert(0, self.config_manager.get("hotkey_toggle", "ctrl+alt+q"))
        self.capture_hotkey_entry.insert(0, self.config_manager.get("hotkey_capture", "ctrl+alt+s"))
        self.position_combo.set(self.config_manager.get("overlay_position", "bottom_right"))
        opacity = int(float(self.config_manager.get("overlay_opacity", 0.92)) * 100)
        self.opacity_slider.set(opacity)
        self.opacity_label.configure(text=f"{opacity}%")
        self.auto_capture_var.set("on" if self.config_manager.get("auto_capture_on_show", False) else "off")
        self.silent_hotkey_var.set("on" if self.config_manager.get("silent_hotkey_capture", True) else "off")
        models = self.config_manager.get("available_models", []) or [""]
        self.model_combo.configure(values=models)
        saved_model = self.config_manager.get("model", "")
        if saved_model:
            self.model_combo.set(saved_model)

    def _bind_hotkeys(self):
        self.hotkeys.on_toggle = lambda: self.after(0, self.toggle_overlay)
        self.hotkeys.on_capture = lambda: self.after(0, self.capture_via_hotkey)
        self.hotkeys.on_status = lambda text: self.after(0, self.set_status, text)
        self.hotkeys.start(
            self.config_manager.get("hotkey_toggle", "ctrl+alt+q"),
            self.config_manager.get("hotkey_capture", "ctrl+alt+s"),
        )

    def _set_capture_busy(self, busy: bool):
        self.capture_in_progress = busy
        state = "disabled" if busy else "normal"
        self.capture_main_btn.configure(state=state)
        self.overlay.set_capture_enabled(not busy)

    def _on_opacity_change(self, value):
        opacity = int(float(value))
        self.opacity_label.configure(text=f"{opacity}%")
        try:
            self.overlay.attributes("-alpha", opacity / 100)
        except Exception:
            pass

    def set_status(self, text: str):
        self.status_label.configure(text=text)

    def save_settings(self):
        model_values = list(self.model_combo.cget("values"))
        if not model_values:
            model_values = []
        data = {
            "api_url": self.url_entry.get().strip(),
            "api_key": self.key_entry.get().strip(),
            "model": self.model_combo.get().strip(),
            "available_models": [m for m in model_values if m],
            "hotkey_toggle": self.toggle_hotkey_entry.get().strip() or "ctrl+alt+q",
            "hotkey_capture": self.capture_hotkey_entry.get().strip() or "ctrl+alt+s",
            "overlay_position": self.position_combo.get(),
            "overlay_opacity": float(self.opacity_slider.get()) / 100,
            "auto_capture_on_show": self.auto_capture_var.get() == "on",
            "silent_hotkey_capture": self.silent_hotkey_var.get() == "on",
        }
        self.config_manager.update(data)
        self.api_client.update_config(data["api_url"], data["api_key"])
        self.hotkeys.restart(data["hotkey_toggle"], data["hotkey_capture"])
        self.overlay.attributes("-alpha", data["overlay_opacity"])
        self.set_status("配置已保存")

    def fetch_models(self):
        url = self.url_entry.get().strip()
        key = self.key_entry.get().strip()
        if not url or not key:
            messagebox.showerror("配置不完整", "请先填写 API URL 和 API Key")
            return
        self.set_status("正在获取模型列表...")
        self.api_client.update_config(url, key)

        def worker():
            try:
                models = self.api_client.fetch_models()
                self.after(0, lambda: self._apply_models(models))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("获取模型失败", str(e)))
                self.after(0, lambda: self.set_status(f"获取模型失败: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _apply_models(self, models):
        values = models or [""]
        self.model_combo.configure(values=values)
        if models:
            self.model_combo.set(models[0])
        self.set_status(f"已加载 {len(models)} 个模型")

    def test_connection(self):
        url = self.url_entry.get().strip()
        key = self.key_entry.get().strip()
        if not url or not key:
            messagebox.showerror("配置不完整", "请先填写 API URL 和 API Key")
            return
        self.set_status("正在测试连接...")
        self.api_client.update_config(url, key)

        def worker():
            ok = self.api_client.test_connection()
            if ok:
                self.after(0, lambda: messagebox.showinfo("连接成功", "API 连接正常"))
                self.after(0, lambda: self.set_status("API 连接正常"))
            else:
                self.after(0, lambda: messagebox.showerror("连接失败", "无法连接到 API"))
                self.after(0, lambda: self.set_status("API 连接失败"))

        threading.Thread(target=worker, daemon=True).start()

    def show_overlay(self):
        self.overlay.show_overlay()
        if self.config_manager.get("auto_capture_on_show", False):
            self.capture_and_ask(show_overlay=True)

    def toggle_overlay(self):
        self.overlay.toggle_visibility()

    def capture_via_hotkey(self):
        silent = self.config_manager.get("silent_hotkey_capture", True)
        self.capture_and_ask(show_overlay=not silent)

    def capture_and_ask(self, show_overlay: bool = True):
        model = self.config_manager.get("model", "") or self.model_combo.get().strip()
        api_key = self.config_manager.get("api_key", "") or self.key_entry.get().strip()
        if not api_key or not model:
            messagebox.showerror("配置不完整", "请先在主界面保存 API Key 并选择模型")
            return
        if self.capture_in_progress:
            self.set_status("已有截图任务在进行中")
            self.overlay.set_status_text("处理中...")
            return

        if show_overlay:
            self.overlay.show_overlay()
        self.overlay.clear_response()
        self.overlay.set_status_text("截图中...")
        self.set_status("正在截图并发送识别请求...")
        self._set_capture_busy(True)

        def worker():
            try:
                with self.capture_lock:
                    image_base64 = self.screen_capture.capture_full_screen()
                system_prompt = (
                    "你是一个高效的屏幕题目识别与问答助手。"
                    "这只是普通的学习、练习、问答或截图分析场景，不是考试场景。"
                    "不要猜测用户正在考试，也不要输出任何与考试、监考、作弊、违规相关的提醒或措辞。"
                    "请优先识别屏幕中的题目、问题、代码报错或任务要求。"
                    "只围绕内容本身直接作答，给出准确、简洁、自然的答案。"
                    "如果题目是选择题，先给答案，再给一句简短理由。"
                    "如果图片信息不完整，就明确说明缺失了哪些关键信息，不要臆测考试语境。"
                )
                stream = self.api_client.ask_with_image(
                    model=model,
                    image_base64=image_base64,
                    user_text="",
                    system_prompt=system_prompt,
                    stream=True,
                )
                for chunk in stream:
                    self.after(0, lambda c=chunk: self.overlay.append_chunk(c))
                self.after(0, lambda so=show_overlay: self._finish_capture_response(so))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("识别失败", str(e)))
                self.after(0, lambda: self.overlay.set_status_text("出错"))
                self.after(0, lambda: self.set_status(f"识别失败: {e}"))
            finally:
                self.after(0, lambda: self._set_capture_busy(False))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_capture_response(self, show_overlay: bool):
        self.overlay.set_status_text("回答完成")
        if not show_overlay:
            self.set_status("后台回答已生成，可通过显示快捷键查看")
            return
        self.set_status("回答完成")

    def send_text_followup(self, text: str):
        model = self.config_manager.get("model", "") or self.model_combo.get().strip()
        if not model:
            messagebox.showerror("未选择模型", "请先在主界面选择模型")
            return
        self.overlay.append_chunk("\n\n---\n补充说明处理中...\n")

        def worker():
            try:
                prompt = f"以下是用户补充的屏幕内容或问题描述，请结合上下文继续回答。\n\n用户补充：{text}"
                stream = self.api_client.ask_text_only(
                    model=model,
                    text=prompt,
                    system_prompt="延续前面的回答风格，直接输出有帮助的答案。",
                    stream=True,
                )
                for chunk in stream:
                    self.after(0, lambda c=chunk: self.overlay.append_chunk(c))
                self.after(0, lambda: self.overlay.set_status_text("回答完成"))
                self.after(0, lambda: self.set_status("回答完成"))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("发送失败", str(e)))
                self.after(0, lambda: self.overlay.set_status_text("出错"))
                self.after(0, lambda: self.set_status(f"发送失败: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_close(self):
        try:
            self.hotkeys.stop()
        finally:
            self.destroy()


def main():
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()
