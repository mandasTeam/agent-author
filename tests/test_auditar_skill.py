"""Testes do auditor com skills sintéticas (stdlib: python -m unittest)."""

import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "skills" / "skill-author" / "scripts" / "auditar_skill.py"

BOA = """\
---
name: gerar-changelog
description: "Use ao gerar changelog ou release notes a partir do git log; ao preparar uma versão. Entrega notas agrupadas por tipo."
---

# Gerar changelog

Commits → grupos → notas. A regra: cada linha fala com quem usa, não com quem escreveu.

## Quando usar

- Release nova. Não use para resumo de PR isolado.

## Procedimento

1. **Ler o log.** `git log <tag>..HEAD`. *Pronto quando:* a lista de commits está salva.
2. **Agrupar.** Por tipo de commit. *Pronto quando:* todo commit tem grupo ou motivo de corte.

## Verificação

- [ ] Toda linha com o número do PR
"""


def rodar(arquivos: dict[str, str], alvo: str = "gerar-changelog") -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as d:
        for nome, conteudo in arquivos.items():
            p = Path(d, nome)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(textwrap.dedent(conteudo), encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), str(Path(d, alvo))], capture_output=True,
                           text=True, encoding="utf-8")
        return r.returncode, r.stdout


class TestAuditor(unittest.TestCase):
    def test_skill_boa_nao_tem_erro_nem_aviso(self):
        codigo, saida = rodar({"gerar-changelog/SKILL.md": BOA})
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("AVISO", saida)
        self.assertNotIn("ERRO", saida)

    def test_sem_frontmatter_e_erro(self):
        codigo, saida = rodar({"gerar-changelog/SKILL.md": "# Sem frontmatter\n\ntexto\n"})
        self.assertEqual(codigo, 1)
        self.assertIn("primeiro byte", saida)

    def test_nome_diferente_da_pasta_e_erro(self):
        codigo, saida = rodar({"gerar-changelog/SKILL.md": BOA.replace("name: gerar-changelog", "name: changelog")})
        self.assertEqual(codigo, 1)
        self.assertIn("difere da pasta", saida)

    def test_dois_pontos_sem_aspas_e_erro(self):
        skill = BOA.replace('description: "Use ao gerar', "description: Use: ao gerar").replace('versão."', "versão.")
        codigo, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertEqual(codigo, 1)
        self.assertIn("sem aspas", saida)

    def test_description_em_bloco_dobrado_e_lida(self):
        skill = BOA.replace('description: "Use ao gerar changelog ou release notes a partir do git log; ao preparar uma versão. Entrega notas agrupadas por tipo."',
                            "description: >\n  Use ao gerar changelog a partir do git log.\n  Entrega notas por tipo.")
        codigo, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("sem `description`", saida)

    def test_gatilho_tardio_e_fluxo_na_description_viram_aviso(self):
        skill = BOA.replace("Use ao gerar changelog ou release notes a partir do git log; ao preparar uma versão.",
                            "Ferramenta completa e robusta de notas de versão para times: lê o log → agrupa → escreve.")
        _, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertIn("não dizem quando usar", saida)
        self.assertIn("contar o fluxo", saida)

    def test_passo_sem_criterio_vira_aviso(self):
        skill = BOA.replace(" *Pronto quando:* todo commit tem grupo ou motivo de corte.", "")
        _, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertIn("sem *Pronto quando*: 2", saida)

    def test_frase_sem_efeito_e_enfase_viram_aviso(self):
        skill = BOA.replace("A regra: cada linha", "NUNCA erre. SEMPRE revise. É CRÍTICO e IMPORTANTE. "
                            "Siga as boas práticas. A regra: cada linha")
        _, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertIn("boas práticas", saida)
        self.assertIn("palavras de ênfase", saida)

    def test_citacao_e_codigo_nao_contam_como_regra(self):
        skill = BOA.replace("## Verificação", 'Troque "seja cuidadoso" e "NUNCA", "SEMPRE", "CRÍTICO", "MUST" por critério.\n'
                                              "```\nTODO: exemplo\n```\n\n## Verificação")
        codigo, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertEqual(codigo, 0, saida)
        self.assertNotIn("AVISO", saida)

    def test_todo_minusculo_portugues_nao_e_pendencia(self):
        skill = BOA.replace("## Verificação", "Vale para todo commit da versão.\n\n## Verificação")
        codigo, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertEqual(codigo, 0, saida)

    def test_link_quebrado_caminho_local_e_pendencia_sao_erro(self):
        skill = BOA.replace("## Verificação", "Detalhe em `references/falta.md`. Clone em C:\\Users\\fulano\\repo.\n"
                                              "TODO revisar.\n\n## Verificação")
        codigo, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertEqual(codigo, 1)
        self.assertIn("references/falta.md", saida)
        self.assertIn("caminho de máquina local", saida)
        self.assertIn("marca de pendência", saida)

    def test_referencia_sem_ponteiro_e_linha_duplicada(self):
        longa = "Cada linha do changelog fala com quem usa o produto e termina com o número do PR entre parênteses."
        skill = BOA.replace("## Verificação", longa + "\n\n## Verificação")
        _, saida = rodar({"gerar-changelog/SKILL.md": skill,
                          "gerar-changelog/references/orfa.md": "# Órfã\n\n" + longa + "\n"})
        self.assertIn("não aponta para este arquivo", saida)
        self.assertIn("fonte única", saida)

    def test_skill_longa_demais(self):
        skill = BOA + "\n".join(f"- linha {i}" for i in range(520))
        codigo, saida = rodar({"gerar-changelog/SKILL.md": skill})
        self.assertEqual(codigo, 1)
        self.assertIn("teto 500", saida)

    def test_repo_com_varias_skills_e_json(self):
        with tempfile.TemporaryDirectory() as d:
            for nome in ("gerar-changelog", "outra"):
                p = Path(d, "skills", nome, "SKILL.md")
                p.parent.mkdir(parents=True)
                p.write_text(BOA.replace("name: gerar-changelog", f"name: {nome}"), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), d, "--json"], capture_output=True,
                               text=True, encoding="utf-8")
            itens = json.loads(r.stdout)
            self.assertEqual(r.returncode, 0)
            self.assertTrue(all(i["nivel"] != "ERRO" for i in itens))

    def test_a_propria_skill_passa(self):
        r = subprocess.run([sys.executable, str(SCRIPT), str(RAIZ / "skills" / "skill-author")],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("AVISO", r.stdout)


if __name__ == "__main__":
    unittest.main()
