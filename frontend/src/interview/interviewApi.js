const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function parseResponse(response) {
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(data.detail || 'The interview request could not be completed')
  }
  return data
}

export async function startInterview(config) {
  const form = new FormData()
  form.append('interview_type', config.interviewType)
  form.append('difficulty', config.difficulty)
  form.append('number_of_questions', String(config.numberOfQuestions))
  form.append('interview_mode', config.interviewMode)
  form.append('resume_text', config.resumeText || '')
  form.append('job_description', config.jobDescription || '')
  form.append('topics', config.topics || '')
  if (config.resumeFile) form.append('resume', config.resumeFile)

  const response = await fetch(`${API_BASE}/api/interview/start`, { method: 'POST', body: form })
  return parseResponse(response)
}

export async function getSession(sessionId) {
  const response = await fetch(`${API_BASE}/api/interview/${encodeURIComponent(sessionId)}`)
  return parseResponse(response)
}

export async function submitAnswer(sessionId, answer) {
  const response = await fetch(`${API_BASE}/api/interview/${encodeURIComponent(sessionId)}/answer`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answer }),
  })
  return parseResponse(response)
}

export async function endInterview(sessionId) {
  const response = await fetch(`${API_BASE}/api/interview/${encodeURIComponent(sessionId)}/end`, { method: 'POST' })
  return parseResponse(response)
}

export async function getReport(sessionId) {
  const response = await fetch(`${API_BASE}/api/interview/${encodeURIComponent(sessionId)}/report`)
  return parseResponse(response)
}
