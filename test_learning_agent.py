import asyncio

from personalized_learning.learning_service import generate_learning_content
from personalized_learning.schemas.learning import LearningInput


async def main():

    learning_input = LearningInput(
        missing_skills=[
            "Docker",
            "Redis",
            "AWS"
        ]
    )

    print("\nGenerating personalized learning content...\n")

    result = await generate_learning_content(learning_input)

    print("\n========== LEARNING NOTES ==========\n")

    for note in result.notes:
        print(f"Skill: {note.skill}")
        print(f"Topic: {note.topic}")
        print(f"Explanation: {note.explanation}")
        print(f"Key Points: {note.key_points}")
        print(f"Examples: {note.examples}")
        print("-" * 50)

    print("\n========== LEARNING RESOURCES ==========\n")

    for resource in result.resources:
        print(f"Skill: {resource.skill}")
        print(f"Title: {resource.title}")
        print(f"Type: {resource.resource_type}")
        print(f"URL: {resource.url}")
        print(f"Description: {resource.description}")
        print("-" * 50)

    print("\n========== QUIZ QUESTIONS ==========\n")

    for quiz in result.quizzes:
        print(f"Skill: {quiz.skill}")
        print(f"Question: {quiz.question}")
        print(f"Options: {quiz.options}")
        print(f"Correct Answer: {quiz.correct_answer}")
        print(f"Explanation: {quiz.explanation}")
        print("-" * 50)


if __name__ == "__main__":
    asyncio.run(main())