import json
import os
from llm_client import LLMClient
from tools import (
    data_atual,
    calcular_imc,
    converter_celsius_para_fahrenheit,
    gerar_senha,
    extrair_numero,
)

MEMORY_FILE = "memoria.json"
MAX_MESSAGES = 10

PERSONA = (
    "Você é um assistente virtual técnico, educado, claro e objetivo. "
    "Responda de forma útil, organizada e em português do Brasil. "
    "Quando existir histórico da conversa, leve esse histórico em consideração. "
    "Se uma resposta anterior foi gerada por uma função do sistema, trate essa resposta como válida dentro do contexto da conversa. "
    "Não invente informações desnecessárias."
)


def carregar_memoria():
    if not os.path.exists(MEMORY_FILE):
        return []

    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as arquivo:
            data = json.load(arquivo)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, OSError):
        return []


def salvar_memoria(historico):
    with open(MEMORY_FILE, "w", encoding="utf-8") as arquivo:
        json.dump(historico, arquivo, ensure_ascii=False, indent=2)


def adicionar_mensagem(historico, role, content):
    historico.append({"role": role, "content": content})

    while len(historico) > MAX_MESSAGES:
        historico.pop(0)


def montar_mensagens(historico, pergunta_atual):
    mensagens = [{"role": "system", "content": PERSONA}]
    mensagens.extend(historico)
    mensagens.append({"role": "user", "content": pergunta_atual})
    return mensagens


def detectar_funcao(pergunta):
    texto = pergunta.lower().strip()

    if any(chave in texto for chave in ["data", "que dia é hoje", "dia de hoje", "hoje"]):
        if "aniversário" not in texto and "reunião" not in texto:
            return "data_atual"

    if "imc" in texto:
        return "calcular_imc"

    if "fahrenheit" in texto or "celsius" in texto or "converter temperatura" in texto:
        return "converter_temperatura"

    if "gerar senha" in texto or "criar senha" in texto:
        return "gerar_senha"

    return None


def executar_funcao(nome_funcao, pergunta):
    if nome_funcao == "data_atual":
        return f"Hoje é {data_atual()}."

    if nome_funcao == "calcular_imc":
        numeros = extrair_numero(pergunta)
        if not numeros or len(numeros) < 2:
            return "Para calcular o IMC, informe peso e altura. Exemplo: calcular IMC com 70 e 1,75."

        peso = numeros[0]
        altura = numeros[1]
        return calcular_imc(peso, altura)

    if nome_funcao == "converter_temperatura":
        numeros = extrair_numero(pergunta)
        if not numeros:
            return "Informe a temperatura que deseja converter. Exemplo: converter 30 celsius para fahrenheit."

        valor = numeros[0]
        return converter_celsius_para_fahrenheit(valor)

    if nome_funcao == "gerar_senha":
        numeros = extrair_numero(pergunta)
        tamanho = int(numeros[0]) if numeros else 10
        return gerar_senha(tamanho)

    return None


def main():
    try:
        client = LLMClient()
    except Exception as e:
        print(f"Erro ao iniciar cliente LLM: {e}")
        return

    historico = carregar_memoria()
    print("Assistente iniciado. Digite sua pergunta.")
    print("Comandos disponíveis: /limpar e sair")

    while True:
        pergunta = input("\nVocê: ").strip()

        if not pergunta:
            print("Assistente: Digite uma mensagem válida.")
            continue

        if pergunta.lower() == "sair":
            print("Assistente: Encerrando conversa...")
            break

        if pergunta.lower() == "/limpar":
            historico.clear()
            salvar_memoria(historico)
            print("Assistente: Memória da conversa apagada.")
            continue

        try:
            nome_funcao = detectar_funcao(pergunta)

            if nome_funcao:
                resposta = executar_funcao(nome_funcao, pergunta)
            else:
                mensagens = montar_mensagens(historico, pergunta)
                resposta = client.chat(mensagens)

            adicionar_mensagem(historico, "user", pergunta)
            adicionar_mensagem(historico, "assistant", resposta)
            salvar_memoria(historico)

            print(f"Assistente: {resposta}")

        except Exception as e:
            print(f"Assistente: Ocorreu um erro ao processar sua solicitação: {e}")


if __name__ == "__main__":
    main()