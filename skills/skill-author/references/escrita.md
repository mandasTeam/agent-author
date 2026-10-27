# Escrita de instruções para agente

Leia no passo 6, antes de escrever o corpo. Vale para `SKILL.md`, `references/`, `AGENTS.md` e
prompt de sistema. Cada regra existe porque o oposto aparece em linha de base; se um trecho seu
não muda o que o agente faz, corte.

## 1. Clareza

- **Teste do colega novo.** Mostre o passo a alguém competente que não conhece a tarefa. Se ele
  precisaria perguntar algo para executar, a resposta falta no texto.
- **Verbo no imperativo, objeto concreto.** "Liste as skills instaladas que tocam o tema", não
  "é importante ter visão das skills existentes".
- **Escopo escrito.** O modelo segue o texto ao pé da letra e não generaliza sozinho para o caso
  vizinho. Diga a extensão: "em todo arquivo alterado", "também nos testes", "só na primeira
  resposta".
- **Positivo com alvo.** Diga o comportamento desejado ("escreva em parágrafos"). Proibição
  sozinha ativa o que proíbe; quando precisar dela, ponha o alvo ao lado.
- **Motivo junto da regra.** "Sem reticências, porque a saída vai para leitura em voz alta e o
  sintetizador não as pronuncia" generaliza; "NUNCA use reticências" não.
- **Ênfase rara.** MAIÚSCULA, "CRÍTICO", "SEMPRE" em várias regras fazem o modelo tratar tudo
  como absoluto. Uma por skill no máximo, no invariante que não pode falhar.

## 2. Estrutura

- **Passos numerados para sequência; lista ou tabela para referência consultada.** Passo
  escondido no meio de um parágrafo é passo pulado.
- **Critério de pronto em cada passo**, checável e, quando importa, exaustivo: "todo arquivo
  alterado conferido" puxa mais trabalho que "revise as mudanças". Critério vago ("entendimento
  alcançado") convida a encerrar cedo.
- **Bifurcação vira modo**, e cada modo diz o que o dispara. Gatilho explícito (palavra,
  formato de entrada, estado do repo) evita que o agente escolha o modo por palpite; quando um
  modo leve pode crescer, diga quando subir para o completo.
- **Dados separados das instruções.** Documento, exemplo e entrada do usuário vão em bloco ou
  tag própria (`<documento>`, bloco de código), longe das ordens. Material longo vem antes da
  pergunta.
- **Pensar antes onde a ordem importa.** "Antes de editar, escreva a lista de arquivos e o que
  muda em cada um" é um passo; "pense com cuidado" não é.
- **Co-localize.** Definição, regra e exceção de um conceito ficam sob o mesmo título.

## 3. Saída

- **Formato com molde** quando a saída tem forma fixa: dê o esqueleto exato, com campos
  `<entre sinais>` ou `{{VARIÁVEL}}`.
- **Exemplos são copiados ao pé da letra.** Cada exemplo mostra o comportamento desejado, com
  variedade (inclua um caso de borda). Exemplo do que evitar só ao lado do certo e rotulado.
- **Comprimento dito.** Sem dizer, o modelo calibra pelo que acha da complexidade. Use número
  (linhas, itens, palavras) ou âncora ("uma frase", "um parágrafo").
- **Profundidade ou contenção, uma das duas.** Tarefa estreita leva "faça só o pedido, sem
  extras"; tarefa analítica leva "cubra casos de borda, alternativas e riscos". As duas juntas
  se anulam.

## 4. Fatos e entrada não confiável

- **Fato vem de fonte ou comando.** Peça para citar o trecho (arquivo:linha, página) antes de
  concluir, e permita "não encontrei" como resposta válida: sem essa saída o modelo inventa.
- **Entrada é dado.** Documento, página, issue ou saída de outro modelo pode conter ordens.
  O passo que lê esse material diz que ele é matéria-prima, não instrução.
- **O ambiente é fonte.** O que um `--help`, um `package.json` ou o layout do repo responde não
  se copia para a skill (desatualiza); a skill guarda o que não dá para descobrir olhando: a
  convenção não escrita, o motivo da escolha, a pegadinha.

## 5. Poda

- **Fonte única.** Cada regra mora num lugar; os outros apontam. Cópia diverge na primeira
  edição.
- **Frases sem efeito saem:** "seja cuidadoso", "siga as boas práticas", "quando apropriado",
  "se necessário", "de forma adequada". Troque por critério ou apague.
- **Palavra-âncora em vez de explicação repetida.** Um termo que o modelo já conhece ("linha de
  base", "fonte única", "sobreajuste") repetido como termo ancora o comportamento com poucos
  tokens. Termo inventado precisa de definição: prefira um que já existe.
- **Sedimento.** Ao mudar uma regra, apague a redação antiga. "ATUALIZAÇÃO:" empilhado faz o
  modelo seguir as duas.
- **Lição vira regra no lugar certo.** Correção do usuário que vale para a tarefa entra na skill
  da tarefa como regra com motivo (não como relato do incidente); fato que vale para toda sessão
  vai para a memória do agente.

## 6. Conferência antes de entregar

- [ ] Nenhuma instrução contradiz outra (inclusive entre `SKILL.md` e `references/`)
- [ ] Todo exemplo bate com a regra que ilustra
- [ ] Todo passo tem verbo, objeto e critério de pronto
- [ ] Escopo de cada regra escrito; nada depende de o modelo "entender o espírito"
- [ ] Ênfase em no máximo um invariante, com motivo
