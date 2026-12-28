import { useEffect, useState } from 'react';
import { listTraps, Trap } from './api';
import { TrapTrainer } from './components/TrapTrainer';

export default function App() {
  const [traps, setTraps] = useState<Trap[] | null>(null);
  const [selectedTrapId, setSelectedTrapId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listTraps()
      .then(setTraps)
      .catch((e) => setError(String(e)));
  }, []);

  if (error) return <div style={{ padding: 20, color: 'crimson' }}>Ошибка: {error}</div>;
  if (!traps) return <div style={{ padding: 20 }}>Загрузка...</div>;

  const selected = traps.find((t) => t.id === selectedTrapId);

  return (
    <div
      style={{
        fontFamily: 'system-ui, sans-serif',
        maxWidth: 1000,
        margin: '0 auto',
        padding: 20,
      }}
    >
      <h1 style={{ marginTop: 0 }}>Chess Trap Trainer</h1>
      {selectedTrapId === null ? (
        <div>
          <h2>Выбери ловушку</h2>
          <ul style={{ listStyle: 'none', padding: 0 }}>
            {traps.map((t) => (
              <li key={t.id} style={{ marginBottom: 8 }}>
                <button
                  onClick={() => setSelectedTrapId(t.id)}
                  style={{ padding: '8px 14px', cursor: 'pointer' }}
                >
                  {t.name}
                  {t.eco && ` (${t.eco})`}
                </button>
              </li>
            ))}
          </ul>
        </div>
      ) : (
        <TrapTrainer
          trapId={selectedTrapId}
          trapName={selected?.name ?? ''}
          onBack={() => setSelectedTrapId(null)}
        />
      )}
    </div>
  );
}