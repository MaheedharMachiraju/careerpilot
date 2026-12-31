from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from psycopg import Connection

from app.db.session import get_db, pool

from app.api.v1.applications import router as applications_router
from app.api.v1.applications import router as applications_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.resumes import router as resumes_router
@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    pool.open()
    try:
        yield
    finally:
        pool.close()


app = FastAPI(title="CareerPilot API", lifespan=lifespan)

app.include_router(applications_router)
app.include_router(resumes_router)
app.include_router(dashboard_router)

app.include_router(applications_router)

@app.get("/api/v1/health")
def health_check(conn: Connection = Depends(get_db)) -> dict[str, str]:
    conn.execute("SELECT 1")
    return {"status": "ok"}