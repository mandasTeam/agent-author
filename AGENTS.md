# Para quem mantém este repositório

A skill em `skills/skill-author/` é o produto; o resto serve para provar que ela funciona.
Ao mudar a skill, siga o **modo revisão** dela mesma: a versão atual é a linha de base.

## Comandos

```bash
python -m unittest discover -s tests                       # testes dos scripts, sem rede
python skills/skill-author/scripts/auditar_skill.py skills/   # a skill passa na própria auditoria
python tools/build_banner.py --readme                      # regenera a folha do README e o alt
```

`evals/casos.json` e `evals/gatilhos.json` são os casos desta skill. `evals/arquivos/` guarda
entradas propositalmente ruins (a skill de deploy quebrada): não audite `evals/` nem corrija esses
arquivos. Rodadas de avaliação vão para fora do repo.

## De onde veio cada regra

Fica aqui, e não na skill, porque o agente que usa a skill não precisa dela; quem muda uma regra
precisa saber de onde ela veio.

| Fonte | O que entrou | O que ficou de fora e por quê |
|---|---|---|
| `anthropics/skills` → `skill-creator` | camadas de carregamento (metadados, corpo, recursos); `description` como gatilho e com contextos que disparam; casos com e sem a skill em paralelo; checagens objetivas; generalizar em vez de sobreajustar; ler transcrições; script repetido vira `scripts/`; consultas de gatilho com quase-acertos e terço separado | visualizador HTML e empacotamento `.skill` (dependem do ambiente da Anthropic); description "insistente" (usamos contextos específicos, que não disparam em quase-acerto) |
| `promptfoo/promptfoo` (guia "Test Agent Skills" e skill `promptfoo-evals`) | duas perguntas (usa a skill? melhora o trabalho?) e a terceira das vizinhas; só o `SKILL.md` muda entre versões; `skill-used` / `not-skill-used`; determinístico antes de rubrica; conferir que bom passa e ruim falha; custo e tempo só como desempate | provedores, red team, matriz de modelos (fora do papel) |
| `anthropics/prompt-eng-interactive-tutorial` | claro e direto; dados separados das instruções; formato de saída com molde; pensar antes onde a ordem importa; exemplos; permitir "não sei" e citar evidência; encadear | papel/persona como padrão (só quando muda o resultado) |
| `CheswickDEV/claude-opus-4.8-prompt-optimizer` | dimensionar pela complexidade (simples, moderada, complexa); motivo junto da regra; positivo; seguimento literal pede escopo escrito; anti-inchaço *ou* profundidade, não os dois; checagem de contradição e de exemplo que não bate; gatilho explícito de modo; entrada tratada como dado | parâmetros de API, nível de esforço, tags XML obrigatórias (variam por modelo e envelhecem) |
| `obviousworks/agentic-coding-meta-prompt` (APEX) | fases entender → planejar → executar → verificar → concluir; parar e replanejar quando sai do trilho; modo leve com escada para o completo; correção do usuário vira regra; "curto o bastante para ser lembrado" | identidade "elite", bloco de pensamento obrigatório em toda ação, regras de sigilo e de estilo de código (fora do papel) |
| He et al., *Make LLMs better zero-shot reasoners: structure-oriented autonomous reasoning* (OpenReview `rLaMcF516k`) | análise estrutural antes de resolver: componentes-chave, relações e subperguntas guiam o caminho; um revisor confere cada passo contra essa análise (o passo 10) | o sistema multiagente inteiro. O artigo foi **rejeitado** no ICLR 2025 por novidade limitada e ganho pequeno: entra como mecanismo útil, não como prova |
| complementar: `mattpocock/skills` → `writing-for-agents` | proibição sem alvo ativa o proibido; palavra-âncora; ambiente é fonte (não copie o que um comando responde); sedimento | — |
