import { useEffect, useState } from 'react';
import { Chessboard } from 'react-chessboard';
import { Chess } from 'chess.js';
import {
  attemptTrap,
  AttemptResponse,
  getSessionId,
  startTrap,
  TrapStart,
} from '../api';

interface Props {
  trapId: number;
  trapName: string;
  onBack: () => void;
}

export function TrapTrainer({ trapId, trapName, onBack }: Props) {
  const [start, setStart] = useState<TrapStart | null>(null);
  const [fen, setFen] = useState('');
  const [result, setResult] = useState<AttemptResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setStart(null);
    setResult(null);
    setError(null);
    startTrap(trapId)
      .then((s) => {
        setStart(s);
        setFen(s.fen);
      })
      .catch((e) => setError(String(e)));
  }, [trapId]);

  function onPieceDrop(source: string, target: string): boolean {
    if (busy || result?.correct) return false;

    const chess = new Chess(fen);
    let move;
    try {
      move = chess.move({ from: source, to: target, promotion: 'q' });
    } catch {
      return false;
    }
    if (!move) return false;

    const optimisticFen = chess.fen();
    setFen(optimisticFen);
    setBusy(true);

    attemptTrap(trapId, move.san, getSessionId())
      .then((resp) => {
        setResult(resp);
        if (resp.correct) {
          setFen(resp.fen_after ?? optimisticFen);
        } else {
          setFen(fen); // откат
        }
      })
      .catch((e) => {
        setError(String(e));
        setFen(fen);
      })
      .finally(() => setBusy(false));

    return true;
  }

  function reset() {
    if (!start) return;
    setFen(start.fen);
    setResult(null);
    setError(null);
  }

  if (error) return <div style={{ color: 'crimson' }}>Ошибка: {error}</div>;
  if (!start) return <div>Загрузка ловушки...</div>;

  const sideLabel = start.side_to_move === 'white' ? 'белые' : 'чёрные';

  return (
    <div>
      <button onClick={onBack} style={{ marginBottom: 12 }}>
        ← К списку
      </button>
      <h2 style={{ marginTop: 0 }}>{trapName}</h2>
      <p>
        Ход <strong>{start.move_number}</strong>, играют <strong>{sideLabel}</strong>. Найди
        ход-ловушку.
      </p>

      <div style={{ display: 'flex', gap: 24, flexWrap: 'wrap' }}>
        <div style={{ width: 400 }}>
          <Chessboard
            position={fen}
            onPieceDrop={onPieceDrop}
            boardWidth={400}
            arePiecesDraggable={!busy && !result?.correct}
            autoPromoteToQueen
          />
        </div>

        <div style={{ flex: 1, minWidth: 280 }}>
          {result && (
            <div
              style={{
                padding: 14,
                border: `2px solid ${result.correct ? 'seagreen' : 'crimson'}`,
                borderRadius: 8,
                background: result.correct ? '#e8f5e9' : '#ffebee',
              }}
            >
              <h3 style={{ marginTop: 0 }}>
                {result.correct ? '✅ Верно!' : '❌ Неверно'}
              </h3>
              {!result.correct && (
                <p>
                  Правильный ход: <code>{result.correct_move_san}</code>
                </p>
              )}
              <p>{result.description}</p>
              <p style={{ fontSize: 12, color: '#555' }}>
                Полная линия: <code>{result.full_line}</code>
              </p>
              <p style={{ fontSize: 12, color: '#555' }}>
                Прогресс: {result.progress.successes}/{result.progress.attempts}
              </p>
              {result.correct ? (
                <button onClick={onBack}>К списку</button>
              ) : (
                <button onClick={reset}>Попробовать снова</button>
              )}
            </div>
          )}
          {!result && (
            <p style={{ color: '#666' }}>
              Перетащи фигуру на доске, чтобы сделать ход.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}