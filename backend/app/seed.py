import asyncio
from sqlalchemy import select
from app.db import AsyncSessionLocal
from app.models import Trap

TRAPS = [
    # === Базовые 6 (из Этапа 2) ===
    {
        "name": "Scholar's Mate",
        "eco": "C20",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Bc4 Nc6 Qh5 Nf6 Qxf7#",
        "trap_ply": 6,
        "description": (
            "Классическая детская ловушка. После ...Nf6?? белые ставят мат ферзём на f7. "
            "Защита: 3...g6 или 3...Qe7 вместо 3...Nc6."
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
            "Мат в 2 хода — самая быстрая победа в шахматах. Белые сами ослабили "
            "диагональ h4-e1 ходами f3 и g4."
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
            "Знаменитая жертва ферзя. После ...Bxd1 белые не отыгрывают ферзя, а ставят "
            "мат: Bxf7+, Ke7, Nd5#. Ключ — конь на e5 контролирует d7."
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
            "Ловушка в гамбите Энглунда. После ...Ne7 чёрные готовят ...Bxf2+ с "
            "последующим ...Ng4+, если белые неосторожно возьмут на e7."
        ),
        "source": "classic",
    },

    # === Новые 20 ===
    {
        "name": "Blackburne Shilling Gambit",
        "eco": "C50",
        "side_to_trap": "black",
        "moves_san": "e4 e5 Nf3 Nc6 Bc4 Nd4",
        "trap_ply": 5,
        "description": (
            "Коварный гамбит. Чёрные как бы «даром» отдают пешку e5, но после "
            "Nxe5?? Qg5! белые теряют коня. Правильно — Nxd4 или c3."
        ),
        "source": "classic",
    },
    {
        "name": "Fishing Pole Trap",
        "eco": "C65",
        "side_to_trap": "black",
        "moves_san": "e4 e5 Nf3 Nc6 Bb5 Nf6 O-O Ng4 h3 h5",
        "trap_ply": 9,
        "description": (
            "«Удочка». После h3 чёрные играют h5!, готовя ...Bh2# в случае hxg4. "
            "Белые должны играть Be2 или d4, а не h3."
        ),
        "source": "classic",
    },
    {
        "name": "Magnus Smith Trap",
        "eco": "B70",
        "side_to_trap": "white",
        "moves_san": "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 Nc6 Bc4 g6 Nxc6 bxc6 e5",
        "trap_ply": 14,
        "description": (
            "Ловушка в сицилианской защите. После ...bxc6 белые играют e5!, "
            "вскрывая диагональ на f7 и выигрывая фигуру."
        ),
        "source": "classic",
    },
    {
        "name": "Lasker Trap",
        "eco": "D08",
        "side_to_trap": "black",
        "moves_san": "d4 d5 c4 e5 dxe5 d4 e3 Bb4 Bd2 dxe3",
        "trap_ply": 9,
        "description": (
            "Ловушка Ласкера в контр-гамбите Альбина. После 5...dxe3! если 6.Bxb4, "
            "то exf2+ 7.Ke2 fxg1=N+! и чёрные выигрывают."
        ),
        "source": "classic",
    },
    {
        "name": "Tennison Gambit Trap",
        "eco": "A05",
        "side_to_trap": "white",
        "moves_san": "Nf3 d5 e4 dxe4 Ng5",
        "trap_ply": 4,
        "description": (
            "Гамбит Теннисона. После 3.Ng5 белые угрожают Nxf7 и Bc4, а также "
            "выигрывают пешку e4 обратно. Чёрные должны играть 3...Nf6 или 3...Bf5."
        ),
        "source": "classic",
    },
    {
        "name": "Blackmar-Diemer Halosar Trap",
        "eco": "D00",
        "side_to_trap": "white",
        "moves_san": (
            "d4 d5 e4 dxe4 Nc3 Nf6 f3 exf3 Nxf3 Bg4 h3 Bh5 g4 Bg6 Ne5"
        ),
        "trap_ply": 14,
        "description": (
            "Ловушка Галозара в гамбите Блэкмара-Димера. После 8.Ne5! и 8...e6 "
            "9.h5 чёрный слон на g6 теряется."
        ),
        "source": "classic",
    },
    {
        "name": "Réti-Tartakower Trap",
        "eco": "A09",
        "side_to_trap": "white",
        "moves_san": "Nf3 d5 c4 dxc4 e3 b5 a4 c6 axb5 cxb5 Qf3",
        "trap_ply": 10,
        "description": (
            "Ловушка в гамбите Рети-Тартаковера. После Qf3 белые одновременно "
            "угрожают Qxa8 (ладья!) и Qxf7#."
        ),
        "source": "classic",
    },
    {
        "name": "Danish Gambit Trap",
        "eco": "C21",
        "side_to_trap": "white",
        "moves_san": "e4 e5 d4 exd4 c3 dxc3 Bc4 cxb2 Bxb2",
        "trap_ply": 8,
        "description": (
            "Датский гамбит. После Bxb2 белые threaten Bxf7+ и Qb3 — двойной удар "
            "по f7 и b7. Чёрные должны были играть 4...d5 вместо жадного 4...cxb2."
        ),
        "source": "classic",
    },
    {
        "name": "Philidor-Based Legal Mate",
        "eco": "C41",
        "side_to_trap": "white",
        "moves_san": (
            "e4 e5 Nf3 d6 Bc4 Bg4 Nc3 g6 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#"
        ),
        "trap_ply": 12,
        "description": (
            "Ловушка в стиле Легаля в защите Филидора. Жертва ферзя ...Bxd1 — "
            "белые отвечают Bxf7+, Ke7, Nd5#. Конь на e5 контролирует d7, "
            "поэтому король не может убежать."
        ),
        "source": "classic",
    },
    {
        "name": "Halloween Gambit",
        "eco": "C47",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Nf3 Nc6 Nc3 Nf6 Nxe5 Nxe5 d4",
        "trap_ply": 8,
        "description": (
            "Хэллоуин-гамбит. Белые жертвуют коня за контроль над центром. "
            "После 4...Nxe5 5.d4! у белых перевес в пространстве и атака."
        ),
        "source": "classic",
    },
    {
        "name": "QGD Elephant Trap",
        "eco": "D35",
        "side_to_trap": "black",
        "moves_san": (
            "d4 d5 c4 e6 Nc3 Nf6 Bg5 Nbd7 cxd5 exd5 Nxd5 Nxd5"
        ),
        "trap_ply": 11,
        "description": (
            "«Слоновая» ловушка в ферзевом гамбите. После 6.Nxd5?? Nxd5! 7.Bxd8 "
            "Bb4+ 8.Qd2 Bxd2+ 9.Kxd2 Kxd8 — чёрные выигрывают фигуру."
        ),
        "source": "classic",
    },
    {
        "name": "Traxler Counter-Attack",
        "eco": "C57",
        "side_to_trap": "black",
        "moves_san": "e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 Bc5 Nxf7 Bxf2+",
        "trap_ply": 9,
        "description": (
            "Контр-атака Тракслера против атаки Фрид-Ливер. После жадного 5.Nxf7 "
            "чёрные отвечают 5...Bxf2+!, и атака белых захлёбывается."
        ),
        "source": "classic",
    },
    {
        "name": "Stafford Gambit Bg5 Blunder",
        "eco": "C42",
        "side_to_trap": "black",
        "moves_san": (
            "e4 e5 Nf3 Nf6 Nxe5 Nc6 Nxc6 dxc6 d3 Bc5 Bg5 Nxe4"
        ),
        "trap_ply": 11,
        "description": (
            "Продолжение Stafford Gambit. После 6.Bg5?? чёрные бьют 6...Nxe4!, "
            "выигрывая пешку с атакой на ферзя и слона. Правильно — Be2 или d4."
        ),
        "source": "classic",
    },
    {
        "name": "Ponziani Trap",
        "eco": "C44",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Nf3 Nc6 c3 d5 Qa4 dxe4 Nxe5",
        "trap_ply": 8,
        "description": (
            "Ловушка Понциани. 4.Qa4! атакует и пешку, и коня. После 4...dxe4 "
            "5.Nxe5! белые отыгрывают пешку и получают сильную атаку."
        ),
        "source": "classic",
    },
    {
        "name": "Bishop's Opening Trap",
        "eco": "C24",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Bc4 Nf6 Nf3 Nxe4 Nc3",
        "trap_ply": 6,
        "description": (
            "Ловушка в дебюте слона. После 3...Nxe4 4.Nc3! чёрный конь в ловушке, "
            "а белые получают развитие с темпом. Если 4...Nxc3 5.dxc3 — "
            "у белых опасная инициатива."
        ),
        "source": "classic",
    },
    {
        "name": "Sicilian Wing Gambit",
        "eco": "B20",
        "side_to_trap": "white",
        "moves_san": "e4 c5 b4 cxb4 a3 bxa3 Nxa3",
        "trap_ply": 6,
        "description": (
            "Сицилианский гамбит с фланга. Белые отдают пешку за быструю "
            "мобилизацию: после Nxa3 у них открытая линия a и контроль над центром."
        ),
        "source": "classic",
    },
    {
        "name": "Smith-Morra Gambit",
        "eco": "B21",
        "side_to_trap": "white",
        "moves_san": "e4 c5 d4 cxd4 c3 dxc3 Nxc3",
        "trap_ply": 6,
        "description": (
            "Гамбит Смита-Морры. После Nxc3 белые выигрывают темпы на развитие "
            "и атакуют по линиям c и d. Классика сицилианской защиты."
        ),
        "source": "classic",
    },
    {
        "name": "Vienna Game Copycat Trap",
        "eco": "C27",
        "side_to_trap": "white",
        "moves_san": "e4 e5 Bc4 Bc5 Qh5 Nf6 Qxf7#",
        "trap_ply": 6,
        "description": (
            "Копи-кэт ловушка. Чёрные копируют ход белых (2...Bc5), но после "
            "3.Qh5! и 3...Nf6?? получают мат: 4.Qxf7#. Правильно — 2...Nf6."
        ),
        "source": "classic",
    },
    {
        "name": "Polish Opening Trap",
        "eco": "A00",
        "side_to_trap": "white",
        "moves_san": "b4 e5 Bb2 Bxb4 Bxe5",
        "trap_ply": 4,
        "description": (
            "Польское начало (1.b4). Чёрные жадничают с ...Bxb4, но после Bxe5 "
            "белые отыгрывают пешку и получают лучшую позицию. Правильно — ...d5 или ...e4."
        ),
        "source": "classic",
    },
    {
        "name": "Grob's Attack Trap",
        "eco": "A00",
        "side_to_trap": "white",
        "moves_san": "g4 d5 Bg2 Bxg4 c4 c6 cxd5 cxd5 Qb3",
        "trap_ply": 8,
        "description": (
            "Атака Гроба. После Qb3 белые ставят двойной удар по d5 и b7. "
            "Чёрные не могут защитить обе пешки, и белые отыгрывают материал с темпом."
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