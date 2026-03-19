import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def criar_cliente():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY não encontrada no .env")

    return OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )


def obter_modelo():
    return os.getenv("MODEL_NAME", "llama-3.1-8b-instant")