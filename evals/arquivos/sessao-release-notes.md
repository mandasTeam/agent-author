# Transcrição: release notes do acme-billing (sessão de 12/09)

**Usuário:** gera as release notes da v2.4.0 do acme-billing a partir do git log desde a v2.3.0

**Agente:** rodei `git log v2.3.0..HEAD --oneline` e listei os 37 commits em ordem cronológica.

**Usuário:** não, assim ninguém lê. agrupa por tipo de commit (feat, fix, perf), e ignora chore e ci

**Agente:** agrupei em Novidades (feat), Correções (fix) e Desempenho (perf); chore e ci fora. 22 itens.

**Usuário:** tira o hash do commit e põe o número do PR no fim de cada linha, tipo (#412). e escreve pro cliente, não pro dev: "Corrige cálculo de juros em boleto vencido", não "fix(boleto): juros calc"

**Agente:** reescrevi cada linha para o cliente, com o PR no fim. Commits sem PR ficaram sem número.

**Usuário:** isso. e se tiver commit com BREAKING CHANGE no corpo, abre uma seção "Atenção" no topo. salva em docs/releases/v2.4.0.md

**Agente:** um commit tinha BREAKING CHANGE (remoção do endpoint /v1/faturas); criei a seção Atenção no topo e salvei em docs/releases/v2.4.0.md.

**Usuário:** perfeito, é assim toda release.
