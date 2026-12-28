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