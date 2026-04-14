"""Background workers for API operations."""
from PySide6.QtCore import QObject, Signal, Slot


class APIWorker(QObject):
    """Run API requests in a background thread."""

    chunk_received = Signal(str)
    models_loaded = Signal(list)
    test_finished = Signal(bool)
    completed = Signal(str)
    error = Signal(str)
    finished = Signal()

    def __init__(self, api_client, task: str, **kwargs):
        super().__init__()
        self.api_client = api_client
        self.task = task
        self.kwargs = kwargs

    @Slot()
    def run(self):
        try:
            if self.task == "fetch_models":
                models = self.api_client.fetch_models()
                self.models_loaded.emit(models)

            elif self.task == "test_connection":
                result = self.api_client.test_connection()
                self.test_finished.emit(result)

            elif self.task == "vision":
                result_text = ""
                stream = self.api_client.ask_with_image(
                    model=self.kwargs["model"],
                    image_base64=self.kwargs["image_base64"],
                    user_text=self.kwargs.get("user_text", ""),
                    system_prompt=self.kwargs.get("system_prompt", ""),
                    stream=True,
                )
                for chunk in stream:
                    result_text += chunk
                    self.chunk_received.emit(chunk)
                self.completed.emit(result_text)

            elif self.task == "text":
                result_text = ""
                stream = self.api_client.ask_text_only(
                    model=self.kwargs["model"],
                    text=self.kwargs["text"],
                    system_prompt=self.kwargs.get("system_prompt", ""),
                    stream=True,
                )
                for chunk in stream:
                    result_text += chunk
                    self.chunk_received.emit(chunk)
                self.completed.emit(result_text)

        except Exception as e:
            self.error.emit(str(e))
        finally:
            self.finished.emit()
