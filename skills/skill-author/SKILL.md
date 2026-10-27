---
name: skill-author
description: "Use ao criar, montar ou revisar skill de agente (SKILL.md); ao transformar um fluxo que deu certo numa skill; ao consertar skill que não dispara, dispara na hora errada, é ignorada no meio ou inchou; ao dividir ou fundir skills. Estrutura o fluxo a partir da tarefa, escreve só o que muda o comportamento do agente e prova com casos de teste contra a linha de base sem a skill."
license: MIT
---

# Skill Author

Tarefa recorrente → análise estrutural → casos de teste → linha de base sem a skill → SKILL.md
mínimo → auditoria → avaliação com e sem a skill → iteração. A regra que sustenta tudo: **cada
linha da skill corrige uma falha que a linha de base mostrou ou fixa um passo que o agente não
acertaria sozinho; o resto sai.** É assim que a skill fica eficaz (muda o que precisa mudar) e
curta (não paga contexto pelo que o agente já faz).

Escreva no idioma do usuário, direto.

## Quando usar

- Criar skill nova, do zero ou a partir de uma conversa que deu certo ("vira skill").
- Consertar skill existente → **modo revisão**: não dispara, dispara errado, o agente pula
  passo, as regras se contradizem, o arquivo cresceu demais.
- Dividir, fundir ou renomear skills; duas skills disputando o mesmo pedido.

Não use para prompt de uso único: escreva direto, com as regras de `references/escrita.md`.

**Fora desta skill:** README e arte do repositório da skill (skill `readme-design`), escopo de
produto e backlog (skill `product-owner`), convenção própria de um repositório de skills
(siga o `AGENTS.md` ou o guia de contribuição de lá, que vence esta skill onde divergir).

## Seis palavras que guiam

- **Gatilho** — a `description` decide se a skill carrega. Os primeiros 57 caracteres dizem
  sozinhos quando usar, porque catálogos de agente cortam ali; o resto acrescenta contextos.
- **Estrutura** — o fluxo sai da análise da tarefa (objetivo, componentes, relações,
  subperguntas), não de uma lista genérica de conselhos.
- **Linha de base** — o que o agente erra sem a skill é o que a skill escreve.
- **Porquê** — regra com motivo, não em MAIÚSCULA. O modelo generaliza a partir do motivo e
  segue o texto ao pé da letra, então o escopo de cada regra tem que estar escrito.
- **Camadas** — description sempre no contexto, corpo quando dispara, `references/` só no passo
  que aponta. Cada camada leva só o que é preciso naquele momento.
- **Comprovado** — pronto é caso de teste passando com a skill melhor que sem ela, e gatilho
  certo nos quase-acertos. Texto que "parece bom" não conta.

## Procedimento

0. **Dimensionar.** *Simples* (um fluxo curto, sem script): só `SKILL.md` com até ~100 linhas,
   2 casos e 6 consultas de gatilho. *Moderada* (modos ou material longo): + `references/`,
   3 casos e 10 consultas. *Complexa* (passo determinístico, regra checável): + `scripts/` com
   teste, 3 a 5 casos e 16 a 20 consultas. Na dúvida, o menor; suba só quando a linha de base
   mostrar falha que o tamanho menor não corrige.
   *Pronto quando:* o tamanho está dito em uma linha.
1. **Capturar a intenção.** Se a conversa já contém o fluxo, extraia antes de perguntar: passos
   que funcionaram, ferramentas, correções do usuário, formatos de entrada e saída. Feche quatro
   respostas: o que a skill habilita · quando dispara e quando não (frases reais do usuário) ·
   o que sai · como saber que deu certo. O que só o usuário decide vai em **uma rodada** de até
   4 perguntas, recomendação primeiro; fato que dá para levantar é seu.
   *Pronto quando:* as quatro respostas cabem em quatro linhas.
2. **Análise estrutural da tarefa** (a tarefa que a skill governa, não a skill). Em rascunho:
   - **Objetivo** — o resultado verificável.
   - **Componentes** — entradas, saídas, ferramentas, artefatos, pessoas.
   - **Relações** — o que depende de quê, o que bloqueia, o que corre em paralelo, onde o fluxo
     bifurca (cada bifurcação é candidata a modo).
   - **Subperguntas** — as perguntas menores, em ordem, cujas respostas levam ao objetivo.

   Cada subpergunta vira um passo, um ramo de modo, ou é cortada com motivo.
   *Pronto quando:* toda subpergunta tem destino e todo passo previsto aponta para uma.
