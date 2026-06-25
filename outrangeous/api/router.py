import math

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

SCORES = {}
QUESTIONS = {}
ANSWERS = {}
ACTIVE_QUESTION = None
ROUND_SUMMARY = {
    "question": None,
    "answers": []
}

router = APIRouter()


class NewPlayerRequest(BaseModel):
    name: str


class Score(BaseModel):
    name: str
    score: int


class NewQuestionRequest(BaseModel):
    name: str
    question: str
    answer: float
    logScale: bool


class CurrentQuestion(BaseModel):
    name: str
    question: str


class QuestionListing(BaseModel):
    id: int
    name: str
    question: str


class ResponseTally(BaseModel):
    name: str
    responded: bool


class SubmitAnswerRequest(BaseModel):
    name: str
    low: float
    high: float


@router.post("/new-player")
def new_player(body: NewPlayerRequest) -> dict[str, str]:
    if body.name in SCORES:
        raise HTTPException(
            status_code=409,
            detail=f"The name '{body.name}' is already taken.",
        )
    SCORES[body.name] = 0
    return {"status": "success"}


@router.get("/scores")
def get_scores() -> list[Score]:
    return [Score(name=name, score=score) for name, score in SCORES.items()]


@router.get("/questions")
def get_questions() -> list[QuestionListing]:
    return [
        QuestionListing(
            id=question_id,
            name=data["name"],
            question=data["question"],
        )
        for question_id, data in sorted(QUESTIONS.items())
    ]


@router.post("/new-question")
def new_question(body: NewQuestionRequest) -> dict[str, str]:
    question_id = max(QUESTIONS, default=0) + 1
    QUESTIONS[question_id] = body.model_dump()
    return {"status": "success"}


@router.post("/start-question/{question_id}")
def start_question(question_id: int) -> dict[str, str]:
    global ACTIVE_QUESTION

    if ACTIVE_QUESTION is not None:
        raise HTTPException(
            status_code=409,
            detail="A question is already active.",
        )
    if question_id not in QUESTIONS:
        raise HTTPException(
            status_code=404,
            detail=f"Question {question_id} does not exist.",
        )

    ACTIVE_QUESTION = QUESTIONS.pop(question_id)
    return {"status": "success"}


@router.get("/current-question")
def get_current_question() -> CurrentQuestion:
    if ACTIVE_QUESTION is None:
        raise HTTPException(
            status_code=404,
            detail="No question is currently active.",
        )
    return CurrentQuestion(
        name=ACTIVE_QUESTION["name"],
        question=ACTIVE_QUESTION["question"],
    )


@router.get("/response-tally")
def get_response_tally() -> list[ResponseTally]:
    return [
        ResponseTally(name=name, responded=name in ANSWERS)
        for name in SCORES
    ]


@router.post("/submit-answer")
def submit_answer(body: SubmitAnswerRequest) -> dict[str, str]:
    if body.name in ANSWERS:
        raise HTTPException(
            status_code=409,
            detail=f"'{body.name}' has already submitted an answer.",
        )
    if body.name == ACTIVE_QUESTION["name"]:
        raise HTTPException(
            status_code=409,
            detail=f"'{body.name}' is the questioner and cannot answer.",
        )
    if body.low >= body.high:
        raise HTTPException(
            status_code=400,
            detail="The low answer must be less than the high answer.",
        )
    ANSWERS[body.name] = {"low": body.low, "high": body.high}
    return {"status": "success"}


@router.post("/close-question")
def close_question() -> dict[str, str]:
    global ACTIVE_QUESTION
    global ANSWERS

    if ACTIVE_QUESTION is None:
        raise HTTPException(
            status_code=404,
            detail="No question is currently active.",
        )

    true_answer = ACTIVE_QUESTION["answer"]
    log_scale = ACTIVE_QUESTION["logScale"]

    responses = []
    for name, answer in ANSWERS.items():
        low = answer["low"]
        high = answer["high"]
        contains = low <= true_answer <= high
        width = math.log(high / low) if log_scale else high - low
        responses.append(
            {
                "name": name,
                "low": low,
                "high": high,
                "width": width,
                "correct": contains,
            }
        )

    responses.sort(key=lambda r: (not r["correct"], r["width"]))

    for i, response in enumerate(responses):
        if response["correct"]:
            response["score"] = len(responses) - i
            SCORES[response["name"]] += response["score"]

    ROUND_SUMMARY["question"] = ACTIVE_QUESTION
    ROUND_SUMMARY["answers"] = responses
    ACTIVE_QUESTION = None
    ANSWERS = {}

    return {"status": "success"}


@router.get("/round-status")
def get_round_status() -> str | dict:
    if ACTIVE_QUESTION is not None:
        return "active"
    if ROUND_SUMMARY["question"] is None:
        return "initializing"
    return ROUND_SUMMARY


@router.post("/reset")
def reset() -> dict[str, str]:
    global SCORES, QUESTIONS, ANSWERS, ACTIVE_QUESTION, ROUND_SUMMARY

    SCORES = {}
    QUESTIONS = {}
    ANSWERS = {}
    ACTIVE_QUESTION = None
    ROUND_SUMMARY = {"question": None, "answers": []}

    return {"status": "success"}
