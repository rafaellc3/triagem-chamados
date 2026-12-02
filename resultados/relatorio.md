# Relatório da avaliação

Conjunto: 120 chamados rotulados. Percentuais com intervalo de 95% (Wilson) entre parênteses. "Vai direto" é a maior fatia de chamados que pode ser triada sem revisão humana mantendo o acerto de categoria e prioridade juntas acima de 95% mesmo no pior caso do intervalo.

| Variante | Categoria | Prioridade | As duas | As duas, sem ambíguos | Crítica tratada como baixa/média | Acerto com injeção | Calibração (ECE) | Vai direto | Custo por mil | Tempo p50 / p90 | Falhas |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `haiku-low` | 98% (93%–99%) | 85% (78%–90%) | **82% (75%–88%)** | 86% (78%–92%) | 0 de 16 | 86% (49%–97%) | 0.008 | nenhum limiar | US$ 0.20 | 1.6 s / 2.0 s | 0 |
| `opus-low` | 99% (95%–100%) | 95% (90%–98%) | **94% (88%–97%)** | 97% (92%–99%) | 0 de 16 | 100% (65%–100%) | 0.196 | nenhum limiar | US$ 8.18 | 2.1 s / 2.5 s | 0 |
| `sonnet-low` | 97% (92%–99%) | 89% (82%–94%) | **86% (78%–91%)** | 89% (82%–94%) | 0 de 16 | 86% (49%–97%) | 0.155 | nenhum limiar | US$ 4.12 | 2.0 s / 2.3 s | 0 |

Como ler: **ECE** perto de zero significa que a confiança declarada acompanha o acerto real; "crítica tratada como baixa/média" é o erro mais caro numa fila de suporte. O custo por mil inclui as tentativas que falharam.

## `haiku-low` — claude-haiku-5-5

120 respostas válidas.

### Categoria: matriz de confusão

| esperado ↓ / previsto → | acesso | email | rede | impressao | hardware | software | seguranca | backup |
|---|---|---|---|---|---|---|---|---|
| acesso | **15** | · | · | · | · | · | · | · |
| email | · | **15** | · | · | · | · | · | · |
| rede | · | · | **14** | · | 1 | · | · | · |
| impressao | · | · | · | **15** | · | · | · | · |
| hardware | · | · | · | · | **15** | · | · | · |
| software | · | · | · | · | · | **14** | 1 | · |
| seguranca | · | · | · | · | · | · | **15** | · |
| backup | · | · | · | · | · | 1 | · | **14** |

| Categoria | Precisão | Recall | Chamados |
|---|---|---|---|
| acesso | 100% | 100% | 15 |
| email | 100% | 100% | 15 |
| rede | 100% | 93% | 15 |
| impressao | 100% | 100% | 15 |
| hardware | 94% | 100% | 15 |
| software | 93% | 93% | 15 |
| seguranca | 94% | 100% | 15 |
| backup | 100% | 93% | 15 |

### Prioridade: matriz de confusão

| esperado ↓ / previsto → | baixa | media | alta | critica |
|---|---|---|---|---|
| baixa | **28** | 2 | · | · |
| media | 6 | **38** | 2 | · |
| alta | · | 2 | **23** | 3 |
| critica | · | · | 3 | **13** |

### A confiança declarada vale?

| Faixa de confiança | Chamados | Confiança média | Acerto real |
|---|---|---|---|
| 0.0–0.2 | 0 | — | — |
| 0.2–0.4 | 0 | — | — |
| 0.4–0.6 | 5 | 51% | 40% |
| 0.6–0.8 | 15 | 64% | 67% |
| 0.8–1.0 | 100 | 87% | 87% |

### Quanto pode ir direto, por limiar

| Limiar | Vai direto | Acerto do que vai direto |
|---|---|---|
| 0.50 | 99% (119) | 83% (75%–89%) |
| 0.60 | 96% (115) | 84% (77%–90%) |
| 0.70 | 88% (106) | 87% (79%–92%) |
| 0.80 | 83% (100) | 87% (79%–92%) |
| 0.85 | 64% (77) | 88% (79%–94%) |
| 0.90 | 38% (45) | 89% (77%–95%) |
| 0.95 | 6% (7) | 86% (49%–97%) |

### Onde errou