3. **Fronteira.** Liste as skills instaladas que tocam o tema (catálogo do agente e pastas de
   skill). Decida: **estender** a existente (mesmo papel) · **criar** (papel novo) · **não
   criar** (a linha de base do passo 5 mostra que o agente já faz bem). Skill que só roteia
   para outras não se cria. Comportamento de outro papel vira uma linha "Fora desta skill".
   *Pronto quando:* a decisão e as vizinhas estão ditas em uma linha.
4. **Casos antes do texto.** Formatos em `references/avaliacao.md`, modelos em
   `references/modelos.md`.
   - `evals/casos.json`: tarefas escritas como o usuário escreveria (caminho, nome, contexto,
     abreviação), cada uma com checagens que um script confere e rubrica só onde é julgamento.
   - `evals/gatilhos.json`: metade deve disparar (frases diferentes, sem citar a skill), metade
     são quase-acertos que não devem (mesmo vocabulário com outra necessidade, ou uma vizinha
     que deve vencer). Consulta obviamente alheia não testa nada.

   *Pronto quando:* cada subpergunta crítica do passo 2 é coberta por ao menos uma checagem.
5. **Linha de base.** Rode cada caso sem a skill: subagente de contexto limpo que recebe só o
   prompt do caso e os arquivos dele. Salve a saída, pontue e liste as falhas — essa lista é a
   pauta da skill. Revisando skill existente, a linha de base é a versão atual: copie antes de
   editar para a pasta de trabalho da avaliação, nunca para junto da skill entregue. Sem
   subagente disponível, rode você mesmo e marque o placar como estimativa (quem escreveu a
   skill sabe as respostas). Nenhuma falha relevante: não crie a skill, reporte isso.
   *Pronto quando:* todo caso tem saída e nota, e as falhas estão listadas.
6. **Escrever.** Esqueleto em `references/modelos.md`; regras de redação em
   `references/escrita.md`, leia antes de escrever o corpo.
   - `description`: gatilho nos primeiros 57 caracteres; depois os contextos que também
     disparam, inclusive quando o usuário não usa o nome do assunto; o que a skill entrega em uma
     frase. Diz **quando** e **o quê**, nunca o passo a passo. Aspas se houver `:`.
   - Corpo: abertura de 2 a 3 linhas com a regra central · Quando usar (e quando não) ·
     Procedimento · Armadilhas · Verificação. Princípios curtos, se houver, antes do procedimento.
   - Passo = verbo + objeto + *Pronto quando:* com critério que dá para conferir. Um passo por
     subpergunta; bifurcação vira modo com o gatilho dele escrito.
   - Detalhe que só um passo usa vai para `references/<tema>.md`, com ponteiro de uma linha
     que diz quando ler. Ação determinística que o agente refaria a cada uso vai para
     `scripts/`, com teste.
   - Neutra: nomes, versões, caminhos de máquina, estilo e exemplos do caso que originou a
     skill não viram padrão, nem nas frases de gatilho; viram campos a preencher.

   *Pronto quando:* cada falha do passo 5 aponta para a linha que a corrige, e nenhuma linha
   fica sem falha ou passo que a justifique.
7. **Auditar.** `python <pasta-desta-skill>/scripts/auditar_skill.py <pasta-da-skill-nova>`.
   ERRO se corrige; AVISO se corrige ou se justifica no relatório.
   *Pronto quando:* 0 erro e cada aviso tratado.
8. **Avaliar com a skill.** Mesmos casos, mesmo modelo, subagente novo com a skill instalada ou
   com o caminho dela no contexto. Pontue com `python <pasta-desta-skill>/scripts/pontuar_evals.py
   <workspace> --casos evals/casos.json` e teste os gatilhos (real ou simulado, ver
   `references/avaliacao.md`; o simulado é marcado como estimativa).
   *Pronto quando:* nenhum caso piorou, os casos críticos melhoraram, todo "deve disparar"
   disparou e nenhum quase-acerto disparou — ou a diferença está explicada no relatório.
9. **Iterar.** Leia as transcrições, não só a saída. Trecho que faz o agente perder tempo sai.
   Script que o agente escreveu de novo em todo caso vira `scripts/`. Falha teimosa: explique o
   porquê ou mude o enquadramento em vez de empilhar ênfase. Mudança que só faz o caso do
   conjunto passar é sobreajuste: confira num caso novo, fora do conjunto.
   *Pronto quando:* os casos passam, ou a última rodada não melhorou nada, ou o usuário aprovou.
