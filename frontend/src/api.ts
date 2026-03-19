/* Centralized API helpers. */

const BASE = import.meta.env.VITE_API_URL ?? '';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API error ${res.status}: ${text}`);
  }
  return res.json() as Promise<T>;
}

/* ── Types ──────────────────────────────────────────────── */

export interface DetectRequest {
  subject: string;
  sender: string;
  body: string;
  urls: string[];
}

export interface DetectResponse {
  label: string;
  score: number;
  explanation: string;
  risk_factors: string[];
}

export interface QuizSample {
  id: number;
  subject: string;
  sender: string;
  body: string;
}

export interface QuizAnswerResponse {
  correct: boolean;
  true_label: string;
  explanation: string;
  tip: string;
}

export interface Stats {
  total_detections: number;
  total_quiz_attempts: number;
  quiz_accuracy_pct: number;
}

/* ── Calls ──────────────────────────────────────────────── */

export const detectEmail = (data: DetectRequest) =>
  request<DetectResponse>('/api/detect', {
    method: 'POST',
    body: JSON.stringify(data),
  });

export const fetchQuizSample = () =>
  request<QuizSample>('/api/quiz-sample');

export const submitQuizAnswer = (sampleId: number, userAnswer: string) =>
  request<QuizAnswerResponse>('/api/quiz-answer', {
    method: 'POST',
    body: JSON.stringify({ sample_id: sampleId, user_answer: userAnswer }),
  });

export const fetchStats = () =>
  request<Stats>('/api/stats');
