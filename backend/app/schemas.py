from datetime import datetime
from pydantic import BaseModel, ConfigDict


class TrapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    eco: str | None
    side_to_trap: str
    moves_san: str
    trap_ply: int
    description: str
    source: str | None
    created_at: datetime

class TrapStartOut(BaseModel):
    trap_id: int
    trap_name: str
    eco: str | None
    side_to_move: str          # "white" | "black"
    fen: str
    move_number: int           # 1-indexed номер хода в партии (trap_ply + 1)


class AttemptIn(BaseModel):
    session_id: str | None = None
    move_san: str


class ProgressOut(BaseModel):
    attempts: int
    successes: int


class AttemptOut(BaseModel):
    correct: bool
    correct_move_san: str
    correct_move_uci: str
    user_move_uci: str
    description: str
    full_line: str
    fen_after: str | None      # None если ход неверный
    progress: ProgressOut