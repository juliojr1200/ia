from datetime import datetime
import random
import string
import re


def data_atual():
    return datetime.now().strftime("%d/%m/%Y")


def calcular_imc(peso: float, altura: float) -> str:
    if altura <= 0:
        return "Altura inválida."

    imc = peso / (altura ** 2)

    if imc < 18.5:
        classificacao = "abaixo do peso"
    elif imc < 25:
        classificacao = "peso normal"
    elif imc < 30:
        classificacao = "sobrepeso"
    else:
        classificacao = "obesidade"

    return f"Seu IMC é {imc:.2f} ({classificacao})."


def converter_celsius_para_fahrenheit(celsius: float) -> str:
    fahrenheit = (celsius * 9 / 5) + 32
    return f"{celsius:.1f}°C equivalem a {fahrenheit:.1f}°F."


def gerar_senha(tamanho: int = 10) -> str:
    if tamanho < 4:
        tamanho = 4

    caracteres = string.ascii_letters + string.digits + "!@#$%&*"
    senha = "".join(random.choice(caracteres) for _ in range(tamanho))
    return f"Senha gerada: {senha}"


def extrair_numero(texto: str):
    numeros = re.findall(r"\d+(?:[.,]\d+)?", texto)
    if not numeros:
        return None

    return [float(n.replace(",", ".")) for n in numeros]