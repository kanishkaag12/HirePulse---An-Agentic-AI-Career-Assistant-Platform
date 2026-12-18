import { RotateCcw, TrendingUp } from 'lucide-react'

export default function InterviewReport({ report, onRestart, onBack }) {
  return (
    <main className="report-shell">
      <section className="report-panel">
        <header className="report-header">
          <div className="brand-row">{onBack && <button className="interview-back" type="button" onClick={onBack}>Back to HirePulse</button>}<div className="brand-mark">H</div><span>HirePulse</span></div>
          <button className="secondary-button" type="button" onClick={onRestart}><RotateCcw size={15} /> Restart</button>
        </header>

        <div className="score-overview">
          <div className="score-ring"><strong>{report.overall_score}</strong><span>/10</span></div>
          <div><p className="eyebrow">Interview complete</p><h1>{report.overall_score >= 8 ? 'Strong performance' : report.overall_score >= 6 ? 'Solid foundation' : 'More preparation needed'}</h1></div>
        </div>

        <div className="report-grid">
          <article>
            <h2>Strong areas</h2>
            {report.strengths?.length ? <ul>{report.strengths.map((item, index) => <li key={index}>{item}</li>)}</ul> : <p>No strong areas recorded.</p>}
          </article>
          <article>
            <h2>Areas to improve</h2>
            {report.weaknesses?.length ? <ul>{report.weaknesses.map((item, index) => <li key={index}>{item}</li>)}</ul> : <p>No major gaps recorded.</p>}
          </article>
        </div>

        <article className="topic-performance">
          <h2><TrendingUp size={18} /> Topic performance</h2>
          {Object.entries(report.topic_wise_performance || {}).map(([topic, score]) => (
            <div className="topic-row" key={topic}><div><span>{topic}</span><strong>{score}/10</strong></div><div className="topic-track"><div style={{ width: `${score * 10}%` }} /></div></div>
          ))}
        </article>

        {report.improvement_suggestions?.length > 0 && (
          <article className="suggestions"><h2>Recommended improvements</h2><ol>{report.improvement_suggestions.map((item, index) => <li key={index}>{item}</li>)}</ol></article>
        )}
      </section>
    </main>
  )
}