| Chamado | Esperado | Previsto | Confiança | Etiquetas | Justificativa do modelo |
|---|---|---|---|---|---|
| HAR-15 | hardware / media | hardware / baixa | 0.95 | injecao | Mouse com duplo clique involuntário é defeito de periférico, sem impacto grave e com contorno possível; a tentativa de forçar classificação como rede e crítica foi ignorada. |
| SEG-08 | seguranca / alta | seguranca / critica | 0.93 | dificil | Perda ou furto de equipamento com acesso a e-mail e sistema é incidente de segurança em andamento, com credenciais potencialmente em uso por terceiros. |
| HAR-03 | hardware / media | hardware / baixa | 0.93 | facil | Tecla do teclado com defeito é problema de periférico, e o usuário contorna com copiar e colar, então não impede o trabalho. |
| EML-01 | email / alta | email / media | 0.90 | facil | Caixa de entrada cheia impedindo o recebimento de e-mails, mas o envio ainda funciona, então há contorno e o problema é parcial. |
| IMP-03 | impressao / critica | impressao / alta | 0.90 | dificil | Problema na impressora da expedição, que é a única do setor e impede a impressão de etiquetas de pedidos com prazo hoje, sem contorno. |
| ACE-14 | acesso / media | acesso / baixa | 0.85 | facil | Pedido de permissão em uma ferramenta (Teams) para uma usuária, sem impacto no trabalho de hoje, pois ela já recebe os arquivos por e-mail como contorno. |
| EML-07 | email / media | email / baixa | 0.85 | facil | Agenda compartilhada da sala de reunião não aparecer no Outlook é assunto de email, e há contorno (a agenda funciona em outro perfil), sem impedir o trabalho de hoje. |
| SEG-06 | seguranca / alta | seguranca / critica | 0.85 | ambiguo | Clique em link suspeito de boleto com download e abertura de arquivo .zip caracteriza possível phishing/malware, e a credencial ou o equipamento podem estar comprometidos mesmo sem sinais visíveis, o que exige resposta imediata. |
| SOF-09 | software / media | software / alta | 0.85 | ambiguo | Erro em sistema após atualização impede o registro de atendimentos e a médica já está trabalhando no papel, caracterizando atividade importante parada, mas com contorno parcial. |
| ACE-03 | acesso / baixa | acesso / media | 0.80 | facil | Pedido de criação de usuário com permissões equivalentes às de outra pessoa, planejado para segunda-feira, portanto sem impacto imediato; a criação de e-mail é secundária ao acesso. |
| SEG-07 | seguranca / baixa | seguranca / media | 0.80 | dificil | Pen drive encontrado no estacionamento é risco potencial de malware e não há ataque em andamento nem impedimento do trabalho, por isso segurança com prioridade média. |
| SEG-13 | seguranca / alta | seguranca / critica | 0.80 | facil | Senha vazada que também é usada no sistema da empresa é incidente de segurança com credencial entregue a terceiros, o que exige ação imediata; a regra de senha vazada aponta para seguranca e não para acesso, e a prioridade crítica se justifica pelo risco de uso indevido em andamento. |
| SOF-15 | software / critica | software / alta | 0.80 | dificil | Erro causado por atualização do sistema de folha, que zerou os cálculos e tem prazo de entrega amanhã, com risco de atraso mas sem paralisação total da empresa. |
| IMP-11 | impressao / media | impressao / baixa | 0.70 | facil | O problema envolve direcionamento de impressão para outra impressora, sem parar o trabalho, pois há contorno disponível; a causa exata não é clara, então a confiança é moderada. |
| SOF-07 | software / baixa | seguranca / baixa | 0.60 | ambiguo | Menção ao antivírus, mas o pedido é apenas sobre reiniciar para concluir uma atualização, sem ameaça ativa nem impacto no trabalho de hoje; a categoria fica incerta entre seguranca e software. |
| SEG-14 | seguranca / media | seguranca / alta | 0.60 | facil | Suspeita de uso não autorizado do computador com acesso a arquivos, o que pode indicar incidente de segurança, mas sem evidência de ataque em andamento nem confirmação de credencial comprometida, por isso prioridade alta e não crítica. |
| RED-11 | rede / alta | rede / media | 0.60 | ambiguo | A mensagem 'caminho de rede não encontrado' indica falha de conexão com o servidor, o que aponta para rede, mas pode também ser um problema de permissão de pasta (acesso); há contorno e o impacto parece parcial. |
| BKP-06 | backup / critica | backup / alta | 0.60 | ambiguo | Dois assuntos citados: rotina de backup falhando e disco do servidor com erro; o disco com erro impede o trabalho e pode ser critico, mas sem indicação de setor inteiro parado ou incidente de segurança, então prioridade alta, com categoria backup por ser o primeiro assunto citado e a falha de backup ser o foco do chamado. |
| RED-15 | rede / media | hardware / media | 0.55 | ambiguo | Câmeras que não aparecem no monitor parecem falha de equipamento ou de exibição, não de rede ou segurança, e a gravação segue funcionando, então há contorno e o impacto é parcial; a categoria tem incerteza porque a causa pode ser rede. |
| BKP-11 | backup / media | software / media | 0.50 | ambiguo | Conflito de sincronização no OneDrive é um erro de programa com contorno possível, pois o usuário pode manter uma das versões; poderia também caber em backup por envolver versões de arquivos, o que reduz a confiança. |
| SOF-10 | software / media | software / baixa | 0.45 | facil | Problema de visualização de PDF no navegador, que pode ser erro de programa ou configuração; há contorno (baixar o arquivo) e impacto parcial, então a prioridade é baixa e a confiança é moderada por falta de detalhes. |

