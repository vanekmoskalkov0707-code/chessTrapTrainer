from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import chess

from app.db import check_db_connection

app = FastAPI(title="Chess Trap Trainer — Backend")


class MoveRequest(BaseModel):
    fen: str
    move_san: str


@app.get("/healthz")
async def healthz():
    db_ok = await check_db_connection()
    if not db_ok:
        raise HTTPException(status_code=503, detail="database is not reachable")
    return {"status": "ok", "database": "ok"}


@app.post("/validate-move")
async def validate_move(req: MoveRequest):
    try:
        board = chess.Board(req.fen)
    except ValueError:
        raise HTTPException(status_code=400, detail="invalid FEN")

    try:
        # push_san проверяет и синтаксис, и легальность хода[reference:1]
        move = board.push_san(req.move_san)
    except (chess.InvalidMoveError, chess.IllegalMoveError) as e:
        return {
            "legal": False,
            "reason": str(e),
            "move_uci": None,
            "fen_after": None,
        }

    return {
        "legal": True,
        "reason": None,
        "move_uci": move.uci(),
        "fen_after": board.fen(),
    }