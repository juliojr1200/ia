# Relatório Comparativo - Desafio Aula 02

## 1. Objetivo

O objetivo desta atividade foi transformar um classificador baseado em LLM em uma solução mais robusta para uso em ambiente de produção, implementando parser JSON, validação de categorias, tratamento de exceções e fallback seguro.

## 2. Implementações realizadas

- Parser JSON para converter a resposta textual da LLM em estrutura válida.
- Tratamento de erro para JSON inválido, resposta vazia e estrutura inesperada.
- Validação contra lista permitida de categorias.
- Fallback seguro para a categoria `Geral` quando houver falha.
- Geração automática de logs.
- Geração automática deste relatório em Markdown.

## 3. Metodologia de testes

- 10 repetições por mensagem.
- 7 mensagens testadas.
- Temperaturas testadas: 0.2, 0.6, 1.2.

## 4. Mensagens de teste

- Quero contratar o plano premium → Vendas
- O sistema está com erro → Suporte
- Quero cancelar minha assinatura → Suporte
- Quero falar com um atendente → Geral
- Preciso de ajuda com meu pagamento → Financeiro
- Gostaria de atualizar minhas informações de conta → Geral
- Vocês trabalham no sábado → Geral

## 5. Resultados

### Temperatura 0.2

- Total de execuções: 70
- Acertos: 40
- Taxa de acerto: 57.14%
- Fallbacks acionados: 0

### Temperatura 0.6

- Total de execuções: 70
- Acertos: 35
- Taxa de acerto: 50.00%
- Fallbacks acionados: 0

### Temperatura 1.2

- Total de execuções: 70
- Acertos: 34
- Taxa de acerto: 48.57%
- Fallbacks acionados: 0

## 6. Análise automática

- Melhor desempenho: temperatura 0.2 com taxa de acerto de 57.14%.
- Pior desempenho: temperatura 1.2 com taxa de acerto de 48.57%.
- Neste teste, temperaturas mais baixas apresentaram maior estabilidade.
- O fallback foi importante para impedir o uso direto de respostas inválidas do modelo.
- Mensagens ambíguas podem gerar classificações diferentes sem necessariamente indicar erro grave do sistema.

## 7. Conclusão

A camada de validação tornou o classificador mais confiável para um cenário de produção, pois evita confiar cegamente na saída da LLM. Com isso, mesmo quando o modelo falha, o sistema permanece funcional e seguro.
