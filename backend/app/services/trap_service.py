import chess
from app.models import Trap


def get_position_before_trap(trap: Trap) -> chess.Board:
    """Позиция перед ходом-ловушкой (после trap_ply ходов из moves_san)."""
    moves = trap.moves_san.split()
    if trap.trap_ply >= len(moves):
        raise ValueError(
            f"trap_ply={trap.trap_ply} >= len(moves)={len(moves)} for trap {trap.id}"
        )
    board = chess.Board()
    for i in range(trap.trap_ply):
        try:
            board.push_san(moves[i])
        except Exception as e:
            raise ValueError(f"invalid move #{i} '{moves[i]}': {e}")
    return board


def get_expected_move_san(trap: Trap) -> str:
    moves = trap.moves_san.split()
    if trap.trap_ply >= len(moves):
        raise ValueError(f"trap_ply out of range for trap {trap.id}")
    return moves[trap.trap_ply]


def check_attempt(trap: Trap, user_move_san: str) -> dict:
    """
    Сравнивает ход пользователя с эталоном по UCI.

    Возвращает dict:
        legal: bool                  — легален ли ход в текущей позиции
        correct: bool | None         — совпадает ли с эталоном (None если нелегальный)
        expected_move_san: str
        expected_move_uci: str
        user_move_uci: str | None
        fen_after: str | None
        error: str | None
    """
    board = get_position_before_trap(trap)

    expected_san = get_expected_move_san(trap)
    expected_board = board.copy()
    try:
        expected_board.push_san(expected_san)
        expected_uci = expected_board.peek().uci()
    except Exception as e:
        return {
            "legal": False,
            "correct": None,
            "expected_move_san": expected_san,
            "expected_move_uci": "",
            "user_move_uci": None,
            "fen_after": None,
            "error": f"expected move error: {e}",
        }

    try:
        board.push_san(user_move_san)
    except (chess.InvalidMoveError, chess.IllegalMoveError) as e:
        return {
            "legal": False,
            "correct": None,
            "expected_move_san": expected_san,
            "expected_move_uci": expected_uci,
            "user_move_uci": None,
            "fen_after": None,
            "error": str(e),
        }

    user_uci = board.peek().uci()
    is_correct = user_uci == expected_uci

    return {
        "legal": True,
        "correct": is_correct,
        "expected_move_san": expected_san,
        "expected_move_uci": expected_uci,
        "user_move_uci": user_uci,
        "fen_after": board.fen() if is_correct else None,
        "error": None,
    }