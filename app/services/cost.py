from __future__ import annotations

from typing import Dict

# Price map in USD per 1K tokens (adjust as needed)
MODEL_PRICING_PER_1K: Dict[str, Dict[str, float]] = {
	# model_name: { "prompt": price_per_1k_input, "completion": price_per_1k_output }
	"gpt-4o": {"prompt": 5.0, "completion": 15.0},
	"gpt-4o-mini": {"prompt": 0.5, "completion": 1.5},
	"gpt-4.1": {"prompt": 5.0, "completion": 15.0},
	"gpt-3.5-turbo": {"prompt": 0.5, "completion": 1.5},
	# Azure deployments may use deployment names; default fallback applies
}

DEFAULT_PROMPT_PER_1K = 1.0
DEFAULT_COMPLETION_PER_1K = 3.0


def estimate_cost_usd(model: str, prompt_tokens: int | None, completion_tokens: int | None) -> float:
	if prompt_tokens is None and completion_tokens is None:
		return 0.0
	pricing = MODEL_PRICING_PER_1K.get(model, {"prompt": DEFAULT_PROMPT_PER_1K, "completion": DEFAULT_COMPLETION_PER_1K})
	prompt_cost = (prompt_tokens or 0) / 1000.0 * pricing["prompt"]
	completion_cost = (completion_tokens or 0) / 1000.0 * pricing["completion"]
	return round(prompt_cost + completion_cost, 6)


