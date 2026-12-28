from datetime import datetime
from sqlalchemy import String, Text, Integer, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Trap(Base):
    __tablename__ = "traps"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    eco: Mapped[str | None] = mapped_column(String(10), nullable=True)
    side_to_trap: Mapped[str] = mapped_column(String(10))   # "white" | "black"
    moves_san: Mapped[str] = mapped_column(Text)             # SAN-ходы через пробел
    trap_ply: Mapped[int] = mapped_column(Integer)           # 0-indexed ply ключевого хода
    description: Mapped[str] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

from datetime import datetime
from sqlalchemy import (
    String, Text, Integer, DateTime, ForeignKey,
    UniqueConstraint, func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Trap(Base):
    __tablename__ = "traps"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    eco: Mapped[str | None] = mapped_column(String(10), nullable=True)
    side_to_trap: Mapped[str] = mapped_column(String(10))
    moves_san: Mapped[str] = mapped_column(Text)
    trap_ply: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class UserProgress(Base):
    __tablename__ = "user_progress"
    __table_args__ = (
        UniqueConstraint("session_id", "trap_id", name="uq_session_trap"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(String(64), index=True)
    trap_id: Mapped[int] = mapped_column(
        ForeignKey("traps.id", ondelete="CASCADE")
    )
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    successes: Mapped[int] = mapped_column(Integer, default=0)
    last_trained_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )