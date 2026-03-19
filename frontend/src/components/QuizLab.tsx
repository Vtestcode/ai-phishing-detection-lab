import { useState, useEffect, useCallback } from 'react';
import {
  fetchQuizSample,
  submitQuizAnswer,
  fetchStats,
  type QuizSample,
  type QuizAnswerResponse,
  type Stats,
} from '../api';

function QuizLab() {
  const [sample, setSample] = useState<QuizSample | null>(null);
  const [feedback, setFeedback] = useState<QuizAnswerResponse | null>(null);
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(false);
  const [answering, setAnswering] = useState(false);

  const loadStats = useCallback(async () => {
    try {
      const s = await fetchStats();
      setStats(s);
    } catch {
      /* ignore */
    }
  }, []);

  useEffect(() => {
    loadStats();
  }, [loadStats]);

  const startQuiz = async () => {
    setLoading(true);
    setFeedback(null);
    try {
      const s = await fetchQuizSample();
      setSample(s);
    } catch {
      /* ignore */
    } finally {
      setLoading(false);
    }
  };

  const answer = async (userAnswer: string) => {
    if (!sample) return;
    setAnswering(true);
    try {
      const res = await submitQuizAnswer(sample.id, userAnswer);
      setFeedback(res);
      loadStats();
    } catch {
      /* ignore */
    } finally {
      setAnswering(false);
    }
  };

  return (
    <div>
      {/* Stats bar */}
      {stats && (
        <div className="stats-bar">
          <div className="stat-item">
            <span className="stat-value">{stats.total_detections}</span>
            <span className="stat-label">Emails Scanned</span>
          </div>
          <div className="stat-item">
            <span className="stat-value">{stats.total_quiz_attempts}</span>
            <span className="stat-label">Quiz Attempts</span>
          </div>
          <div className="stat-item">
            <span className="stat-value">{stats.quiz_accuracy_pct}%</span>
            <span className="stat-label">Quiz Accuracy</span>
          </div>
        </div>
      )}

      <div className="card">
        <h2>Awareness Quiz</h2>
        <p style={{ color: 'var(--text-muted)', marginBottom: 16, fontSize: '0.9rem' }}>
          Can you spot the phishing email? Read the email below and decide if it is phishing or safe.
        </p>

        {!sample && !loading && (
          <button className="btn btn-primary" onClick={startQuiz}>
            Start Quiz
          </button>
        )}

        {loading && (
          <div style={{ textAlign: 'center', padding: 32 }}>
            <span className="spinner" />
          </div>
        )}

        {sample && (
          <>
            <div className="email-preview">
              <div className="email-meta">
                <span>
                  <strong>Subject:</strong> {sample.subject}
                </span>
                <span>
                  <strong>From:</strong> {sample.sender}
                </span>
              </div>
              <div className="email-body">{sample.body}</div>
            </div>

            {!feedback && (
              <div className="btn-group">
                <button
                  className="btn btn-phishing"
                  onClick={() => answer('phishing')}
                  disabled={answering}
                >
                  {answering ? <span className="spinner" /> : '⚠'} This is Phishing
                </button>
                <button
                  className="btn btn-safe"
                  onClick={() => answer('benign')}
                  disabled={answering}
                >
                  {answering ? <span className="spinner" /> : '✓'} This is Safe
                </button>
              </div>
            )}

            {feedback && (
              <div
                className={`feedback ${
                  feedback.correct ? 'feedback-correct' : 'feedback-wrong'
                }`}
              >
                <h3>{feedback.correct ? '✓ Correct!' : '✗ Incorrect'}</h3>
                <p>
                  <strong>True label:</strong>{' '}
                  <span
                    style={{
                      color:
                        feedback.true_label === 'phishing'
                          ? 'var(--red)'
                          : 'var(--green)',
                      fontWeight: 600,
                    }}
                  >
                    {feedback.true_label.toUpperCase()}
                  </span>
                </p>
                <p>{feedback.explanation}</p>
                <p style={{ fontStyle: 'italic', marginTop: 8 }}>💡 {feedback.tip}</p>

                <button
                  className="btn btn-primary"
                  style={{ marginTop: 16 }}
                  onClick={startQuiz}
                >
                  Next Question
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default QuizLab;
