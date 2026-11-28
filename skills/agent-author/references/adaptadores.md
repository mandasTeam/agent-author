# Adaptadores: da ficha para o formato do projeto

Leia no passo 12. A ficha é a fonte; o arquivo do framework deriva dela. A tabela é um ponto de
partida, não uma fonte: nome de campo, parâmetro e método mudam entre versões, então confira cada
um no código do projeto (como os outros agentes já estão escritos) ou na documentação da versão
instalada antes de gravar. O que não conseguir conferir vai marcado no relatório como não
conferido.

## Como descobrir o formato

1. Procure agentes que já existem no repositório e copie o formato deles: o vizinho é o melhor
   molde, e chave que ele já usa conta como conferida.
2. Sem vizinho: veja as dependências (`pyproject.toml`, `requirements*.txt`, `package.json`) e os
   imports para saber o framework e a versão.
3. Sem framework: a ficha já é prompt de sistema (corpo) e contrato (Entrada e Saída). O código
   do orquestrador usa o bloco `json` da Saída para validar a resposta.

## Mapa por conceito

| Ficha | Subagente do Claude Code | CrewAI | OpenAI Agents SDK |
|---|---|---|---|
| arquivo | `.claude/agents/<name>.md` | `config/agents.yaml` e `config/tasks.yaml` | código Python |
| `name` | `name:` no frontmatter | chave do agente no YAML | `Agent(name=...)` |
| `description` | `description:` (é por ela que o agente principal decide delegar) | sem campo próprio: ela se resume em `role` e `goal` | descrição do agente como ferramenta (`as_tool(tool_name=..., tool_description=...)`) ou do handoff |
| Papel | corpo do arquivo | `role` = função e domínio; `goal` = objetivo com critério; `backstory` só se mudar o resultado | `instructions` |
| Procedimento, Limites | corpo do arquivo | `description` da task | `instructions` |
| Saída | corpo do arquivo, com o molde | `expected_output` da task | `output_type` |
| Ferramentas | `tools:` (lista; sem o campo, herda todas) | `tools` | `tools` |
| Vizinhos de handoff | — (quem delega é o agente principal) | delegação entre agentes: conferir na versão instalada | `handoffs` |
| `modelo` | `model:` | `llm` | modelo do agente: conferir o parâmetro |
| `max_iteracoes` | limite no chamador | conferir na versão instalada | limite de turnos na execução: conferir o parâmetro |
| Portão humano | permissões e hooks do Claude Code no projeto | conferir na versão instalada | guardrails ou portão no código do orquestrador |

Origem do mapa: os campos do OpenAI Agents SDK citados (`name`, `instructions`, `tools`,
`handoffs`, `output_type`, `as_tool`) aparecem nos exemplos do guia "A practical guide to building
agents" da OpenAI. `role`, `goal`, `backstory`, `tools`, `llm`, `description` e `expected_output`
aparecem no guia "Crafting effective agents" da CrewAI. O frontmatter do subagente do Claude Code (`name`,
`description`, `tools`, `model`) segue a documentação do Claude Code. As demais células dizem
"conferir" porque o nome muda entre versões.

## Outros frameworks

- **LangGraph:** o agente vira um nó; o contrato de Entrada e Saída vira o pedaço do estado que o
  nó lê e escreve, e o portão humano vira uma interrupção do grafo. Confira a API de estado e de
  interrupção na versão instalada.
- **Microsoft Agent Framework:** a documentação da Microsoft (Azure Architecture Center, "Padrões
  de orquestração de agentes de IA") diz que ele tem suporte nativo às orquestrações sequencial,
  simultânea, chat em grupo, handoff e magêntica. Escolha a orquestração pelo padrão da ficha e
  confira a API na versão instalada.
- **Outro:** procure na documentação dele os equivalentes de instrução, ferramentas, formato de
  saída, limite de turnos e aprovação humana, e preencha uma linha deste mapa no relatório.

## Depois de traduzir

- [ ] Contrato de Saída presente no arquivo traduzido (no prompt, no tipo de saída, ou nos dois)
- [ ] Lista de ferramentas igual à da ficha, nem uma a mais
- [ ] `max_iteracoes` e portões aplicados onde o framework permite; o resto, no orquestrador
- [ ] Cada nome de campo conferido numa fonte, ou marcado como não conferido
