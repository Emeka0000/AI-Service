from __future__ import annotations

import time
from datetime import timedelta
from typing import Any, Dict, Tuple

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..config import settings
from ..db import session_scope, SessionLocal
from ..schemas import ChatCompletionRequest, ChatCompletionResponse, MetricsSummary, DailyMetricsResponse
from ..services.logger import log_request, get_summary_metrics, get_daily_metrics
from ..services.alerts import evaluate_threshold_alerts
from ..providers import OpenAIProvider, StubProvider
from ..utils.hashing import sha256_truncated, safe_preview
from ..utils.time import utcnow

router = APIRouter()


def get_db() -> Session:
	with session_scope() as s:
		yield s


def resolve_provider():
	# Be tolerant to stray spaces in env values
	p = (settings.ai_provider or "stub").strip().lower()
	if p == "openai":
		return OpenAIProvider()
	return StubProvider()


@router.get("/healthz")
def healthz() -> dict:
	return {"status": "ok", "env": settings.app_env}


@router.post("/v1/chat/completions", response_model=Dict[str, Any])
def chat_completions(request: ChatCompletionRequest, db: Session = Depends(get_db)) -> Dict[str, Any]:
	provider = resolve_provider()
	start = time.perf_counter()
	prompt_text = " ".join([m.content for m in request.messages]) if request.messages else ""
	prompt_hash = sha256_truncated(prompt_text)
	prompt_preview = safe_preview(prompt_text)

	try:
		data, usage, req_id, resp_id, http_status = provider.chat_completion(request)
		status = "success" if 200 <= http_status < 300 else "error"
		error_message = None if status == "success" else f"HTTP {http_status}"
	except Exception as e:
		data = {"error": str(e)}
		usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
		req_id = None
		resp_id = None
		http_status = 500
		status = "error"
		error_message = str(e)

	latency_ms = int((time.perf_counter() - start) * 1000)
	entry = log_request(
		db,
		provider=settings.ai_provider,
		model=request.model,
		prompt_hash=prompt_hash,
		prompt_preview=prompt_preview,
		prompt_tokens=usage.get("prompt_tokens"),
		completion_tokens=usage.get("completion_tokens"),
		total_tokens=usage.get("total_tokens"),
		latency_ms=latency_ms,
		status=status,
		http_status=http_status,
		error_message=error_message,
		request_id=req_id,
		response_id=resp_id,
	)

	# Evaluate alerts best-effort
	try:
		evaluate_threshold_alerts(db)
	except Exception:
		pass

	# Return raw provider payload
	return data


@router.get("/metrics/summary", response_model=MetricsSummary)
def metrics_summary(db: Session = Depends(get_db)) -> MetricsSummary:
	values = get_summary_metrics(db)
	return MetricsSummary(**values)


@router.get("/metrics/daily", response_model=DailyMetricsResponse)
def metrics_daily(days: int = 7, db: Session = Depends(get_db)) -> DailyMetricsResponse:
	days = max(1, min(days, 31))
	items = get_daily_metrics(db, days=days)
	return DailyMetricsResponse(days=items)


