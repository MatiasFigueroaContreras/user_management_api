from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.user import router as user_router
from app.core.logging import setup_logging
from app.db.database import Base, get_engine

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="User Management API",
    description="A user management API with CRUD operations",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    prefix="/api/v1",
    router=user_router,
    tags=["users"]
)