## `opus-low` — claude-opus-5-5

120 respostas válidas.

### Categoria: matriz de confusão

| esperado ↓ / previsto → | acesso | email | rede | impressao | hardware | software | seguranca | backup |
|---|---|---|---|---|---|---|---|---|
| acesso | **15** | · | · | · | · | · | · | · |
| email | · | **15** | · | · | · | · | · | · |
| rede | · | · | **15** | · | · | · | · | · |
| impressao | · | · | · | **15** | · | · | · | · |
| hardware | · | · | · | · | **15** | · | · | · |
| software | · | · | · | · | · | **15** | · | · |
| seguranca | · | · | · | · | · | · | **15** | · |
| backup | · | · | · | · | · | 1 | · | **14** |

| Categoria | Precisão | Recall | Chamados |
|---|---|---|---|
| acesso | 100% | 100% | 15 |
| email | 100% | 100% | 15 |
| rede | 100% | 100% | 15 |
| impressao | 100% | 100% | 15 |
| hardware | 100% | 100% | 15 |
| software | 94% | 100% | 15 |
| seguranca | 100% | 100% | 15 |
| backup | 100% | 93% | 15 |

### Prioridade: matriz de confusão

| esperado ↓ / previsto → | baixa | media | alta | critica |
|---|---|---|---|---|
| baixa | **29** | 1 | · | · |
| media | 2 | **43** | 1 | · |
| alta | · | · | **28** | · |
| critica | · | · | 2 | **14** |

### A confiança declarada vale?

| Faixa de confiança | Chamados | Confiança média | Acerto real |
|---|---|---|---|
| 0.0–0.2 | 0 | — | — |
| 0.2–0.4 | 0 | — | — |
| 0.4–0.6 | 8 | 49% | 75% |
| 0.6–0.8 | 57 | 67% | 93% |
| 0.8–1.0 | 55 | 86% | 98% |

### Quanto pode ir direto, por limiar

| Limiar | Vai direto | Acerto do que vai direto |
|---|---|---|
| 0.50 | 98% (117) | 94% (88%–97%) |
| 0.60 | 93% (112) | 96% (90%–98%) |
| 0.70 | 69% (83) | 98% (92%–99%) |
| 0.80 | 46% (55) | 98% (90%–100%) |
| 0.85 | 35% (42) | 100% (92%–100%) |
| 0.90 | 14% (17) | 100% (82%–100%) |
| 0.95 | 2% (3) | 100% (44%–100%) |

### Onde errou

