import { useState } from 'react';
import { detectEmail, type DetectResponse } from '../api';

function EmailChecker() {
  const [subject, setSubject] = useState('');
  const [sender, setSender] = useState('');
  const [body, setBody] = useState('');
  const [urls, setUrls] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DetectResponse | null>(null);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const urlList = urls
        .split(',')
        .map((u) => u.trim())
        .filter(Boolean);
      const res = await detectEmail({ subject, sender, body, urls: urlList });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setLoading(false);
    }
  };

  const scorePct = result ? Math.round(result.score * 100) : 0;

  const scoreColor = (score: number) => {
    if (score >= 0.7) return 'var(--red)';
    if (score >= 0.4) return 'var(--yellow)';
    return 'var(--green)';
  };

  return (
    <div>
      <div className="card">
        <h2>Check an Email</h2>
        <form onSubmit={handleSubmit}>
          <label htmlFor="subject">Subject</label>
          <input
            id="subject"
            type="text"
            placeholder="e.g. Urgent: Verify your account"
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            required
          />

          <label htmlFor="sender">Sender Email</label>
          <input
            id="sender"
            type="text"
            placeholder="e.g. security@paypal-support.xyz"
            value={sender}
            onChange={(e) => setSender(e.target.value)}
            required
          />

          <label htmlFor="body">Email Body</label>
          <textarea
            id="body"
            placeholder="Paste the email body (HTML or plain text) ..."
            value={body}
            onChange={(e) => setBody(e.target.value)}
            required
          />

          <label htmlFor="urls">URLs (comma‑separated, optional)</label>
          <input
            id="urls"
            type="text"
            placeholder="http://example.com/login, http://other.xyz/verify"
            value={urls}
            onChange={(e) => setUrls(e.target.value)}
          />

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? <span className="spinner" /> : null}
            {loading ? 'Analyzing...' : 'Check for Phishing'}
          </button>
        </form>
      </div>

      {error && (
        <div className="card" style={{ borderColor: 'var(--red)' }}>
          <p style={{ color: 'var(--red)' }}>{error}</p>
        </div>
      )}

      {result && (
        <div className="card result-card">
          <div className="result-header">
            <span
              className={`result-badge ${
                result.label === 'phishing' ? 'badge-phishing' : 'badge-benign'
              }`}
            >
              {result.label === 'phishing' ? '⚠ Phishing' : '✓ Benign'}
            </span>
          </div>

          <div className="score-bar-container">
            <div className="score-bar-label">
              <span>Risk Score</span>
              <span style={{ color: scoreColor(result.score), fontWeight: 700 }}>
                {scorePct}%
              </span>
            </div>
            <div className="score-bar">
              <div
                className="score-fill"
                style={{
                  width: `${scorePct}%`,
                  background: scoreColor(result.score),
                }}
              />
            </div>
          </div>

          <h3 style={{ fontSize: '0.95rem', marginBottom: 8, color: 'var(--text-muted)' }}>
            Explanation
          </h3>
          <p style={{ marginBottom: 16, fontSize: '0.93rem' }}>{result.explanation}</p>

          {result.risk_factors.length > 0 && (
            <>
              <h3 style={{ fontSize: '0.95rem', marginBottom: 8, color: 'var(--text-muted)' }}>
                Risk Factors
              </h3>
              <ul className="risk-factors">
                {result.risk_factors.map((rf, i) => (
                  <li key={i}>{rf}</li>
                ))}
              </ul>
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default EmailChecker;
