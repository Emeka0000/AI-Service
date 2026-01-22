from __future__ import annotations

from datetime import datetime, date
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
	role: str
	content: str


class ChatCompletionRequest(BaseModel):
	model: str
	messages: List[ChatMessage]
	max_tokens: Optional[int] = None
	temperature: Optional[float] = 0.7
	top_p: Optional[float] = None
	frequency_penalty: Optional[float] = None
	presence_penalty: Optional[float] = None
	stream: Optional[bool] = False
	# room for future provider-specific params
	extra_params: Dict[str, Any] = Field(default_factory=dict)


class ChatCompletionResponse(BaseModel):
	# This mirrors a minimal subset of OpenAI-like response metadata; the raw provider payload is returned to client
	id: Optional[str] = None
	model: Optional[str] = None
	created: Optional[int] = None
	usage: Optional[Dict[str, int]] = None
	provider_payload: Dict[str, Any]


class MetricsSummary(BaseModel):
	requests_today: int
	error_rate_24h: float
	avg_latency_ms_24h: float
	cost_today_usd: float


class DailyMetricsItem(BaseModel):
	day: date
	request_count: int
	error_rate: float
	avg_latency_ms: float
	cost_usd: float


class DailyMetricsResponse(BaseModel):
	days: List[DailyMetricsItem]


