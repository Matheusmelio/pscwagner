import json
import os

import httpx

from scenarios import SCENARIOS
from schemas import AnalyzeRequest


class AIConfigurationError(Exception):
    pass


class AIServiceError(Exception):
    pass


def _configuration() -> tuple[str, str, str]:
    api_key = os.getenv("AI_API_KEY", "").strip()
    model = os.getenv("AI_MODEL", "").strip()
    base_url = os.getenv(
        "AI_BASE_URL", "https://api.openai.com/v1"
    ).strip().rstrip("/")
    if not api_key or api_key == "sua_chave_aqui" or not model:
        raise AIConfigurationError(
            "Configure AI_API_KEY e AI_MODEL no arquivo backend/.env."
        )
    return api_key, model, base_url


async def analyze_answers(request: AnalyzeRequest) -> dict:
    api_key, model, base_url = _configuration()
    answer_by_id = {answer.scenario_id: answer for answer in request.answers}
    participant_data = [
        {
            "scenario": scenario,
            "risk_level": answer_by_id[scenario["id"]].risk_level,
            "justification": answer_by_id[scenario["id"]].justification,
        }
        for scenario in SCENARIOS
    ]

    system_prompt = """
Você é um educador de percepção de riscos. Analise as respostas com respeito e
linguagem clara. Não faça diagnósticos, não avalie aptidão psicológica e não
trate o resultado como avaliação profissional validada.
Responda somente com JSON válido, sem cercas Markdown, neste formato:
{
  "scenario_analyses": [
    {
      "scenario_id": "id recebido",
      "identified_risks": ["risco mencionado ou identificado"],
      "overlooked_consequences": ["possível consequência não considerada"],
      "preventive_measures": ["medida preventiva"],
      "explanation": "explicação educativa individual"
    }
  ],
  "overall_analysis": "síntese educativa geral, sem pontuação psicológica"
}
Analise os cinco cenários, considerando o nível de risco escolhido e a
justificativa. Diferencie o que a pessoa mencionou do que poderia ter notado.
"""
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": model,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {
                            "role": "user",
                            "content": json.dumps(
                                participant_data, ensure_ascii=False
                            ),
                        },
                    ],
                    "temperature": 0.3,
                },
            )
            response.raise_for_status()
            payload = response.json()
            content = payload["choices"][0]["message"]["content"]
            result = json.loads(content)
    except httpx.HTTPStatusError as exc:
        raise AIServiceError(
            f"O provedor de IA retornou HTTP {exc.response.status_code}."
        ) from exc
    except (httpx.HTTPError, KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise AIServiceError(
            "Não foi possível obter uma análise válida do provedor de IA."
        ) from exc

    if not isinstance(result, dict):
        raise AIServiceError("O provedor de IA retornou uma análise inválida.")
    analyses = result.get("scenario_analyses")
    overall = result.get("overall_analysis")
    expected_ids = {scenario["id"] for scenario in SCENARIOS}
    if not isinstance(analyses, list) or len(analyses) != len(expected_ids):
        raise AIServiceError("O provedor de IA retornou uma análise incompleta.")
    if not isinstance(overall, str) or not overall.strip():
        raise AIServiceError("O provedor de IA retornou uma análise incompleta.")

    required_lists = (
        "identified_risks",
        "overlooked_consequences",
        "preventive_measures",
    )
    received_ids = set()
    for analysis in analyses:
        if not isinstance(analysis, dict):
            raise AIServiceError("O provedor de IA retornou uma análise inválida.")
        scenario_id = analysis.get("scenario_id")
        if (
            not isinstance(scenario_id, str)
            or scenario_id not in expected_ids
            or scenario_id in received_ids
            or not isinstance(analysis.get("explanation"), str)
            or not analysis["explanation"].strip()
            or any(
                not isinstance(analysis.get(key), list)
                or not all(isinstance(item, str) for item in analysis[key])
                for key in required_lists
            )
        ):
            raise AIServiceError("O provedor de IA retornou uma análise inválida.")
        received_ids.add(scenario_id)
    return result
