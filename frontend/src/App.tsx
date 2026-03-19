import { useState } from 'react';
import EmailChecker from './components/EmailChecker';
import QuizLab from './components/QuizLab';

type Tab = 'checker' | 'quiz';

function App() {
  const [tab, setTab] = useState<Tab>('checker');

  return (
    <>
      <h1>
        <span>AI</span> Phishing Detection Lab
      </h1>
      <p className="subtitle">
        Detect phishing emails with ML &amp; sharpen your skills in the awareness quiz.
      </p>

      <div className="tabs">
        <button
          className={`tab ${tab === 'checker' ? 'active' : ''}`}
          onClick={() => setTab('checker')}
        >
          Email Checker
        </button>
        <button
          className={`tab ${tab === 'quiz' ? 'active' : ''}`}
          onClick={() => setTab('quiz')}
        >
          Awareness Quiz
        </button>
      </div>

      {tab === 'checker' ? <EmailChecker /> : <QuizLab />}
    </>
  );
}

export default App;
