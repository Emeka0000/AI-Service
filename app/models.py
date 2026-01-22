from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
	Column,
	String,
	DateTime,
	Integer,
	Float,
	Text,
)
from sqlalchemy.dialects.postgresql import UUID

from .db import Base


class AIRequestLog(Base):
	__tablename__ = "ai_request_logs"

	id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
	created_at = Column(DateTime(timezone=True), nullable=False, index=True)

	provider = Column(String(32), nullable=False, index=True)
	model = Column(String(128), nullable=False, index=True)

	prompt_hash = Column(String(64), nullable=False, index=True)
	prompt_preview = Column(Text, nullable=True)

	prompt_tokens = Column(Integer, nullable=True)
	completion_tokens = Column(Integer, nullable=True)
	total_tokens = Column(Integer, nullable=True)

	estimated_cost_usd = Column(Float, nullable=True)
	latency_ms = Column(Integer, nullable=False)

	status = Column(String(16), nullable=False, index=True)  # "success" | "error"
	http_status = Column(Integer, nullable=True)
	error_message = Column(Text, nullable=True)

	request_id = Column(String(128), nullable=True, index=True)
	response_id = Column(String(128), nullable=True, index=True)


