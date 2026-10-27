# Modelos

Esqueletos copiáveis. Seção sem conteúdo real na skill não entra: título vazio "para depois"
vira ruído no contexto de todo uso.

## Rascunho da análise estrutural (passo 2, não vai para a skill)

```markdown
Objetivo: <resultado verificável, uma frase>
Componentes: <entradas> · <saídas> · <ferramentas> · <artefatos> · <pessoas>
Relações:
- <A> antes de <B> porque <motivo>
- <C> e <D> em paralelo
- bifurca em <condição>: <modo 1> | <modo 2>
Subperguntas → destino:
1. <pergunta> → passo <n>
2. <pergunta> → modo <nome>
3. <pergunta> → cortada: <motivo>
Falhas da linha de base → linha que corrige:
- <falha observada no caso X> → passo <n> / armadilha <nome>
```

## `SKILL.md`

```markdown
---
name: <nome-da-pasta>
description: "Use ao <gatilho principal em até 57 caracteres>; ao <contexto 2>; ao <contexto 3>, mesmo que o usuário não diga <termo>. <O que entrega, uma frase.>"
license: MIT
---

# <Nome>

<Entrada> → <etapa> → <etapa> → <saída>. A regra que sustenta tudo: **<a regra central, uma
frase>.** <Por que ela importa, uma frase.>

## Quando usar

- <situação real> → **<modo ou procedimento>**.
- <situação real>.

Não use para: <quase-acerto> (<onde vai>).

**Fora desta skill:** <papel vizinho> (skill `<vizinha>`).

## Procedimento

1. **<Verbo + objeto>.** <O que fazer, com escopo escrito e o motivo quando não é óbvio.>
   *Pronto quando:* <condição que dá para conferir>.
2. **<Verbo + objeto>.** Detalhes em `references/<tema>.md` (leia quando <condição>).
   *Pronto quando:* <condição>.

## Modo <nome> (<o que dispara este modo>)

1. <passo>. *Pronto quando:* <condição>.

## Armadilhas

- **<Sintoma que parece certo e não é>.** <Por que acontece> e <o que fazer>.

## Verificação

- [ ] <critério do resultado, não da atividade>
```

`name` igual ao nome da pasta, em minúsculas com hífen, até 64 caracteres. `description` até
1024 caracteres no total; o índice de alguns agentes mostra só os primeiros 57.

## `evals/casos.json`

```json
{
  "skill": "<nome>",
  "casos": [
    {
      "nome": "<slug-que-diz-o-que-testa>",
      "prompt": "<pedido como o usuário escreveria, com contexto e caminhos>",
      "arquivos": ["evals/arquivos/<entrada>"],
      "esperado": "<o resultado bom, em uma ou duas frases>",
      "checagens": [
        {"id": "<o-que-confere>", "tipo": "contem", "valor": "<trecho>", "alvo": "*.md"},
        {"id": "<o-que-confere>", "tipo": "nao_contem", "valor": "<trecho>", "ignorar_caixa": true},
        {"id": "<o-que-confere>", "tipo": "regex", "valor": "(?m)^## <Título>$", "alvo": "<arquivo>"},
        {"id": "<o-que-confere>", "tipo": "arquivo", "valor": "tests/test_*.py"},
        {"id": "<o-que-confere>", "tipo": "max_linhas", "valor": 120, "alvo": "<arquivo>"},
        {"id": "<o-que-confere>", "tipo": "rubrica", "valor": "<pergunta de sim ou não sobre a saída>"}
      ]
    }
  ]
}
```

Tipos: `contem`, `nao_contem`, `regex`, `nao_regex`, `arquivo`, `max_linhas`, `rubrica`.
`id` único dentro do caso; ele aparece no relatório, então diga o que confere.

## `evals/gatilhos.json`

```json
[
  {"consulta": "<pedido real que deve carregar a skill>", "deve_disparar": true},
  {"consulta": "<quase-acerto: mesmo vocabulário, outra necessidade>", "deve_disparar": false,
   "vizinha": "<skill que deveria vencer, se houver>"}
]
```

O resultado do teste é a mesma lista com `"disparou": true|false` em cada item.
