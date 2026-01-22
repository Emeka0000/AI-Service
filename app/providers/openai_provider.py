from __future__ import annotations

import httpx
from typing import Any, Dict, Tuple
import os

from ..schemas import ChatCompletionRequest
from ..config import settings
from .base import AIProvider


class OpenAIProvider(AIProvider):
	def chat_completion(self, request: ChatCompletionRequest) -> Tuple[Dict[str, Any], Dict[str, int], str | None, str | None, int]:
		api_key = (settings.openai_api_key or os.getenv("OPENAI_API_KEY") or "").strip()
		if not api_key:
			raise RuntimeError("OPENAI_API_KEY is not configured")

		url = f"{settings.openai_base_url.rstrip('/')}/chat/completions"
		headers = {
			"Authorization": f"Bearer {api_key}",
			"Content-Type": "application/json",
		}
		payload: Dict[str, Any] = {
			"model": request.model,
			"messages": [m.model_dump() for m in request.messages],
		}
		if request.max_tokens is not None:
			payload["max_tokens"] = request.max_tokens
		if request.temperature is not None:
			payload["temperature"] = request.temperature
		if request.top_p is not None:
			payload["top_p"] = request.top_p
		if request.frequency_penalty is not None:
			payload["frequency_penalty"] = request.frequency_penalty
		if request.presence_penalty is not None:
			payload["presence_penalty"] = request.presence_penalty
		if request.stream:
			payload["stream"] = False  # non-streaming

		if request.extra_params:
			payload.update(request.extra_params)

		with httpx.Client(timeout=60) as client:
			resp = client.post(url, headers=headers, json=payload)
			status = resp.status_code
			data = resp.json()

		usage = data.get("usage") or {}
		request_id = data.get("id")
		response_id = data.get("id")

		normalized_usage = {
			"prompt_tokens": usage.get("prompt_tokens", 0),
			"completion_tokens": usage.get("completion_tokens", 0),
			"total_tokens": usage.get("total_tokens", (usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0))),
		}
		return data, normalized_usage, request_id, response_id, status


