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

from sqlalchemy import select
from app.db import AsyncSessionLocal
from app.models import Trap
from app.schemas import TrapOut


@app.get("/traps", response_model=list[TrapOut])
async def list_traps():
    async with AsyncSessionLocal() as session:
        result = await session.scalars(select(Trap).order_by(Trap.id))
        return list(result.all())


@app.get("/traps/{trap_id}", response_model=TrapOut)
async def get_trap(trap_id: int):
    async with AsyncSessionLocal() as session:
        trap = await session.get(Trap, trap_id)
        if not trap:
            raise HTTPException(status_code=404, detail="trap not found")
        return trap


import chess
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import select

from app.db import check_db_connection, AsyncSessionLocal
from app.models import Trap, UserProgress
from app.schemas import TrapOut, TrapStartOut, AttemptIn, AttemptOut, ProgressOut
from app.services.trap_service import get_position_before_trap, check_attempt

app = FastAPI(title="Chess Trap Trainer — Backend")


# --- существующие эндпоинты /healthz, /validate-move, /traps, /traps/{id} ---
# ... (не трогаем)


@app.post("/traps/{trap_id}/start", response_model=TrapStartOut)
async def start_trap(trap_id: int):
    async with AsyncSessionLocal() as session:
        trap = await session.get(Trap, trap_id)
        if not trap:
            raise HTTPException(status_code=404, detail="trap not found")
        try:
            board = get_position_before_trap(trap)
        except ValueError as e:
            raise HTTPException(status_code=500, detail=f"trap data invalid: {e}")
        return TrapStartOut(
            trap_id=trap.id,
            trap_name=trap.name,
            eco=trap.eco,
            side_to_move="white" if board.turn == chess.WHITE else "black",
            fen=board.fen(),
            move_number=trap.trap_ply + 1,
        )


@app.post("/traps/{trap_id}/attempt", response_model=AttemptOut)
async def attempt_trap(trap_id: int, body: AttemptIn):
    async with AsyncSessionLocal() as session:
        trap = await session.get(Trap, trap_id)
        if not trap:
            raise HTTPException(status_code=404, detail="trap not found")

        result = check_attempt(trap, body.move_san)
        if not result["legal"]:
            raise HTTPException(status_code=400, detail=result["error"])

        # --- обновление прогресса, если передан session_id ---
        progress_data = {"attempts": 0, "successes": 0}
        if body.session_id:
            progress = await session.scalar(
                select(UserProgress).where(
                    UserProgress.session_id == body.session_id,
                    UserProgress.trap_id == trap_id,
                )
            )
            if not progress:
                progress = UserProgress(
                    session_id=body.session_id,
                    trap_id=trap_id,
                    attempts=0,
                    successes=0,
                )
                session.add(progress)

            progress.attempts += 1
            if result["correct"]:
                progress.successes += 1
            progress.last_trained_at = datetime.now(timezone.utc)
            await session.commit()
            await session.refresh(progress)
            progress_data = {
                "attempts": progress.attempts,
                "successes": progress.successes,
            }

        return AttemptOut(
            correct=result["correct"],
            correct_move_san=result["expected_move_san"],
            correct_move_uci=result["expected_move_uci"],
            user_move_uci=result["user_move_uci"],
            description=trap.description,
            full_line=trap.moves_san,
            fen_after=result["fen_after"],
            progress=ProgressOut(**progress_data),
        )


@app.get("/traps/{trap_id}/progress", response_model=ProgressOut)
async def get_progress(trap_id: int, session_id: str):
    async with AsyncSessionLocal() as session:
        progress = await session.scalar(
            select(UserProgress).where(
                UserProgress.session_id == session_id,
                UserProgress.trap_id == trap_id,
            )
        )
        if not progress:
            return ProgressOut(attempts=0, successes=0)
        return ProgressOut(attempts=progress.attempts, successes=progress.successes)