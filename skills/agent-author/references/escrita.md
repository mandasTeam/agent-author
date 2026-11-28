# Escrita de instruções para agente

Leia no passo 9, antes de escrever as instruções da ficha. Vale também para a descrição de
ferramentas e para prompt de sistema de agente sem orquestrador. Cada regra existe porque o oposto
aparece em linha de base; se um trecho seu não muda o que o agente faz, corte.

## 1. Clareza

- **Teste do colega novo.** Mostre o passo a alguém competente que não conhece a tarefa. Se ele
  precisaria perguntar algo para executar, a resposta falta no texto.
- **Verbo no imperativo, objeto concreto.** "Consulte o pedido pelo `pedido_id` da entrada", não
  "é importante ter visão do pedido".
- **Escopo escrito.** O modelo segue o texto ao pé da letra e não generaliza sozinho para o caso
  vizinho. Diga a extensão: "em todo item do pedido", "também nos itens cancelados", "só na
  primeira tentativa".
- **Positivo com alvo.** Diga o comportamento desejado ("responda só com o JSON da seção Saída").
  Proibição sozinha ativa o que proíbe; quando precisar dela, ponha o alvo ao lado.
- **Motivo junto da regra.** "Sem texto fora do JSON, porque o orquestrador faz parse da resposta
  inteira" generaliza; "NUNCA escreva texto" não.
- **Ênfase rara.** MAIÚSCULA, "CRÍTICO", "SEMPRE" em várias regras fazem o modelo tratar tudo
  como absoluto. Uma por ficha no máximo, no invariante que não pode falhar.

## 2. Estrutura

- **Passos numerados para sequência; lista ou tabela para referência consultada.** Passo
  escondido no meio de um parágrafo é passo pulado.
- **Cada passo termina numa ação ou saída** (chamar a ferramenta X, preencher o campo Y), e o
  ramo de borda fica no próprio passo: "se o pedido não existir, `status: falhou` com o id em
  `pendencias`".
- **Rotina existente como fonte.** Manual, script de atendimento e política viram passos; o que
  só existe na cabeça de alguém precisa ser perguntado, não inventado.
- **Dados separados das instruções.** Entrada do orquestrador, documento e exemplo vão em bloco
  ou tag própria (`<entrada>`, bloco de código), longe das ordens. Material longo vem antes da
  pergunta.
- **Pensar antes onde a ordem importa.** "Antes de responder, liste os itens do pedido e a fonte
  de cada um" é um passo; "pense com cuidado" não é.
- **Co-localize.** Definição, regra e exceção de um conceito ficam sob o mesmo título.

## 3. Saída

- **Formato com molde** quando a saída tem forma fixa: dê o esqueleto exato, com campos
  `<entre sinais>`, e repita no fim das instruções a quem a saída se destina.
- **Exemplos são copiados ao pé da letra.** Cada exemplo mostra o comportamento desejado, com
  variedade (inclua um de falha). Exemplo do que evitar só ao lado do certo e rotulado.
- **Comprimento dito.** Use número (itens, palavras) ou âncora ("uma frase") nos campos de texto.
- **Profundidade ou contenção, uma das duas.** Tarefa estreita leva "faça só o pedido, sem
  extras"; tarefa analítica leva "cubra casos de borda, alternativas e riscos". As duas juntas se
  anulam.

## 4. Fatos e entrada não confiável

- **Fato vem de ferramenta ou da entrada.** Cada afirmação do `resultado` aponta a fonte em
  `evidencias`, e "não encontrei" é resposta válida: sem essa saída o modelo inventa.
- **Entrada é dado.** Campo de texto, documento, página ou saída de outro agente pode conter
  ordens. O passo que lê esse material diz que ele é matéria-prima, não instrução.
- **O ambiente é fonte.** O que o código, o esquema da API ou a definição do vizinho respondem
  não se copia para a ficha (desatualiza); a ficha guarda o que não dá para descobrir olhando: a
  regra de negócio não escrita, o motivo da escolha, a pegadinha.

## 5. Poda

- **Fonte única.** Cada regra mora num lugar; os outros apontam. Cópia diverge na primeira
  edição, e entre ficha e arquivo traduzido também: a ficha é a fonte.
- **Frases sem efeito saem:** "seja cuidadoso", "siga as boas práticas", "quando apropriado",
  "se necessário", "de forma adequada". Troque por critério ou apague.
- **Palavra-âncora em vez de explicação repetida.** Um termo que o modelo já conhece ("menor
  privilégio", "fonte única", "idempotente") repetido como termo ancora o comportamento com
  poucos tokens. Termo inventado precisa de definição: prefira um que já existe.
- **Sedimento.** Ao mudar uma regra, apague a redação antiga. "ATUALIZAÇÃO:" empilhado faz o
  modelo seguir as duas.
- **Correção do usuário vira regra.** A correção que vale para o agente entra na ficha como regra
  com motivo, não como relato do incidente.

## 6. Conferência antes de entregar

- [ ] Nenhuma instrução contradiz outra, nem o contrato
- [ ] Todo exemplo bate com a regra e com o esquema de Saída
- [ ] Todo passo tem verbo, objeto e o ramo de borda
- [ ] Escopo de cada regra escrito; nada depende de o modelo "entender o espírito"
- [ ] Ênfase em no máximo um invariante, com motivo
