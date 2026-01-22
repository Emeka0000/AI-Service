from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import init_db
from .api.routes import router


def create_app() -> FastAPI:
	app = FastAPI(title=settings.app_name)
	app.add_middleware(
		CORSMiddleware,
		allow_origins=["*"],
		allow_credentials=True,
		allow_methods=["*"],
		allow_headers=["*"],
	)
	app.include_router(router)
	return app


app = create_app()


@app.on_event("startup")
def on_startup() -> None:
	init_db()


