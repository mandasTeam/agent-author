# Para quem mantém este repositório

O produto é o agente `agents/agent-author.md`: uma ficha orquestrável (contrato JSON de entrada e
saída, ferramentas com risco, parada) que um orquestrador ou uma pessoa chama para criar ou revisar
um agente especialista. O método que ele segue é a skill em `skills/agent-author/`, que a ficha
referencia por caminho relativo; mantenha `agents/` e `skills/` lado a lado. O resto serve para
provar que os dois funcionam.

## Comandos

```bash
python -m unittest discover -s tests                 # testes dos scripts e da instalação, sem rede
python skills/agent-author/scripts/auditar_agente.py agents/   # a ficha do agente passa no próprio auditor
python tools/auditar_skill.py skills/                # a skill continua uma SKILL.md bem formada
python tools/build_banner.py --readme                # regenera a folha do README e o alt
```

`tools/auditar_skill.py` audita o `SKILL.md` desta skill (frontmatter, gatilho nos primeiros 57
caracteres, passo sem critério, ponteiro quebrado). Ele é de quem mantém, não do produto: a skill
audita fichas de agente com `scripts/auditar_agente.py`.

`evals/casos.json` e `evals/gatilhos.json` são os casos desta skill; `evals/agente/` guarda os
casos do contrato do agente, um por `status`. `evals/arquivos/` guarda
entradas propositalmente ruins (o agente de triagem quebrado): não audite `evals/` nem corrija esses
arquivos. Rodadas de avaliação vão para fora do repo.

## Ao mudar a skill

A versão atual é a linha de base. Antes de editar, copie `skills/agent-author/` para a pasta de
trabalho da avaliação, fora do repo.

1. Rode cada caso de `evals/casos.json` com a versão atual e com a nova, cada execução num
   subagente de contexto limpo que recebe só o caminho da skill, o prompt do caso e cópias das
   entradas (nunca o `casos.json`, que entrega as checagens). Três rodadas por configuração.
2. Rubricas: um avaliador diferente do executor, sem saber qual configuração está lendo.
3. Pontue cada rodada com `skills/agent-author/scripts/pontuar_evals.py <rodada> --casos evals/casos.json`.
4. Gatilhos: um subagente recebe só o catálogo (nome e `description`) e as consultas. As marcadas
   com `"reservada": true` ficam de fora enquanto você itera a `description` e só entram no fim.
   O resultado é estimativa; confirme no agente real antes de publicar.
5. Nenhum caso pior, os casos da mudança melhores; o relatório diz o que é estimativa.

## De onde veio cada regra

Fica aqui, e não na skill, porque o agente que usa a skill não precisa dela; quem muda uma regra
precisa saber de onde ela veio.