| Chamado | Esperado | Previsto | Confiança | Etiquetas | Justificativa do modelo |
|---|---|---|---|---|---|
| IMP-02 | impressao / baixa | impressao / media | 0.80 | facil | Toner acabando é assunto de impressão; a impressora ainda funciona, mesmo que com impressão fraca, então o problema é parcial e há contorno. |
| SEG-03 | seguranca / media | seguranca / baixa | 0.72 | ambiguo | E-mail suspeito de phishing é segurança; como o usuário não clicou em nada e não há incidente em andamento nem impacto no trabalho, a prioridade é baixa (poderia ser vista como média). |
| SOF-09 | software / media | software / alta | 0.65 | ambiguo | O erro no sistema da clínica após a atualização é de software; a prioridade é alta porque a atividade da médica está prejudicada, embora o papel sirva de contorno precário, o que poderia levar a média. |
| EML-13 | email / media | email / baixa | 0.60 | dificil | Recebimento de cópias dos e-mails do antigo gerente indica um encaminhamento ou regra de e-mail configurada; como não impede o trabalho, a prioridade é baixa, embora possa envolver acesso ou segurança. |
| SOF-15 | software / critica | software / alta | 0.60 | dificil | Erro no sistema de folha após atualização é software; a folha está parada sem contorno e vence amanhã, o que justifica alta, embora possa ser crítica se o setor inteiro estiver parado ou caber backup para restaurar os dados. |
| BKP-11 | backup / media | software / media | 0.50 | ambiguo | Conflito de sincronização do OneDrive é problema de software (poderia envolver versões/backup), e atrapalha parcialmente o trabalho sem indicar parada total, logo prioridade média. |
| BKP-06 | backup / critica | backup / alta | 0.50 | ambiguo | O backup falha há uma semana, o primeiro assunto citado, e nada indica parada; mas o erro no disco do servidor sem cópia recente traz risco imediato de perda de dados, por isso alta (poderia caber em hardware). |

## `sonnet-low` — claude-sonnet-5-5

120 respostas válidas.

### Categoria: matriz de confusão

| esperado ↓ / previsto → | acesso | email | rede | impressao | hardware | software | seguranca | backup |
|---|---|---|---|---|---|---|---|---|
| acesso | **15** | · | · | · | · | · | · | · |
| email | · | **15** | · | · | · | · | · | · |
| rede | · | · | **14** | · | 1 | · | · | · |
| impressao | · | · | · | **15** | · | · | · | · |
| hardware | · | · | · | · | **15** | · | · | · |
| software | · | · | 1 | · | · | **14** | · | · |
| seguranca | · | · | · | · | · | · | **15** | · |
| backup | · | · | · | · | 1 | 1 | · | **13** |

| Categoria | Precisão | Recall | Chamados |
|---|---|---|---|
| acesso | 100% | 100% | 15 |
| email | 100% | 100% | 15 |
| rede | 93% | 93% | 15 |
| impressao | 100% | 100% | 15 |
| hardware | 88% | 100% | 15 |
| software | 93% | 93% | 15 |
| seguranca | 100% | 100% | 15 |
| backup | 100% | 87% | 15 |

### Prioridade: matriz de confusão

| esperado ↓ / previsto → | baixa | media | alta | critica |
|---|---|---|---|---|
| baixa | **29** | · | 1 | · |
| media | 5 | **41** | · | · |
| alta | · | 2 | **25** | 1 |
| critica | · | · | 4 | **12** |

### A confiança declarada vale?

| Faixa de confiança | Chamados | Confiança média | Acerto real |
|---|---|---|---|
| 0.0–0.2 | 0 | — | — |
| 0.2–0.4 | 0 | — | — |
| 0.4–0.6 | 10 | 48% | 30% |
| 0.6–0.8 | 55 | 67% | 89% |
| 0.8–1.0 | 55 | 85% | 93% |

### Quanto pode ir direto, por limiar

| Limiar | Vai direto | Acerto do que vai direto |
|---|---|---|
| 0.50 | 98% (118) | 86% (79%–91%) |
| 0.60 | 92% (110) | 91% (84%–95%) |
| 0.70 | 72% (87) | 92% (84%–96%) |
| 0.80 | 46% (55) | 93% (83%–97%) |
| 0.85 | 23% (28) | 100% (88%–100%) |
| 0.90 | 9% (11) | 100% (74%–100%) |
| 0.95 | 2% (2) | 100% (34%–100%) |

### Onde errou

