from collections import defaultdict

from .schemas import AnswerEvaluation, InterviewReport, InterviewSession


def build_report(session: InterviewSession) -> InterviewReport:
    evaluations = session.answered_evaluations
    scores = [evaluation.score for evaluation in evaluations]
    overall = round(sum(scores) / len(scores), 1) if scores else 0.0

    strengths = []
    weaknesses = []
    for evaluation in evaluations:
        for item in evaluation.strengths:
            if item not in strengths:
                strengths.append(item)
        for item in evaluation.missing_points:
            if item not in weaknesses:
                weaknesses.append(item)

    topic_scores = defaultdict(list)
    for question, evaluation in zip(session.completed_questions, evaluations):
        topic_scores[question.topic].append(evaluation.score)
    topic_performance = {
        topic: round(sum(values) / len(values), 1)
        for topic, values in topic_scores.items()
    }

    improvements = []
    recommended = []
    for evaluation in evaluations:
        if evaluation.suggested_improvement not in improvements:
            improvements.append(evaluation.suggested_improvement)
    for topic, score in topic_performance.items():
        if score < 7.0:
            recommended.append(topic)

    return InterviewReport(
        overall_score=overall,
        total_questions=session.request.number_of_questions,
        answered_questions=len(evaluations),
        strengths=strengths[:8],
        weaknesses=weaknesses[:8],
        topic_wise_performance=topic_performance,
        improvement_suggestions=improvements[:10],
        recommended_topics=recommended[:8],
    )
