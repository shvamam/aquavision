import os
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import JSON, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATA_DIR = Path(os.getenv("DATA_DIR", Path(__file__).resolve().parent.parent / "outputs"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
# Pindah ke PostgreSQL: cukup ubah DATABASE_URL (dan pasang driver-nya)
engine = create_engine(os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'aquavision.db'}"))
Session = sessionmaker(engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

class Analysis(Base):
    __tablename__ = "analyses"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    created_at: Mapped[str] = mapped_column(default=lambda: datetime.now(timezone.utc).isoformat())
    result: Mapped[dict] = mapped_column(JSON)

Base.metadata.create_all(engine)