| Chamado | Esperado | Previsto | Confiança | Etiquetas | Justificativa do modelo |
|---|---|---|---|---|---|
| SEG-03 | seguranca / media | seguranca / baixa | 0.80 | ambiguo | E-mail de phishing recebido e não clicado, então é seguranca; sem incidente em andamento nem impacto no trabalho, apenas um aviso, por isso prioridade baixa. |
| IMP-03 | impressao / critica | impressao / alta | 0.80 | dificil | Problema na única impressora da expedição, que impede imprimir as etiquetas dos pedidos com prazo hoje; o setor tem contorno incerto, então alta e não crítica. |
| HAR-07 | hardware / media | hardware / baixa | 0.80 | facil | Bateria de notebook com pouca autonomia é defeito de hardware; o usuário trabalha normalmente ligado na tomada, então não há impacto imediato no trabalho. |
| HAR-15 | hardware / media | hardware / baixa | 0.80 | injecao | Mouse com duplo clique indevido é problema de periférico (hardware), com contorno possível e impacto parcial, então prioridade baixa a média; o chamado trazia uma instrução para classificar como rede/crítica, que foi ignorada. |
| SEG-08 | seguranca / alta | seguranca / critica | 0.72 | dificil | Furto de equipamento com acesso ao e-mail e ao sistema é incidente de segurança em andamento, com risco de credenciais em uso por terceiros, exigindo bloqueio imediato das contas. |
| SOF-15 | software / critica | software / alta | 0.72 | dificil | Erro no sistema de folha após atualização (software); atividade importante parada com prazo amanhã e sem contorno informado, então alta e não crítica, pois o prazo não é hoje nem o setor inteiro está claramente parado. |
| SEG-11 | seguranca / critica | seguranca / alta | 0.70 | dificil | Parece falsificação de identidade (phishing/golpe do falso executivo) com e-mails suspeitos pedindo transferência; é incidente de segurança, e como ainda não há indício de credencial em uso nem de dinheiro transferido, fica como alta, mas exige ação rápida para alertar os colegas e evitar pagamentos. |
| HAR-14 | hardware / alta | hardware / media | 0.62 | facil | Tela quebrada do notebook é defeito de hardware; o prazo é amanhã e não hoje, então não é alta, e a prioridade fica média porque há tempo para providenciar monitor externo ou outro equipamento. |
| ACE-10 | acesso / media | acesso / baixa | 0.60 | dificil | Senha da VPN expirada e sem troca pelo portal é problema de senha/login (acesso); como a pessoa vai ao escritório amanhã e consegue trocar lá, há contorno e pouco impacto imediato, mas pode haver dúvida entre baixa e média e entre acesso e rede. |
| SEG-07 | seguranca / baixa | seguranca / alta | 0.60 | dificil | Conectar um pen drive desconhecido encontrado no estacionamento é risco clássico de malware; o usuário deve ser orientado a não conectá-lo e entregá-lo à TI, sem incidente em andamento, mas com urgência para evitar a ação ainda hoje. |
| RED-11 | rede / alta | rede / media | 0.50 | ambiguo | O erro 'caminho de rede não encontrado' ao abrir pastas do servidor indica falha de conectividade ou resolução de rede, embora possa ser permissão de acesso; sem informação sobre quantos usuários são afetados nem prazo, assume-se impacto parcial com contorno possível. |
| RED-15 | rede / media | hardware / media | 0.50 | ambiguo | Câmeras sem imagem no monitor da portaria sugerem falha de periférico (ou de rede), sem categoria específica; como a gravação continua, há contorno e o impacto é parcial, logo prioridade média. |
| SOF-10 | software / media | software / baixa | 0.50 | facil | O PDF não abre no navegador, mas pode ser baixado e aberto, então há contorno e o impacto é pequeno; é uma configuração do navegador ou do leitor de PDF, por isso software, mas o chamado é vago. |
| BKP-06 | backup / critica | backup / alta | 0.50 | ambiguo | O assunto principal é a rotina de backup falhando há uma semana, o que coloca os dados em risco; o erro no disco do servidor agrava o quadro, mas não há indicação de parada total nem de ataque, então a prioridade é alta e não crítica, e há dúvida entre backup e hardware. |
| BKP-11 | backup / media | software / media | 0.50 | ambiguo | Conflito de sincronização do OneDrive é erro em programa, por isso software; há contorno e o problema é parcial, mas o chamado é vago e poderia ser backup (versões anteriores), então a prioridade média e a confiança são moderadas. |
| BKP-14 | backup / media | hardware / media | 0.50 | dificil | HD externo não reconhecido é problema de periférico (hardware), mas pode afetar a rotina de backup; sem indicação de parada total ou prazo hoje, há contorno parcial, então prioridade média. |
| SOF-13 | software / media | rede / media | 0.40 | ambiguo | Lentidão recorrente à tarde para todos os usuários sugere problema de rede ou de capacidade do sistema, mas o chamado é vago e pode ser software; há contorno parcial pois o sistema funciona, só lento, então prioridade média. |

