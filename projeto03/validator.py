import json
from typing import Tuple, Dict, Any


REQUIRED_FIELDS = {"status", "resposta"}
ALLOWED_STATUS = {"sucesso", "não encontrado", "bloqueado", "erro"}


def validate_json(response_text: str) -> Tuple[bool, Dict[str, Any]]:
    try:
        data = json.loads(response_text)
    except json.JSONDecodeError as e:
        raise ValueError(f"Erro ao decodificar JSON: {e}")

    missing = REQUIRED_FIELDS - data.keys()
    if missing:
        raise ValueError(f"Campos obrigatórios ausentes: {', '.join(sorted(missing))}")

    status = data["status"]
    if status not in ALLOWED_STATUS:
        raise ValueError(
            f"Status inválido: '{status}'. Valores permitidos: {', '.join(sorted(ALLOWED_STATUS))}"
        )

    if not isinstance(data["resposta"], str):
        raise ValueError("Campo 'resposta' deve ser string.")

    return True, data