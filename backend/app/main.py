from __future__ import annotations

from datetime import datetime
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import env_database_url, env_now
from .db import build_engine, build_session_factory, init_schema, seed_data
from .routers import chargers, members, reservations


def create_app(
    database_url: str | None = None,
    clock: Callable[[], datetime] | None = None,
    seed: bool = True,
) -> FastAPI:
    app = FastAPI(title="ChargeNest API", version="1.0.0")
    engine = build_engine(database_url or env_database_url())
    session_factory = build_session_factory(engine)
    init_schema(engine)
    if seed:
        seed_data(session_factory)
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.clock = clock or env_now

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5173", "http://localhost:5173", "http://127.0.0.1:4173"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    @app.get("/api/health")
    def health(request: Request) -> dict:
        with request.app.state.session_factory() as session:
            session.execute(text("SELECT 1"))
        return {"status": "ok"}

    app.include_router(members.router)
    app.include_router(chargers.router)
    app.include_router(reservations.router)
    return app


app = create_app()
