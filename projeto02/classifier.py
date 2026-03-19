import json
from llm_client import criar_cliente, obter_modelo


CATEGORIAS = ["Suporte", "Vendas", "Financeiro", "Geral"]


def montar_prompt(mensagem: str) -> list:
    return [
        {
            "role": "system",
            "content": (
                "Você é um classificador de mensagens de clientes.\n"
                f"Classifique a mensagem em apenas uma destas categorias: {', '.join(CATEGORIAS)}.\n"
                "Responda somente em JSON válido, sem texto extra, sem markdown e sem explicações.\n"
                'Formato obrigatório: {"categoria": "NomeDaCategoria"}'
            )
        },
        {
            "role": "user",
            "content": f"Classifique a seguinte mensagem:\n{mensagem}"
        }
    ]


def classificar_mensagem(mensagem: str, temperature: float = 0.2) -> str:
    client = criar_cliente()
    model = obter_modelo()

    response = client.chat.completions.create(
        model=model,
        messages=montar_prompt(mensagem),
        temperature=temperature
    )

    return response.choices[0].message.content.strip()