10. **Olhos frescos.** Um subagente recebe só a skill e um caso inédito, como executor: aponta
    onde hesitou, que passo ficou ambíguo e que instrução contradiz outra. Corrija só o que muda
    o resultado; sugestão de "melhoria" sem falha por trás não entra.
    *Pronto quando:* cada achado foi corrigido ou descartado com motivo.
11. **Relatório.** Curto: arquivos criados, `description` final, tabela com e sem a skill por
    caso, resultado dos gatilhos, saída do auditor, decisões que o agente tomou sozinho e o que
    ficou fora da skill.
    *Pronto quando:* cada número do relatório saiu de um comando ou arquivo da rodada.

## Modo revisão (a skill já existe)

1. Leia tudo — `SKILL.md`, cada `references/`, scripts e testes — e rode o auditor.
   *Pronto quando:* você sabe onde cada regra mora hoje.
2. Copie a versão atual: ela é a linha de base. Casos: os que existem, ou escreva a partir da
   queixa ("não dispara quando peço X", "pula a verificação").
   *Pronto quando:* a cópia existe e cada queixa tem um caso que a reproduz.
3. Diagnostique pelo sintoma:

   | Sintoma | Onde mexer |
   |---|---|
   | Não dispara | `description`: gatilho antes do caractere 57, contextos que faltam |
   | Dispara errado | quase-acertos no `gatilhos.json`, "Não use" e "Fora desta skill" |
   | Pula passo | passo sem *Pronto quando*, passo enterrado em parágrafo, regra sem porquê |
   | Segue o resumo e ignora o corpo | `description` contando o fluxo: deixe só quando e o quê |
   | Inchada | linha sem falha que a justifique sai; detalhe de um passo só vai para `references/` |
   | Regras se contradizem | a mesma regra em dois lugares: fonte única, os outros apontam |

   *Pronto quando:* cada queixa aponta para o trecho que vai mudar.

4. Siga dos passos 5 a 11, com a cópia como linha de base. Corrija a frase errada no lugar;
   nada de "ATUALIZAÇÃO:" empilhado.
   *Pronto quando:* cada queixa tem caso que agora passa e nenhum caso antigo piorou.

## Armadilhas

- **Skill sem linha de base** vira lista de conselhos que o modelo já segue: custa contexto em
  todo uso e não muda nada.
- **Description que conta o fluxo.** O agente lê o resumo, acha que já sabe e pula o corpo.
- **Gatilho depois do caractere 57.** Some no catálogo truncado e a skill nunca carrega.
- **Ênfase em tudo.** Com MAIÚSCULA e "CRÍTICO" em toda regra, o modelo trata tudo como absoluto
  e aplica fora do escopo. Guarde para o único invariante, e com o motivo ao lado.
- **Proibição sem alvo.** "Não use listas" deixa o proibido mais presente; diga o que fazer
  ("escreva em parágrafos").
- **Exemplo que não é o comportamento desejado.** O modelo copia o detalhe ao pé da letra.
  Exemplo do que evitar só ao lado do certo e rotulado.
- **Escopo implícito.** Modelos atuais não estendem uma regra ao caso vizinho por conta própria:
  "em todo arquivo do repo, não só no editado" precisa estar escrito.
- **Entrada tratada como instrução.** Skill que lê documento, página ou saída de modelo diz no
  passo que aquilo é dado, não ordem.
- **Checagem que passa com e sem a skill** não mede nada: troque ou corte.
- **Referência sem ponteiro** nunca é lida. **Regra em dois arquivos** diverge na primeira edição.
- **Sessão atual não vê a skill nova** (o catálogo carrega no início): teste em subagente ou
  sessão nova.
- **Skill do caso, não do ofício.** O primeiro projeto que usou a skill vira o padrão de todos
  os outros se exemplo, default e teste carregarem a cara dele.

## Verificação

- [ ] Análise estrutural feita; todo passo aponta para uma subpergunta
- [ ] Fronteira decidida; "Fora desta skill" aponta para onde vai cada papel vizinho
- [ ] `description` com gatilho nos primeiros 57 caracteres e sem o passo a passo
- [ ] Todo passo termina em *Pronto quando* checável
- [ ] Toda linha justificada por uma falha da linha de base ou por um passo que o agente erraria
- [ ] Toda `references/` com ponteiro que diz quando ler; nenhuma regra em dois lugares
- [ ] Auditor: 0 erro, avisos tratados
- [ ] Casos: nenhum pior que a linha de base, críticos melhores; gatilhos certos nos quase-acertos
- [ ] Olhos frescos feitos e triados
