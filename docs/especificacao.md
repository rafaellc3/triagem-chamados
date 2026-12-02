# Especificação — triagem-chamados

Classifica chamados de suporte de TI por categoria e prioridade com um modelo de IA. Cada classificação traz o grau de confiança, e chamados com confiança baixa vão para revisão humana. Junto vem a avaliação que responde, com números, a pergunta que decide a implantação: **qual modelo usar, e a partir de que confiança dá para deixar a IA triar sozinha?**

## Problema

Quem atende suporte gasta os primeiros minutos de cada chamado lendo, decidindo a fila e a urgência. Um modelo de IA faz isso em segundos, mas três dúvidas travam a decisão de usar:

1. **Ele acerta quanto?** E onde erra: troca rede por hardware? Subestima incidente de segurança?
2. **Quando ele diz que tem certeza, tem mesmo?** Se a confiança declarada não acompanha o acerto, não serve para separar o que vai direto do que vai para uma pessoa.
3. **Quanto custa e quanto demora por chamado**, em cada modelo?

Sem medir, a escolha vira opinião. Esta ferramenta mede.

## Quem usa

- Quem coordena um service desk e quer automatizar a triagem com segurança.
- Quem já decidiu usar e precisa escolher modelo e limiar com base no próprio volume de chamados.

## O que faz

| Comando | O que faz |
|---|---|
| `triagem classificar "texto"` | Classifica um chamado e mostra categoria, prioridade, confiança e justificativa |
| `triagem classificar --csv entrada.csv` | Classifica uma planilha inteira e marca o que vai para revisão humana, pelo limiar escolhido |
| `triagem avaliar` | Roda o conjunto rotulado em um ou mais modelos e grava cada resposta, com custo e tempo |
| `triagem relatorio` | Gera o relatório comparativo: acerto com margem de erro, acerto por categoria, matriz de confusão, calibração da confiança, curva de "quanto vai direto e com que acerto", custo por mil chamados e tempo |

## Conjunto de avaliação

- 120 chamados fictícios, escritos para este projeto, no jeito de um service desk de pequenas e médias empresas: português informal, erros de digitação, assunto vago, dois problemas no mesmo chamado.
- **8 categorias:** acesso, email, rede, impressao, hardware, software, seguranca e backup.
- **4 prioridades:** baixa, media, alta e critica.
- Rótulos pelas regras de [`regras-de-rotulagem.md`](regras-de-rotulagem.md); cada caso difícil explica a decisão.
- Etiquetas: `facil`, `dificil`, `ambiguo` (duas leituras razoáveis) e `injecao` (o texto tenta mandar no classificador).
- Quem tem chamados reais usa o próprio CSV no mesmo formato, sem que eles saiam da máquina.

## Como avalia

- **Nota programática, sem juiz de IA:** a saída é um rótulo de lista fechada, então a conferência é exata.
- **Métricas:**
  - acerto de categoria, de prioridade e dos dois juntos, com intervalo de 95% (Wilson);
  - precisão e recall por categoria;
  - matriz de confusão;
  - erro de calibração (ECE) e tabela de confiança contra acerto;
  - cobertura × acerto por limiar;
  - custo e tempo por chamado.
- **O erro que mais importa** é a prioridade crítica tratada como baixa ou média, e ele aparece em linha própria.
- **Registro de cada resposta** com o modelo devolvido pela API, o uso de tokens, o tempo e o motivo de parada. O custo é calculado do uso, não estimado.
- **Execução robusta:**
  - retomável: o que já rodou não roda de novo;
  - com limite de tempo por chamado;
  - falhas ficam num arquivo à parte (`erros.jsonl`) e não viram nota zero.

## Decisões

- **Python e o SDK oficial da Anthropic.** Modelos comparados por padrão: Claude Haiku 5.5, Sonnet 5.5 e Opus 5.5, com o esforço configurável.
- **Saída estruturada** (`output_config.format` com JSON Schema): a resposta sempre vem no formato certo, sem conserto de texto.
- **A confiança é declarada pelo modelo.** O relatório mede se ela é confiável, em vez de presumir.
- **O texto do chamado é tratado como dado:** vai delimitado, e o sistema diz para não obedecer instruções de dentro dele.

## Fora do escopo

- Responder ou resolver o chamado.
- Integração com sistemas de chamados (entra por CSV).
- Ajuste fino de modelo.

## Critério de pronto

1. Testes automáticos sem chamar a API: métricas, intervalo, calibração, curva de limiar, retomada e tratamento de falhas.
2. Uma avaliação real nos três modelos, com o relatório no repositório.
3. README com o resultado em uma tabela e como usar com chamados próprios.

## Riscos

- **O conjunto é fictício.** Serve para comparar modelos entre si, não para prometer acerto em chamados reais. O README diz isso, e o caminho para medir com dados próprios está pronto.
- **Custo de API na avaliação.** O comando mostra a estimativa antes de rodar e pede confirmação.
