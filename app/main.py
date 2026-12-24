from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.db.session import init_db
from app.routers import auth, episodes, favourites, sections, submissions

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "Backend API for CampusUp, a university podcast concept: browse episodes "
        "by section, search, save favourites, queue episodes, and submit student "
        "stories for admin review."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)

API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(sections.router, prefix=API_PREFIX)
app.include_router(episodes.router, prefix=API_PREFIX)
app.include_router(submissions.router, prefix=API_PREFIX)
app.include_router(favourites.router, prefix=API_PREFIX)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": settings.app_name, "environment": settings.environment}


@app.get("/", tags=["Health"])
def root():
    return {"service": settings.app_name, "docs": "/docs", "health": "/health"}
