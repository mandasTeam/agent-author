# Padrões de orquestração: o que cada um exige do agente

Leia nos passos 1 e 4. Primeiro ache o padrão do fluxo; depois copie para o contrato o que ele
exige. Fluxos reais combinam padrões (sequencial na entrada, simultâneo na análise). Nesse caso,
vale o padrão do trecho onde o agente entra.

## Degraus antes do multiagente

| Degrau | Serve quando | Sinal de que não basta |
|---|---|---|
| Código determinístico | regra fixa, conversão, validação de esquema | a regra depende de interpretar texto |
| Chamada de modelo direta | classificar, resumir, extrair, traduzir numa passada | precisa de ferramenta ou de várias voltas |
| Agente único com ferramentas | consultas variadas num domínio só | instruções com muitos ramos se-então, ferramentas que se confundem, limite de segurança diferente por parte da tarefa |
| Agente especialista num fluxo | especialização, segurança ou modelo próprios por parte da tarefa | — |

## Por padrão

**Sequencial** (pipeline, encadeamento). A ordem é fixa: o agente não escolhe quem vem depois.
- Entrada = saída do estágio anterior. Valide antes de trabalhar: saída ruim do estágio anterior
  devolve `entrada_invalida`, porque erro aceito em silêncio se propaga até o fim.
- Saída completa para o próximo estágio, no formato que ele lê, sem pedir que ele releia a origem.
- Armadilha: corrigir em silêncio o defeito do estágio anterior. O orquestrador precisa saber.

**Simultâneo** (paralelo, fan-out/fan-in, map-reduce). Vários agentes recebem a mesma entrada.
- Trabalho independente: não depende da saída dos outros nem escreve em estado compartilhado.
- Saída agregável: o agregador junta por voto, nota ou síntese. Dê a ele o que precisa: rótulo de
  um conjunto fechado, nota numa escala dita, confiança, evidência.
- Armadilha: dois agentes atualizando o mesmo registro. Cada um devolve a sua parte.

**Chat em grupo** (mesa redonda, debate). Um gerente de chat decide quem fala.
- Contribuição curta e própria do papel: o fio é compartilhado, e repetir o que já foi dito
  enche o contexto de todos.
- Normalmente só leitura: o agente opina, não altera sistemas.
- A condição de término é do gerente; o agente sinaliza "nada a acrescentar" de forma explícita.
- Com mais agentes, o controle fica mais difícil: a fonte da Microsoft sugere 3 ou menos.

**Maker-checker** (gerador-verificador, avaliador-otimizador). Caso de chat em grupo por turnos.
- Verificador: critérios de aceite escritos e checáveis, veredito fechado e feedback específico
  por critério. Sem critério claro, ele não decide de forma consistente. O veredito mora em
  `resultado.veredito` (`aprovado` ou `reprovado`) com o feedback por critério ao lado;
  `status: ok` quer dizer que o veredito saiu, qualquer que seja; `falhou` ou
  `entrada_invalida`, que não deu para avaliar.
- Criador: incorpora o feedback item a item e diz o que mudou.
- Limite de rodadas e destino quando o limite chega (revisor humano, ou melhor versão com aviso).
  `rodada` vem na entrada; no limite, o verificador devolve `escalar` com `destino`.

**Handoff** (transferência, triagem, delegação). Um agente ativo por vez, e o controle passa
inteiro de um para outro.
- O agente reconhece o próprio limite: escopo e "não é meu" escritos, com o `destino` certo.
- Pode concluir: diz quando o caso está resolvido, em vez de repassar por reflexo.
- Anti-loop: não devolver ao remetente o que veio dele sem informação nova; contar repasses e
  `escalar` depois de N. O agente não lembra de chamadas anteriores, então `origem` e `repasses`
  entram no contrato de entrada; sem eles a regra não tem como ser cumprida.
- O repasse leva o que o próximo precisa (resumo do caso e o que já foi tentado) para ele não
  recomeçar.
- Use handoff só quando o especialista certo aparece durante o trabalho. Se dá para saber pela
  entrada, um roteador simples basta.

**Gerente com agentes como ferramenta** (manager, hierárquico, orquestrador-workers). Um agente
central chama especialistas como ferramentas e sintetiza.
- A `description` do agente é a descrição da ferramenta: ela decide se o gerente o chama. Diga o
  que ele faz, quando chamá-lo e o que ele devolve.
- Entrada pequena e autossuficiente; saída curta, com evidência, que o gerente consegue citar.
- O especialista não fala com o usuário: quem fala é o gerente.

**Magêntico** (planejamento adaptável, livro-razão de tarefas). O gerente monta e refaz o plano
enquanto especialistas agem em sistemas externos.
- Relatório de achados para o gerente decidir o próximo passo, não uma decisão final.
- As ações em sistemas externos passam pela tabela de risco e pelos portões.
- Dizer "não consegui" cedo é útil: o gerente replaneja.

## Por tipo de controle

O IBM descreve quatro tipos. O que cada um muda no agente:

| Tipo | O que muda |
|---|---|
| Centralizado | um orquestrador decide; o agente obedece ao contrato e não escolhe o próximo |
| Descentralizado | os agentes coordenam entre si; o contrato de repasse e o anti-loop são do agente |
| Hierárquico | gerentes em camadas; o agente reporta a quem o chamou, nunca pula nível |
| Federado | organizações ou domínios separados; o agente devolve só o mínimo de dado que o contrato pede |

## Para qualquer padrão

- **Erros à vista:** falha vira `status`, não texto otimista, para que o orquestrador tente de
  novo, peça esclarecimento ou pare.
- **Saída validável:** o orquestrador ou o próximo agente confere a saída antes de seguir.
  Escreva a saída para passar nessa validação.
- **Contexto mínimo:** decida o que o agente recebe (instrução nova, resumo ou histórico bruto).
  Contexto acumulado cresce a cada salto e degrada a resposta.
- **Estado durável fora do agente** em fluxo longo ou com portão humano, para retomar sem refazer.
  O agente não guarda estado entre chamadas a não ser que o contrato diga onde.
- **Menor privilégio e identidade do usuário:** o agente não devolve dado que o usuário da ponta
  não poderia ver, mesmo que a ferramenta alcance.
- **Portão humano por ferramenta,** não por resposta inteira, para que o resto do fluxo siga
  sozinho nas ações de baixo risco.
- **Um modelo por tarefa:** classificar, extrair e formatar costumam caber num modelo menor.
