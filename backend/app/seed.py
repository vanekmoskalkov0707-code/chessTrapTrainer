import asyncio
from sqlalchemy import select
from app.db import AsyncSessionLocal
from app.models import Trap

TRAPS = [
    {
        "name": "Scholar's Mate",
        "eco": "C20",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Bc4 Nc6 Qh5 Nf6 Qxf7#",
        "trap_ply": 6,
        "description": (
            "Классическая детская ловушка. После ...Nf6?? белые ставят мат ферзём на f7. "
            "Защита от ловушки: 3...g6 или 3...Qe7 вместо 3...Nc6."
        ),
        "source": "classic",
    },
    {
        "name": "Fool's Mate",
        "eco": "A00",
        "side_to_trap": "black",
        "moves_san": "f3 e5 g4 Qh4#",
        "trap_ply": 3,
        "description": (
            "Мате в 2 хода — самая быстрая победа в шахматах. Белые сами ослабили диагональ "
            "h4-e1 ходами f3 и g4, и ферзь чёрных ставит мат на h4."
        ),
        "source": "classic",
    },
    {
        "name": "Légal's Mate",
        "eco": "C41",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#",
        "trap_ply": 12,
        "description": (
            "Знаменитая жертва ферзя. После ...Bxd1 белые не отыгрывают ферзя, а ставят мат: "
            "Bxf7+, Ke7, Nd5#."
        ),
        "source": "classic",
    },
    {
        "name": "Fried Liver Attack",
        "eco": "C57",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5 Nxf7",
        "trap_ply": 10,
        "description": (
            "Атака Фрид-Ливер. После 5...Nxd5 белые жертвуют коня на f7, выигрывая темп "
            "и разрушая королевский фланг соперника."
        ),
        "source": "classic",
    },
    {
        "name": "Stafford Gambit",
        "eco": "C42",
        "side_to_trap": "black",
        "moves_san": "e4 e5 Nf3 Nf6 Nxe5 Nc6",
        "trap_ply": 5,
        "description": (
            "Гамбит Стаффорда. После ...Nc6 чёрные создают угрозу ...Nxe5 и ...Nxe4 с "
            "разрушительной инициативой. Белые должны играть Nxc6, а не защищать коня."
        ),
        "source": "classic",
    },
    {
        "name": "Englund Gambit Trap",
        "eco": "A40",
        "side_to_trap": "black",
        "moves_san": "d4 e5 dxe5 Bc5 Nf3 d6 exd6 Ne7",
        "trap_ply": 7,
        "description": (
            "Ловушка в гамбите Энглунда. После ...Ne7 чёрные готовят ...Bxf2+ с последующим "
            "...Ng4+, если белые неосторожно возьмут на e7."
        ),
        "source": "classic",
    },
]


async def main() -> None:
    inserted, skipped = 0, 0
    async with AsyncSessionLocal() as session:
        for trap_data in TRAPS:
            exists = await session.scalar(
                select(Trap).where(Trap.name == trap_data["name"])
            )
            if exists:
                print(f"skip:   {trap_data['name']}")
                skipped += 1
                continue
            session.add(Trap(**trap_data))
            print(f"insert: {trap_data['name']}")
            inserted += 1
        await session.commit()
    print(f"\nDone: {inserted} inserted, {skipped} skipped.")


if __name__ == "__main__":
    asyncio.run(main())