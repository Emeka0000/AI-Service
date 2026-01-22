from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Tuple

from ..schemas import ChatCompletionRequest


class AIProvider(ABC):
	@abstractmethod
	def chat_completion(self, request: ChatCompletionRequest) -> Tuple[Dict[str, Any], Dict[str, int], str | None, str | None, int]:
		"""
		Execute a chat completion call and return:
		- provider_payload: raw JSON provider payload
		- usage: dict with prompt_tokens, completion_tokens, total_tokens (when available)
		- request_id: upstream request id if any
		- response_id: upstream response id if any
		- http_status: HTTP status code from provider
		"""
		raise NotImplementedError


