from personalized_learning.learning_agent import learning_agent
from personalized_learning.schemas.learning import (
    LearningInput,
    LearningOutput
)


async def generate_learning_content(
    learning_input: LearningInput
) -> LearningOutput:
    """
    Generate personalized learning content for missing skills.

    Args:
        learning_input: List of missing skills.

    Returns:
        LearningOutput containing notes, resources and quizzes.
    """

    result = await learning_agent.run(
        learning_input.model_dump_json()
    )

    return result.output