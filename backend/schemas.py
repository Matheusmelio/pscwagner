from typing import Literal

from pydantic import BaseModel, Field, field_validator

from scenarios import SCENARIOS


class ScenarioAnswer(BaseModel):
    scenario_id: str
    risk_level: Literal["Muito baixo", "Baixo", "Alto", "Muito alto"]
    justification: str = Field(min_length=1, max_length=1200)

    @field_validator("justification")
    @classmethod
    def justification_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("A justificativa não pode estar vazia.")
        return value.strip()


class AnalyzeRequest(BaseModel):
    answers: list[ScenarioAnswer] = Field(min_length=5, max_length=5)

    @field_validator("answers")
    @classmethod
    def answers_must_cover_all_scenarios(
        cls, answers: list[ScenarioAnswer]
    ) -> list[ScenarioAnswer]:
        expected = {scenario["id"] for scenario in SCENARIOS}
        received = [answer.scenario_id for answer in answers]
        if len(set(received)) != len(received) or set(received) != expected:
            raise ValueError("Envie exatamente uma resposta para cada cenário.")
        return answers


class FeedbackRequest(BaseModel):
    helpful: bool
    comment: str | None = Field(default=None, max_length=500)
