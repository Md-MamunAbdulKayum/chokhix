"""SQL-backed request store (SQLite by default, PostgreSQL optional).

Implements the same :class:`app.recorder.base.RequestStore` interface as the
in-memory store, so callers are unchanged. Methods are synchronous; async
callers (the recorder middleware) run them in a threadpool.
"""

from __future__ import annotations

from sqlalchemy import Engine, delete, func, select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import RequestEventORM
from app.database.session import create_db_engine, create_session_factory
from app.recorder.base import RequestFilter
from app.schemas.responses import RequestEvent, RequestEventPage, StatsResponse

_SORT_COLUMNS = {
    "created_at": RequestEventORM.created_at,
    "duration_ms": RequestEventORM.duration_ms,
    "response_status": RequestEventORM.response_status,
    "method": RequestEventORM.method,
    "path": RequestEventORM.path,
}


class SqlRequestStore:
    """Persist request events in a relational database."""

    def __init__(self, database_url: str, engine: Engine | None = None) -> None:
        self._engine = engine or create_db_engine(database_url)
        self._session_factory: sessionmaker[Session] = create_session_factory(self._engine)

    def add(self, event: RequestEvent) -> None:
        row = RequestEventORM(
            request_id=event.request_id,
            created_at=event.created_at,
            method=event.method,
            path=event.path,
            query_params_redacted=event.query_params_redacted,
            headers_redacted=event.headers_redacted,
            source_ip=event.source_ip,
            user_agent=event.user_agent,
            auth_type=event.auth_type,
            auth_present=event.auth_present,
            auth_valid=event.auth_valid,
            auth_error_code=event.auth_error_code,
            response_status=event.response_status,
            duration_ms=event.duration_ms,
            request_bytes=event.request_bytes,
            response_bytes=event.response_bytes,
        )
        with self._session_factory() as session:
            session.add(row)
            session.commit()

    def _apply_filters(self, stmt, f: RequestFilter):
        if f.method:
            stmt = stmt.where(RequestEventORM.method == f.method)
        if f.path:
            stmt = stmt.where(RequestEventORM.path.ilike(f"%{f.path}%"))
        if f.response_status is not None:
            stmt = stmt.where(RequestEventORM.response_status == f.response_status)
        if f.auth_type:
            stmt = stmt.where(RequestEventORM.auth_type == f.auth_type)
        if f.auth_valid is not None:
            stmt = stmt.where(RequestEventORM.auth_valid.is_(f.auth_valid))
        if f.since:
            stmt = stmt.where(RequestEventORM.created_at >= f.since)
        if f.until:
            stmt = stmt.where(RequestEventORM.created_at < f.until)
        return stmt

    def list(self, filters: RequestFilter) -> RequestEventPage:
        f = filters.normalized()
        column = _SORT_COLUMNS[f.sort]
        ordering = column.desc() if f.order == "desc" else column.asc()

        with self._session_factory() as session:
            count_stmt = self._apply_filters(select(func.count()).select_from(RequestEventORM), f)
            total = session.execute(count_stmt).scalar_one()

            rows_stmt = (
                self._apply_filters(select(RequestEventORM), f)
                .order_by(ordering)
                .limit(f.limit)
                .offset(f.offset)
            )
            rows = session.execute(rows_stmt).scalars().all()
            items = [RequestEvent.model_validate(row) for row in rows]

        return RequestEventPage(items=items, total=total, limit=f.limit, offset=f.offset)

    def get(self, request_id: str) -> RequestEvent | None:
        with self._session_factory() as session:
            row = session.get(RequestEventORM, request_id)
            if row is None:
                return None
            return RequestEvent.model_validate(row)

    def clear(self) -> int:
        with self._session_factory() as session:
            total = session.execute(select(func.count()).select_from(RequestEventORM)).scalar_one()
            session.execute(delete(RequestEventORM))
            session.commit()
        return int(total)

    def stats(self) -> StatsResponse:
        with self._session_factory() as session:
            total = session.execute(select(func.count()).select_from(RequestEventORM)).scalar_one()
            evaluated = session.execute(
                select(func.count())
                .select_from(RequestEventORM)
                .where(RequestEventORM.auth_valid.isnot(None))
            ).scalar_one()
            successful = session.execute(
                select(func.count())
                .select_from(RequestEventORM)
                .where(RequestEventORM.auth_valid.is_(True))
            ).scalar_one()

        failed = evaluated - successful
        rate = (successful / evaluated * 100.0) if evaluated else 0.0
        return StatsResponse(
            total_requests=int(total),
            successful_auth=int(successful),
            failed_auth=int(failed),
            auth_success_rate=round(rate, 2),
        )
