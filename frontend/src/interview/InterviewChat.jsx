import { useState } from 'react'
import { Send, Square } from 'lucide-react'

export default function InterviewChat({ session, onAnswer, onEnd, onBack, busy }) {
  const [answer, setAnswer] = useState('')
  const completed = session.completed_questions?.length || 0
  const total = session.request.number_of_questions
  const progress = Math.min(100, (completed / total) * 100)

  function submit(event) {
    event.preventDefault()
    if (!answer.trim() || busy) return
    onAnswer(answer.trim())
    setAnswer('')
  }

  return (
    <main className="chat-shell">
      <header className="chat-header">
        <div className="brand-row">
          {onBack && <button className="interview-back" type="button" onClick={onBack}>Back</button>}
          <div className="brand-mark">H</div>
          <span>HirePulse Interview</span>
        </div>
        <button className="end-button" type="button" onClick={onEnd} disabled={busy}>
          <Square size={13} fill="currentColor" /> End interview
        </button>
      </header>

      <div className="progress-area">
        <div className="progress-copy"><span>Question {Math.min(completed + 1, total)} of {total}</span><strong>{completed}/{total} answered</strong></div>
        <div className="progress-track"><div style={{ width: `${progress}%` }} /></div>
      </div>

      <section className="conversation" aria-live="polite">
        {session.conversation_history.map((turn, index) => (
          <div key={`${turn.created_at || index}-${index}`} className={`turn ${turn.role}`}>
            <div className="turn-label">{turn.role === 'interviewer' ? 'Interviewer' : 'You'}</div>
            <div className="turn-bubble">{turn.content}</div>
            {turn.evaluation && (
              <div className="feedback-inline">
                <div className="feedback-score">
                  <span>Score</span>
                  <div className="score"><strong>{turn.evaluation.score}</strong><span>/10</span></div>
                </div>
                {turn.evaluation.strengths?.length > 0 && (
                  <div className="feedback-block">
                    <b>Strengths</b>
                    <p>{turn.evaluation.strengths.join(', ')}</p>
                  </div>
                )}
                {turn.evaluation.missing_points?.length > 0 && (
                  <div className="feedback-block">
                    <b>To improve</b>
                    <p>{turn.evaluation.missing_points.join(', ')}</p>
                  </div>
                )}
                {turn.evaluation.correct_answer && (
                  <div className="feedback-block correct-answer">
                    <b>Correct answer</b>
                    <p>{turn.evaluation.correct_answer}</p>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
        {busy && <div className="turn interviewer"><div className="turn-label">Interviewer</div><div className="typing"><i /><i /><i /></div></div>}
      </section>

      <form className="answer-bar" onSubmit={submit}>
        <textarea
          value={answer}
          onChange={(event) => setAnswer(event.target.value)}
          placeholder="Type your answer..."
          rows={3}
          disabled={busy || session.session_status === 'completed'}
        />
        <button type="submit" disabled={busy || !answer.trim() || session.session_status === 'completed'} aria-label="Submit answer">
          <Send size={18} />
        </button>
      </form>
    </main>
  )
}
