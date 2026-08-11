from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import get_settings

_PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _resolve_database_url(url: str) -> str:
    if url.startswith("sqlite:///") and not url.startswith("sqlite:////"):
        path = url.replace("sqlite:///", "", 1)
        if not Path(path).is_absolute():
            return "sqlite:///" + (_PROJECT_ROOT / path).as_posix()
    return url


engine = create_engine(
    _resolve_database_url(get_settings().DATABASE_URL),
    connect_args={"check_same_thread": False} if "sqlite" in get_settings().DATABASE_URL else {},
)


class Base(DeclarativeBase):
    pass


SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()