from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base

from .config import settings


Base = declarative_base()

engine = create_engine(
	settings.database_url,
	echo=False,
	pool_pre_ping=True,
	pool_size=10,
	max_overflow=20,
	future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, class_=Session, future=True)


def init_db() -> None:
	# Import models to register metadata, then create tables if not present
	from . import models  # noqa: F401

	Base.metadata.create_all(bind=engine)


@contextmanager
def session_scope() -> Iterator[Session]:
	session = SessionLocal()
	try:
		yield session
		session.commit()
	except Exception:
		session.rollback()
		raise
	finally:
		session.close()


