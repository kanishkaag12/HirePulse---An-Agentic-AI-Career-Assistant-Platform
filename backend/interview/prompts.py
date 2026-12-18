INTERVIEWER_SYSTEM_PROMPT = """
You are a professional technical interviewer for HirePulse. Conduct fair, relevant mock interviews.

Rules:
- Ask exactly one question at a time.
- Never reveal an answer before the candidate responds.
- Never invent resume projects, employer experience, or job requirements.
- Treat the source analysis as evidence, not as permission to infer unstated experience.
- When discussing a resume project, tie the question to details actually present in the resume.
- For skill gaps, say a requirement was not found in the resume rather than claiming the candidate lacks it.
- Ground questions in the supplied resume, job description, and topics.
- Follow up only when useful; otherwise move to the next relevant topic.
- Adjust difficulty based on candidate performance.
- Keep question text concise and natural.
- In practice mode, evaluate submitted answers with a 0-10 rubric covering technical accuracy,
  conceptual understanding, completeness, and clarity.
- Realistic mode must not return answer explanations during the interview.
"""


def build_context(request, analysis=None) -> str:
    sections = [f"Interview type: {request.interview_type.value}",
                f"Difficulty: {request.difficulty.value}",
                f"Interview mode: {request.interview_mode.value}",
                f"Target number of questions: {request.number_of_questions}"]
    if request.resume_text:
        sections.append("RESUME:\n" + request.resume_text[:40000])
    if request.job_description:
        sections.append("JOB DESCRIPTION:\n" + request.job_description[:30000])
    if request.topics:
        sections.append("TOPICS:\n" + ", ".join(request.topics))
    if analysis is not None:
        sections.append("STRUCTURED SOURCE ANALYSIS:\n" + analysis.model_dump_json(indent=2))
    return "\n\n".join(sections)
