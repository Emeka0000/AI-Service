from __future__ import annotations

from datetime import timedelta, datetime
from typing import Dict, Optional
import httpx
from sqlalchemy.orm import Session
from sqlalchemy import func, select, and_

from ..config import settings
from ..models import AIRequestLog
from ..utils.time import utcnow


_alert_last_sent_at: Dict[str, datetime] = {}


def _should_cooldown(key: str) -> bool:
	last = _alert_last_sent_at.get(key)
	if not last:
		return False
	return (utcnow() - last).total_seconds() < settings.alerts_cooldown_seconds


def _mark_sent(key: str) -> None:
	_alert_last_sent_at[key] = utcnow()


def _send_slack(text: str) -> None:
	if not settings.slack_webhook_url:
		return
	try:
		with httpx.Client(timeout=10) as client:
			client.post(settings.slack_webhook_url, json={"text": text})
	except Exception:
		# best-effort
		pass


def evaluate_threshold_alerts(session: Session) -> None:
	now = utcnow()
	last_60m = now - timedelta(minutes=60)
	start_today = now.replace(hour=0, minute=0, second=0, microsecond=0)

	# Error rate last 60 minutes
	total_60m = session.scalar(select(func.count()).select_from(AIRequestLog).where(AIRequestLog.created_at >= last_60m)) or 0
	errors_60m = session.scalar(
		select(func.count()).select_from(AIRequestLog).where(and_(AIRequestLog.created_at >= last_60m, AIRequestLog.status == "error"))
	) or 0

	if total_60m >= settings.min_requests_for_alert:
		error_rate_60m = (errors_60m / total_60m) if total_60m > 0 else 0.0
		if error_rate_60m >= settings.error_rate_threshold and not _should_cooldown("error_rate"):
			_send_slack(f":rotating_light: High error rate: {error_rate_60m:.2%} over last 60m (threshold {settings.error_rate_threshold:.0%}).")
			_mark_sent("error_rate")

	# Average latency last 60 minutes
	avg_latency_60m = session.scalar(select(func.avg(AIRequestLog.latency_ms)).where(AIRequestLog.created_at >= last_60m)) or 0.0
	if avg_latency_60m >= settings.avg_latency_ms_threshold and not _should_cooldown("latency"):
		_send_slack(
			f":hourglass_flowing_sand: High latency: {avg_latency_60m:.0f} ms over last 60m (threshold {settings.avg_latency_ms_threshold} ms)."
		)
		_mark_sent("latency")

	# Cost today
	cost_today = session.scalar(
		select(func.coalesce(func.sum(AIRequestLog.estimated_cost_usd), 0.0)).where(AIRequestLog.created_at >= start_today)
	) or 0.0
	if cost_today >= settings.cost_per_day_threshold_usd and not _should_cooldown("cost"):
		_send_slack(
			f":money_with_wings: High daily cost: ${cost_today:.2f} today (threshold ${settings.cost_per_day_threshold_usd:.2f})."
		)
		_mark_sent("cost")


