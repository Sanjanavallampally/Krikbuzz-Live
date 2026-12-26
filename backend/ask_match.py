from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.simulator import score
from backend.ai_features import ask_match_question

router = APIRouter(
    prefix="/ask-match",
    tags=["Ask the Match AI"]
)


class MatchQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@router.post("/")
def ask_match(data: MatchQuestion):

    answer = ask_match_question(
        data.question,
        score
    )

    return {
        "question": data.question,
        "answer": answer,
        "current_score": f"{score['runs']}/{score['wickets']}",
        "overs": f"{score['overs']}.{score['balls']}"
    }