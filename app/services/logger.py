from __future__ import annotations

from datetime import timedelta, datetime, time, timezone
from typing import Optional
from sqlalchemy import func, select, and_
from sqlalchemy.orm import Session

from ..models import AIRequestLog
from ..utils.time import utcnow
from ..config import settings
from .cost import estimate_cost_usd


def log_request(
	session: Session,
	*,
	provider: str,
	model: str,
	prompt_hash: str,
	prompt_preview: Optional[str],
	prompt_tokens: Optional[int],
	completion_tokens: Optional[int],
	total_tokens: Optional[int],
	latency_ms: int,
	status: str,
	http_status: Optional[int],
	error_message: Optional[str],
	request_id: Optional[str],
	response_id: Optional[str],
) -> AIRequestLog:
	estimated_cost = estimate_cost_usd(model, prompt_tokens, completion_tokens)
	entry = AIRequestLog(
		created_at=utcnow(),
		provider=provider,
		model=model,
		prompt_hash=prompt_hash,
		prompt_preview=(prompt_preview[:200] if prompt_preview else None),
		prompt_tokens=prompt_tokens,
		completion_tokens=completion_tokens,
		total_tokens=total_tokens,
		estimated_cost_usd=estimated_cost,
		latency_ms=latency_ms,
		status=status,
		http_status=http_status,
		error_message=error_message,
		request_id=request_id,
		response_id=response_id,
	)
	session.add(entry)
	return entry


def get_summary_metrics(session: Session) -> dict:
	now = utcnow()
	start_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
	last_24h = now - timedelta(hours=24)

	# Requests today
	requests_today = session.scalar(select(func.count()).select_from(AIRequestLog).where(AIRequestLog.created_at >= start_today)) or 0

	# Error rate last 24h
	total_24h = session.scalar(select(func.count()).select_from(AIRequestLog).where(AIRequestLog.created_at >= last_24h)) or 0
	errors_24h = session.scalar(
		select(func.count()).select_from(AIRequestLog).where(and_(AIRequestLog.created_at >= last_24h, AIRequestLog.status == "error"))
	) or 0
	error_rate_24h = (errors_24h / total_24h) if total_24h > 0 else 0.0

	# Average latency last 24h
	avg_latency_24h = session.scalar(select(func.avg(AIRequestLog.latency_ms)).where(AIRequestLog.created_at >= last_24h)) or 0.0

	# Cost today
	cost_today = session.scalar(
		select(func.coalesce(func.sum(AIRequestLog.estimated_cost_usd), 0.0)).where(AIRequestLog.created_at >= start_today)
	) or 0.0

	return {
		"requests_today": int(requests_today),
		"error_rate_24h": float(error_rate_24h),
		"avg_latency_ms_24h": float(avg_latency_24h),
		"cost_today_usd": float(cost_today),
	}


def get_daily_metrics(session: Session, *, days: int = 7) -> list[dict]:
	now_date = utcnow().date()
	results: list[dict] = []
	for i in range(days):
		day = now_date - timedelta(days=i)
		start_dt = datetime.combine(day, time.min, tzinfo=timezone.utc)
		end_dt = datetime.combine(day + timedelta(days=1), time.min, tzinfo=timezone.utc)
		q_base = select(AIRequestLog).where(and_(AIRequestLog.created_at >= start_dt, AIRequestLog.created_at < end_dt))
		count = session.scalar(select(func.count()).select_from(q_base.subquery())) or 0
		errors = session.scalar(select(func.count()).select_from(q_base.where(AIRequestLog.status == "error").subquery())) or 0
		error_rate = (errors / count) if count > 0 else 0.0
		avg_latency = session.scalar(
			select(func.avg(AIRequestLog.latency_ms)).where(and_(AIRequestLog.created_at >= start_dt, AIRequestLog.created_at < end_dt))
		) or 0.0
		cost = session.scalar(
			select(func.coalesce(func.sum(AIRequestLog.estimated_cost_usd), 0.0)).where(
				and_(AIRequestLog.created_at >= start_dt, AIRequestLog.created_at < end_dt)
			)
		) or 0.0
		results.append(
			{
				"day": day,
				"request_count": int(count),
				"error_rate": float(error_rate),
				"avg_latency_ms": float(avg_latency),
				"cost_usd": float(cost),
			}
		)
	# return chronological order
	return list(reversed(results))


