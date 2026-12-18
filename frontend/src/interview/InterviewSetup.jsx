import { useState } from 'react'
import { BriefcaseBusiness, FileText, Upload, Layers3, Play } from 'lucide-react'

const modes = [
  { value: 'resume', label: 'Resume', icon: FileText },
  { value: 'job_description', label: 'Job Description', icon: BriefcaseBusiness },
  { value: 'topic', label: 'Topic', icon: Layers3 },
  { value: 'combined', label: 'Combined', icon: Upload },
]

export default function InterviewSetup({ onStart, onBack, busy, error }) {
  const [interviewType, setInterviewType] = useState('resume')
  const [resumeFile, setResumeFile] = useState(null)
  const [resumeText, setResumeText] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [topics, setTopics] = useState('')
  const [difficulty, setDifficulty] = useState('intermediate')
  const [numberOfQuestions, setNumberOfQuestions] = useState(5)
  const [interviewMode, setInterviewMode] = useState('practice')

  function submit(event) {
    event.preventEvent?.()
    event.preventDefault()
    onStart({ interviewType, resumeFile, resumeText, jobDescription, topics, difficulty, numberOfQuestions, interviewMode })
  }

  return (
    <main className="setup-shell">
      <section className="setup-panel">
        <div className="brand-row">
          {onBack && <button className="interview-back" type="button" onClick={onBack}>Back to HirePulse</button>}
          <div className="brand-mark">H</div>
          <span>HirePulse</span>
        </div>

        <header className="setup-heading">
          <p className="eyebrow">AI Interview</p>
          <h1>Prepare for your next interview</h1>
        </header>

        <form onSubmit={submit}>
          <fieldset>
            <legend>Interview type</legend>
            <div className="mode-grid">
              {modes.map((mode) => {
                const Icon = mode.icon
                return (
                  <button
                    type="button"
                    key={mode.value}
                    className={`mode-card ${interviewType === mode.value ? 'active' : ''}`}
                    onClick={() => setInterviewType(mode.value)}
                  >
                    <Icon size={18} strokeWidth={1.8} />
                    <span>{mode.label}</span>
                  </button>
                )
              })}
            </div>
          </fieldset>

          {(interviewType === 'resume' || interviewType === 'combined') && (
            <div className="field-group">
              <label htmlFor="resume-upload">Resume</label>
              <label className="upload-box" htmlFor="resume-upload">
                <Upload size={20} />
                <span>{resumeFile ? resumeFile.name : 'Upload PDF or DOCX'}</span>
                <input id="resume-upload" type="file" accept=".pdf,.docx,.txt,application/pdf,text/plain" onChange={(event) => setResumeFile(event.target.files[0] || null)} />
              </label>
              <textarea value={resumeText} onChange={(event) => setResumeText(event.target.value)} placeholder="Or paste resume text" rows={4} />
            </div>
          )}

          {(interviewType === 'job_description' || interviewType === 'combined') && (
            <div className="field-group">
              <label htmlFor="jd">Job description</label>
              <textarea id="jd" value={jobDescription} onChange={(event) => setJobDescription(event.target.value)} placeholder="Paste the job description" rows={6} />
            </div>
          )}

          {(interviewType === 'topic' || interviewType === 'combined') && (
            <div className="field-group">
              <label htmlFor="topics">Topics</label>
              <input id="topics" value={topics} onChange={(event) => setTopics(event.target.value)} placeholder="Java, System Design, SQL" />
            </div>
          )}

          <div className="option-row">
            <div className="field-group">
              <label htmlFor="difficulty">Difficulty</label>
              <select id="difficulty" value={difficulty} onChange={(event) => setDifficulty(event.target.value)}>
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>
            <div className="field-group">
              <label htmlFor="count">Questions</label>
              <input id="count" type="number" min="1" max="20" value={numberOfQuestions} onChange={(event) => setNumberOfQuestions(Number(event.target.value))} />
            </div>
          </div>

          <fieldset>
            <legend>Interview mode</legend>
            <div className="segment">
              <button type="button" className={interviewMode === 'practice' ? 'active' : ''} onClick={() => setInterviewMode('practice')}>Practice</button>
              <button type="button" className={interviewMode === 'realistic' ? 'active' : ''} onClick={() => setInterviewMode('realistic')}>Realistic</button>
            </div>
          </fieldset>

          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="primary-button" type="submit" disabled={busy}>
            <Play size={17} fill="currentColor" />
            {busy ? 'Starting interview...' : 'Start interview'}
          </button>
        </form>
      </section>
    </main>
  )
}
