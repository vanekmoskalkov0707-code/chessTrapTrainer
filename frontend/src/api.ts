const API_BASE = '/api';

export interface Trap {
  id: number;
  name: string;
  eco: string | null;
  side_to_trap: string;
  moves_san: string;
  trap_ply: number;
  description: string;
  source: string | null;
  created_at: string;
}

export interface TrapStart {
  trap_id: number;
  trap_name: string;
  eco: string | null;
  side_to_move: 'white' | 'black';
  fen: string;
  move_number: number;
}

export interface AttemptResponse {
  correct: boolean;
  correct_move_san: string;
  correct_move_uci: string;
  user_move_uci: string;
  description: string;
  full_line: string;
  fen_after: string | null;
  progress: { attempts: number; successes: number };
}

export interface Progress {
  attempts: number;
  successes: number;
}

async function jsonOrThrow<T>(r: Response, what: string): Promise<T> {
  if (!r.ok) {
    const text = await r.text().catch(() => '');
    throw new Error(`${what}: ${r.status} ${text}`);
  }
  return r.json() as Promise<T>;
}

export async function listTraps(): Promise<Trap[]> {
  return jsonOrThrow(await fetch(`${API_BASE}/traps`), 'listTraps');
}

export async function startTrap(trapId: number): Promise<TrapStart> {
  return jsonOrThrow(
    await fetch(`${API_BASE}/traps/${trapId}/start`, { method: 'POST' }),
    'startTrap',
  );
}

export async function attemptTrap(
  trapId: number,
  moveSan: string,
  sessionId: string | null,
): Promise<AttemptResponse> {
  return jsonOrThrow(
    await fetch(`${API_BASE}/traps/${trapId}/attempt`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ move_san: moveSan, session_id: sessionId }),
    }),
    'attemptTrap',
  );
}

export async function getProgress(
  trapId: number,
  sessionId: string,
): Promise<Progress> {
  return jsonOrThrow(
    await fetch(
      `${API_BASE}/traps/${trapId}/progress?session_id=${encodeURIComponent(sessionId)}`,
    ),
    'getProgress',
  );
}

export function getSessionId(): string {
  const key = 'chess_trap_session_id';
  let id = localStorage.getItem(key);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(key, id);
  }
  return id;
}