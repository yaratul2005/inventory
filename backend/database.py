from sqlmodel import SQLModel, create_engine, Session

from .config import settings


engine = create_engine(settings.database_url, echo=settings.app_debug, future=True)


def init_db() -> None:
    """Create tables. In real projects, prefer Alembic migrations."""
    SQLModel.metadata.create_all(bind=engine)


def get_session() -> Session:
    with Session(engine) as session:
        yield session


