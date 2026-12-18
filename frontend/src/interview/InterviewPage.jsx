import { useEffect, useState } from 'react'
import InterviewSetup from './InterviewSetup.jsx'
import InterviewChat from './InterviewChat.jsx'
import InterviewReport from './InterviewReport.jsx'
import { startInterview, getSession, submitAnswer, endInterview, getReport } from './interviewApi.js'

const SESSION_KEY = 'hirepulse_interview_session'

export default function InterviewPage({ onBack }) {
  const [session, setSession] = useState(null)
  const [report, setReport] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const sessionId = sessionStorage.getItem(SESSION_KEY)
    if (!sessionId) return
    getSession(sessionId)
      .then((saved) => {
        setSession(saved)
        if (saved.session_status === 'completed') return getReport(sessionId)
      })
      .then((savedReport) => { if (savedReport) setReport(savedReport) })
      .catch(() => sessionStorage.removeItem(SESSION_KEY))
  }, [])

  async function handleStart(config) {
    setBusy(true)
    setError('')
    try {
      const created = await startInterview(config)
      sessionStorage.setItem(SESSION_KEY, created.session_id)
      setSession(created)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleAnswer(answer) {
    setBusy(true)
    setError('')
    try {
      const updated = await submitAnswer(session.session_id, answer)
      setSession(updated)
      if (updated.session_status === 'completed') {
        const ended = await getReport(session.session_id)
        setReport(ended)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleEnd() {
    setBusy(true)
    setError('')
    try {
      const result = await endInterview(session.session_id)
      setReport(result.report)
      setSession((current) => current ? { ...current, session_status: 'completed', current_question: null } : current)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  function handleRestart() {
    sessionStorage.removeItem(SESSION_KEY)
    setSession(null)
    setReport(null)
    setError('')
  }

  if (report) return <InterviewReport report={report} onRestart={handleRestart} onBack={onBack} />
  if (session) return <InterviewChat session={session} onAnswer={handleAnswer} onEnd={handleEnd} onBack={onBack} busy={busy} />
  return <InterviewSetup onStart={handleStart} onBack={onBack} busy={busy} error={error} />
}