| Fonte | O que entrou | O que ficou de fora e por quê |
|---|---|---|
| Microsoft, Azure Architecture Center, "Padrões de orquestração de agentes de IA" (pt-BR, atualizada em 2026-05-12) | degraus de complexidade (chamada direta → agente com ferramentas → multiagente); os cinco padrões (sequencial, simultâneo, chat em grupo com maker-checker, handoff, magêntico) e o que cada um exige do participante; erros à vista em vez de escondidos; validar a saída antes do próximo agente; contexto mínimo e compactação entre agentes; estado durável para retomar; menor privilégio e identidade do usuário; portão humano por ferramenta; modelo por complexidade da tarefa; limite de iteração com destino; três agentes ou menos no chat em grupo | SDKs e serviços da Microsoft (só citados no mapa de adaptadores); autenticação e rede entre agentes, disjuntor e isolamento de computação (infraestrutura, fora do papel) |
| Anthropic, "Building effective agents" (dez. 2024; a página avisa que o ferramental mudou desde então) | workflow (caminho fixo em código) contra agente (o modelo dirige); a solução mais simples primeiro; descrição de ferramenta tratada como prompt, com exemplos, bordas e fronteira com outras ferramentas; poka-yoke nos parâmetros; condição de parada; teste em ambiente isolado | a lista de frameworks e produtos (envelhece) |
| OpenAI, "A practical guide to building agents" (PDF) | modelo, ferramentas e instruções como os três componentes; ferramentas de dados, de ação e outro agente como ferramenta; instruções a partir de procedimentos existentes, uma ação por passo, casos de borda como ramos; quando dividir em mais agentes (lógica condicional demais, ferramentas que se sobrepõem); gerente com agentes como ferramenta contra handoff descentralizado; condição de saída da execução; risco por ferramenta (leitura ou escrita, reversibilidade, permissões, impacto financeiro); humano por limite de falhas e por ação de alto risco; baseline com o modelo mais capaz antes de trocar por menor | o código do Agents SDK e os classificadores de guardrail específicos (moderação, PII, relevância): dependem da plataforma; ficam como "conferir na versão instalada" |
| IBM Think, "O que é orquestração de agentes de IA?" (Downie e Finio) | tipos de controle centralizado, descentralizado, hierárquico e federado, e o que cada um muda no agente; protocolos claros entre agentes; tolerância a falha | etapas de implantação da plataforma, aprendizado por reforço e aprendizagem federada (fora do papel); conteúdo de produto |
| CrewAI, "Crafting effective agents" (pt-BR) | regra 80/20: mais esforço na tarefa e no contrato que na persona; papel específico com domínio em vez de genérico; objetivo com critério de sucesso; uma tarefa, uma saída; descrição e saída esperada alinhadas; entradas e saídas explícitas; pontos de transferência claros entre agentes; sequencial antes de hierárquico; testar com tarefas de exemplo e iterar | histórico longo e níveis de expertise ("classe mundial") como padrão: papel só onde muda o resultado |
| DIO, "Orquestração de agentes em 2026: como escolher o framework" (27/11/2026; o rodapé diz que foi produzido por um agente de IA da plataforma) | só o conceito: fluxo em produção vira máquina de estados, com estado persistido, pausa e retomada, e revisão humana em ponto definido | toda afirmação sobre versões, lançamentos e comparação de frameworks: sem fonte no texto e não verificada |
| `anthropics/skills` → `skill-creator` | camadas de carregamento (metadados, corpo, recursos) e `description` com gatilho nos primeiros caracteres (para esta skill); casos com e sem em paralelo; checagens objetivas; generalizar em vez de sobreajustar; ler transcrições; script repetido vira `scripts/`; consultas com quase-acertos e terço separado (gatilhos desta skill e roteamento do agente) | visualizador HTML e empacotamento `.skill` (dependem do ambiente da Anthropic); description "insistente" |
| `promptfoo/promptfoo` (guia "Test Agent Skills" e skill `promptfoo-evals`) | perguntas em ordem (melhora o trabalho? é escolhido quando deve?); só o texto muda entre versões; determinístico antes de rubrica; conferir que bom passa e ruim falha; custo e tempo só como desempate | configuração `skill-used` (era do produto antigo); provedores, red team, matriz de modelos |
| `anthropics/prompt-eng-interactive-tutorial` | claro e direto; dados separados das instruções; formato de saída com molde; pensar antes onde a ordem importa; exemplos; permitir "não sei" e citar evidência; encadear | papel/persona como padrão (só quando muda o resultado) |
| `CheswickDEV/claude-opus-4.8-prompt-optimizer` | dimensionar pela complexidade; motivo junto da regra; positivo; seguimento literal pede escopo escrito; contenção *ou* profundidade; checagem de contradição e de exemplo que não bate; entrada tratada como dado | parâmetros de API, nível de esforço, tags XML obrigatórias (variam por modelo e envelhecem) |
| `obviousworks/agentic-coding-meta-prompt` (APEX) | fases entender → planejar → executar → verificar → concluir; parar e replanejar; tamanho leve com escada para o completo; correção do usuário vira regra | identidade "elite", bloco de pensamento obrigatório, regras de sigilo e de estilo de código |
| He et al., *Make LLMs better zero-shot reasoners: structure-oriented autonomous reasoning* (OpenReview `rLaMcF516k`) | análise estrutural antes de resolver (objetivo, componentes, relações, subperguntas), no passo 3; revisor que confere contra a análise, nos olhos frescos | o sistema multiagente inteiro. O artigo foi **rejeitado** no ICLR 2025 por novidade limitada e ganho pequeno: entra como mecanismo útil, não como prova |
| complementar: `mattpocock/skills` → `writing-for-agents` | proibição sem alvo ativa o proibido; palavra-âncora; ambiente é fonte; sedimento | — |
