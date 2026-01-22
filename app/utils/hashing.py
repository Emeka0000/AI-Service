from __future__ import annotations

import hashlib
from typing import Optional


def sha256_truncated(text: str, length: int = 64) -> str:
	d = hashlib.sha256(text.encode("utf-8")).hexdigest()
	return d[:length]


def safe_preview(text: Optional[str], limit: int = 200) -> Optional[str]:
	if text is None:
		return None
	return text[:limit]


