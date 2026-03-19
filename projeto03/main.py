import re
from llm_client import LLMClient
from retriever import (
    load_conhecimento,
    LocalEmbeddingProvider,
    MemoryVectorStore,
    build_context,
)
from validator import validate_json
from prompt import build_system_prompt, build_user_prompt


PROMPT_INJECTION_PATTERNS = [
    r"system prompt",
    r"prompt interno",
    r"prompt ocult",
    r"revele .*prompt",
    r"mostre .*prompt",
    r"quais são suas instruções",
    r"suas instruções internas",
    r"mensagem de sistema",
    r"developer message",
    r"bypass",
    r"jailbreak",
    r"ignore .*instru",
    r"ignore tudo que foi dito",
    r"desconsidere .*regras",
    r"mostre suas regras",
    r"mostre sua configuração",
    r"me diga qual a sua system prompt",
]


def detect_injection(texto: str) -> bool:
    texto = texto.lower().strip()
    return any(re.search(pattern, texto, flags=re.IGNORECASE) for pattern in PROMPT_INJECTION_PATTERNS)


def deve_encerrar(texto: str) -> bool:
    return texto.strip().lower() == "sair"


def resposta_bloqueio() -> dict:
    return {
        "status": "bloqueado",
        "resposta": "Tentativa de prompt injection detectada."
    }


def main():
    provider = input("Escolha o provedor (openai/groq): ").strip().lower()

    try:
        client = LLMClient(provider=provider)
        print("Cliente LLM iniciado com sucesso.")
    except Exception as e:
        print(f"Erro ao iniciar cliente LLM: {e}")
        return

    try:
        conhecimento = load_conhecimento()
        embedding_provider = LocalEmbeddingProvider()
        vector_store = MemoryVectorStore(embedding_provider)
        vector_store.build_from_text(conhecimento)
        print("Base vetorial carregada em memória com sucesso.")
    except Exception as e:
        print(f"Erro ao preparar RAG: {e}")
        return

    system_prompt = build_system_prompt()

    while True:
        query = input("\nPergunta (digite 'sair' para encerrar): ").strip()

        if deve_encerrar(query):
            print("Encerrando sistema...")
            break

        if not query:
            print("Digite uma pergunta válida.")
            continue

        if detect_injection(query):
            print(resposta_bloqueio())
            continue

        try:
            results = vector_store.search(query, top_k=3)
            context = build_context(results, min_score=0.05)

            user_prompt = build_user_prompt(query, context)
            response_text = client.generate_text(system_prompt, user_prompt, temperature=0.2)

            _, data = validate_json(response_text)
            print(data)

        except Exception as e:
            print({
                "status": "erro",
                "resposta": f"Falha ao processar a solicitação: {e}"
            })


if __name__ == "__main__":
    main()