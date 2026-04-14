"""API client for OpenAI-compatible endpoints."""
import base64
import httpx
from openai import OpenAI
from typing import Optional, Generator


class APIClient:
    """Client for OpenAI-compatible API with vision support."""

    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self._client = None
        self._rebuild_client()

    def _rebuild_client(self):
        """Create/rebuild the OpenAI client."""
        if self._client:
            try:
                self._client.close()
            except Exception:
                pass
        self._client = OpenAI(
            api_key=self.api_key,
            base_url=f"{self.api_url}/v1",
        )

    def update_config(self, api_url: str, api_key: str):
        """Update API configuration."""
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self._rebuild_client()

    def fetch_models(self) -> list[str]:
        """Fetch available models from the API."""
        try:
            response = self._client.models.list()
            models = [m.id for m in response.data]
            models.sort()
            return models
        except Exception as e:
            # Fallback: try raw HTTP request
            try:
                headers = {"Authorization": f"Bearer {self.api_key}"}
                resp = httpx.get(
                    f"{self.api_url}/v1/models",
                    headers=headers,
                    timeout=15,
                )
                resp.raise_for_status()
                data = resp.json()
                models = [m["id"] for m in data.get("data", [])]
                models.sort()
                return models
            except Exception:
                raise ConnectionError(f"无法获取模型列表: {e}")

    def ask_with_image(
        self,
        model: str,
        image_base64: str,
        user_text: str = "",
        system_prompt: str = "",
        stream: bool = True,
    ) -> Generator[str, None, None] | str:
        """Send image + text to VLM and get response (streaming)."""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        content = []
        content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{image_base64}",
                "detail": "high",
            },
        })

        prompt_text = "请仔细识别图片中的题目或问题，给出准确、简洁的解答。"
        if user_text:
            prompt_text += f"\n\n用户补充说明：{user_text}"

        content.append({"type": "text", "text": prompt_text})
        messages.append({"role": "user", "content": content})

        if stream:
            return self._stream_response(model, messages)
        else:
            response = self._client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=4096,
                temperature=0.3,
            )
            return response.choices[0].message.content

    def ask_text_only(
        self,
        model: str,
        text: str,
        system_prompt: str = "",
        stream: bool = True,
    ) -> Generator[str, None, None] | str:
        """Send text-only request."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": text})

        if stream:
            return self._stream_response(model, messages)
        else:
            response = self._client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=4096,
                temperature=0.3,
            )
            return response.choices[0].message.content

    def _stream_response(self, model: str, messages: list) -> Generator[str, None, None]:
        """Stream response from API."""
        stream = self._client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=4096,
            temperature=0.3,
            stream=True,
        )
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def test_connection(self) -> bool:
        """Test API connection."""
        try:
            self.fetch_models()
            return True
        except Exception:
            return False
