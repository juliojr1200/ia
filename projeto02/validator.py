import json
from classifier import classificar_mensagem, CATEGORIAS


FALLBACK_CATEGORIA = "Geral"


def parse_json_resposta(resposta_texto: str) -> dict:
    """
    Converte a resposta textual da LLM para dict.
    """
    if not isinstance(resposta_texto, str) or not resposta_texto.strip():
        raise ValueError("Resposta vazia ou inválida")

    return json.loads(resposta_texto)


def validar_categoria(dados: dict) -> str:
    """
    Garante que:
    - veio um dict
    - existe a chave 'categoria'
    - categoria está na lista permitida
    """
    if not isinstance(dados, dict):
        raise ValueError("Estrutura inválida: esperado dict")

    if "categoria" not in dados:
        raise ValueError("JSON sem chave 'categoria'")

    categoria = dados["categoria"]

    if not isinstance(categoria, str):
        raise ValueError("Categoria não é string")

    categoria_normalizada = categoria.strip().title()

    if categoria_normalizada not in CATEGORIAS:
        raise ValueError(f"Categoria inválida: {categoria_normalizada}")

    return categoria_normalizada


def fallback_seguro(mensagem: str, motivo: str = "", resposta_bruta: str = "") -> dict:
    """
    Fallback para ambiente de produção quando houver falha.
    """
    return {
        "categoria": FALLBACK_CATEGORIA,
        "valido": False,
        "fallback_usado": True,
        "motivo": motivo,
        "mensagem": mensagem,
        "resposta_bruta": resposta_bruta,
    }


def classificar_com_validacao(mensagem: str, temperature: float = 0.2) -> dict:
    """
    Fluxo completo:
    1. chama a LLM
    2. tenta fazer parse do JSON
    3. valida categoria
    4. se algo falhar, aplica fallback
    """
    resposta_bruta = ""

    try:
        resposta_bruta = classificar_mensagem(mensagem, temperature)
        dados = parse_json_resposta(resposta_bruta)
        categoria = validar_categoria(dados)

        return {
            "categoria": categoria,
            "valido": True,
            "fallback_usado": False,
            "motivo": "",
            "mensagem": mensagem,
            "resposta_bruta": resposta_bruta,
        }

    except json.JSONDecodeError:
        return fallback_seguro(
            mensagem=mensagem,
            motivo="JSON inválido",
            resposta_bruta=resposta_bruta
        )

    except Exception as e:
        return fallback_seguro(
            mensagem=mensagem,
            motivo=str(e),
            resposta_bruta=resposta_bruta
        )