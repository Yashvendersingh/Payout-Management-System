try:
    from fastapi import FastAPI  # type: ignore[import]
except ImportError as exc:
    raise ImportError(
        "FastAPI is required to run this application. Install it with `pip install fastapi`."
    ) from exc

from database.db import init_db
from routes.api_routes import register_routes

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="Affiliate User Payout Management System",
    description="LLD Implementation of Payout Management for Affiliate Sales",
    version="1.0.0",
    lifespan=lifespan
)

register_routes(app)

from fastapi.responses import RedirectResponse

@app.get("/", include_in_schema=False)
def read_root():
    """Redirect to the API documentation."""
    return RedirectResponse(url="/docs")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
