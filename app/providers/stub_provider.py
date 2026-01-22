from __future__ import annotations

from typing import Any, Dict, Tuple
import time

from ..schemas import ChatCompletionRequest


class StubProvider:
	def chat_completion(self, request: ChatCompletionRequest) -> Tuple[Dict[str, Any], Dict[str, int], str | None, str | None, int]:
		# Simulate minimal work
		content = f"(stub) echo: {request.messages[-1].content if request.messages else ''}"
		now = int(time.time())
		payload: Dict[str, Any] = {
			"id": f"stub-{now}",
			"object": "chat.completion",
			"created": now,
			"model": request.model,
			"choices": [
				{
					"index": 0,
					"message": {"role": "assistant", "content": content},
					"finish_reason": "stop",
				}
			],
			"usage": {"prompt_tokens": 5, "completion_tokens": 10, "total_tokens": 15},
		}
		usage = payload["usage"]
		return payload, usage, payload["id"], payload["id"], 200


