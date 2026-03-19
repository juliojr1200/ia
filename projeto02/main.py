import json
from validator import classificar_com_validacao


def salvar_log(resultado: dict, temperatura: float, execucao: int, esperado: str, arquivo="logs.txt"):
    with open(arquivo, "a", encoding="utf-8") as f:
        f.write(
            f"Temperatura: {temperatura} | "
            f"Execução: {execucao} | "
            f"Mensagem: {resultado['mensagem']} | "
            f"Esperado: {esperado} | "
            f"Categoria: {resultado['categoria']} | "
            f"Válido: {resultado['valido']} | "
            f"Fallback: {resultado['fallback_usado']} | "
            f"Motivo: {resultado['motivo']} | "
            f"Resposta bruta: {resultado['resposta_bruta']}\n"
        )


def gerar_relatorio(resultados, mensagens_teste, repeticoes, arquivo="relatorio.md"):
    melhor = max(resultados, key=lambda x: x["taxa_acerto"])
    pior = min(resultados, key=lambda x: x["taxa_acerto"])

    with open(arquivo, "w", encoding="utf-8") as f:
        f.write("# Relatório Comparativo - Desafio Aula 02\n\n")

        f.write("## 1. Objetivo\n\n")
        f.write(
            "O objetivo desta atividade foi transformar um classificador baseado em LLM "
            "em uma solução mais robusta para uso em ambiente de produção, implementando "
            "parser JSON, validação de categorias, tratamento de exceções e fallback seguro.\n\n"
        )

        f.write("## 2. Implementações realizadas\n\n")
        f.write("- Parser JSON para converter a resposta textual da LLM em estrutura válida.\n")
        f.write("- Tratamento de erro para JSON inválido, resposta vazia e estrutura inesperada.\n")
        f.write("- Validação contra lista permitida de categorias.\n")
        f.write("- Fallback seguro para a categoria `Geral` quando houver falha.\n")
        f.write("- Geração automática de logs.\n")
        f.write("- Geração automática deste relatório em Markdown.\n\n")

        f.write("## 3. Metodologia de testes\n\n")
        f.write(f"- {repeticoes} repetições por mensagem.\n")
        f.write(f"- {len(mensagens_teste)} mensagens testadas.\n")
        f.write(f"- Temperaturas testadas: {', '.join(str(r['temperatura']) for r in resultados)}.\n\n")

        f.write("## 4. Mensagens de teste\n\n")
        for mensagem, esperado in mensagens_teste:
            f.write(f"- {mensagem} → {esperado}\n")
        f.write("\n")

        f.write("## 5. Resultados\n\n")
        for r in resultados:
            f.write(f"### Temperatura {r['temperatura']}\n\n")
            f.write(f"- Total de execuções: {r['total_execucoes']}\n")
            f.write(f"- Acertos: {r['acertos']}\n")
            f.write(f"- Taxa de acerto: {r['taxa_acerto']:.2f}%\n")
            f.write(f"- Fallbacks acionados: {r['fallbacks']}\n\n")

        f.write("## 6. Análise automática\n\n")
        f.write(
            f"- Melhor desempenho: temperatura {melhor['temperatura']} "
            f"com taxa de acerto de {melhor['taxa_acerto']:.2f}%.\n"
        )
        f.write(
            f"- Pior desempenho: temperatura {pior['temperatura']} "
            f"com taxa de acerto de {pior['taxa_acerto']:.2f}%.\n"
        )

        if melhor["temperatura"] < pior["temperatura"]:
            f.write(
                "- Neste teste, temperaturas mais baixas apresentaram maior estabilidade.\n"
            )
        else:
            f.write(
                "- Neste teste, a melhor taxa não ficou na menor temperatura, então o comportamento "
                "do modelo variou conforme as mensagens e o contexto.\n"
            )

        f.write(
            "- O fallback foi importante para impedir o uso direto de respostas inválidas do modelo.\n"
        )
        f.write(
            "- Mensagens ambíguas podem gerar classificações diferentes sem necessariamente indicar "
            "erro grave do sistema.\n\n"
        )

        f.write("## 7. Conclusão\n\n")
        f.write(
            "A camada de validação tornou o classificador mais confiável para um cenário de produção, "
            "pois evita confiar cegamente na saída da LLM. Com isso, mesmo quando o modelo falha, "
            "o sistema permanece funcional e seguro.\n"
        )


mensagens_teste = [
    ("Quero contratar o plano premium", "Vendas"),
    ("O sistema está com erro", "Suporte"),
    ("Quero cancelar minha assinatura", "Suporte"),
    ("Quero falar com um atendente", "Geral"),
    ("Preciso de ajuda com meu pagamento", "Financeiro"),
    ("Gostaria de atualizar minhas informações de conta", "Geral"),
    ("Vocês trabalham no sábado", "Geral"),
]

temperaturas = [0.2, 0.6, 1.2]
repeticoes = 10
resultados_gerais = []


with open("logs.txt", "w", encoding="utf-8") as f:
    f.write("=== LOGS DE EXECUÇÃO ===\n\n")


for temp in temperaturas:
    print("=" * 70)
    print(f"TEMPERATURA: {temp}")
    print("=" * 70)

    total = 0
    acertos = 0
    fallbacks = 0

    for mensagem, esperado in mensagens_teste:
        print(f"\nMensagem: {mensagem}")
        print(f"Esperado: {esperado}")

        for i in range(repeticoes):
            resultado = classificar_com_validacao(mensagem, temp)
            categoria = resultado["categoria"]

            salvar_log(
                resultado=resultado,
                temperatura=temp,
                execucao=i + 1,
                esperado=esperado
            )

            total += 1

            if categoria == esperado:
                acertos += 1

            if resultado["fallback_usado"]:
                fallbacks += 1

            print(
                f"Execução {i + 1:02d} | "
                f"Categoria: {categoria:<10} | "
                f"Válido: {resultado['valido']} | "
                f"Fallback: {resultado['fallback_usado']} | "
                f"Motivo: {resultado['motivo']}"
            )

    taxa_acerto = (acertos / total) * 100 if total else 0

    resultados_gerais.append({
        "temperatura": temp,
        "total_execucoes": total,
        "acertos": acertos,
        "fallbacks": fallbacks,
        "taxa_acerto": taxa_acerto
    })

    print("\nResumo")
    print(f"Total de execuções: {total}")
    print(f"Acertos: {acertos}")
    print(f"Taxa de acerto: {taxa_acerto:.2f}%")
    print(f"Fallbacks acionados: {fallbacks}")
    print("\n")


gerar_relatorio(
    resultados=resultados_gerais,
    mensagens_teste=mensagens_teste,
    repeticoes=repeticoes
)

print("Relatório gerado com sucesso em: relatorio.md")
print("Logs gerados com sucesso em: logs.txt")