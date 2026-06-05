"""
main.py
────────
FastAPI application entry point.

Run:  uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routes import orders, menu

# ── App init ─────────────────────────────────────────────────────────
app = FastAPI(
    title="Restaurant API",
    description=(
        "Fullstack Developer Assessment – Python API\n\n"
        "## Authentication\n"
        "All endpoints require an **X-API-Key** header.\n"
        "Default dev key: `change-me-secret` (set in `.env`)\n\n"
        "## Endpoints\n"
        "- `GET /api/orders` – paginated order list with payment summary\n"
        "- `GET /api/orders/{id}` – full order detail (items + payments)\n"
        "- `GET /api/menu` – full menu tree\n"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS (adjust origins for production) ─────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.APP_ENV == "development" else [],
    allow_methods=["GET"],
    allow_headers=["*"],
)

# ── Global error handler ──────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"status": "error", "message": "Internal server error."},
    )

# ── Routers ───────────────────────────────────────────────────────────
app.include_router(orders.router)
app.include_router(menu.router)


# ── Health check ─────────────────────────────────────────────────────
@app.get("/health", tags=["Health"], include_in_schema=False)
def health():
    return {"status": "ok"}


# ── Root ──────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"], include_in_schema=False)
def root():
    return {
        "message": "Restaurant API is running.",
        "docs": "/docs",
        "redoc": "/redoc",
    }
