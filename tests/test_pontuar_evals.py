"""Testes do pontuador de avaliações (stdlib: python -m unittest)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "skill-author" / "scripts" / "pontuar_evals.py"

CASOS = {"skill": "x", "casos": [{
    "nome": "caso-a", "prompt": "p",
    "checagens": [
        {"id": "tem-skill", "tipo": "arquivo", "valor": "skills/*/SKILL.md"},
        {"id": "cita-r1", "tipo": "contem", "valor": "R1", "alvo": "SKILL.md"},
        {"id": "sem-todo", "tipo": "nao_contem", "valor": "todo", "ignorar_caixa": True},
        {"id": "titulo", "tipo": "regex", "valor": "(?m)^# ", "alvo": "SKILL.md"},
        {"id": "curto", "tipo": "max_linhas", "valor": 5, "alvo": "SKILL.md"},
        {"id": "tom", "tipo": "rubrica", "valor": "fala com o usuário?"},
    ]}]}


def montar(d: Path, config: str, skill: str | None, avaliacao: dict | None = None) -> None:
    run = d / "rodada" / "caso-a" / config
    (run / "saida").mkdir(parents=True)
    if skill is not None:
        p = run / "saida" / "skills" / "s" / "SKILL.md"
        p.parent.mkdir(parents=True)
        p.write_text(skill, encoding="utf-8")
    if avaliacao is not None:
        (run / "avaliacao.json").write_text(json.dumps(avaliacao), encoding="utf-8")


def rodar(*args: str) -> tuple[int, str]:
    r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


class TestPontuar(unittest.TestCase):
    def test_compara_com_e_sem_skill(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "casos.json").write_text(json.dumps(CASOS), encoding="utf-8")
            montar(d, "com_skill", "# Skill\nAtende R1.\n", {"tom": {"passou": True, "evidencia": "você"}})
            montar(d, "sem_skill", "sem título\nTODO\n")
            codigo, saida = rodar(str(d / "rodada"), "--casos", str(d / "casos.json"), "--json", str(d / "r.json"))
            self.assertEqual(codigo, 0, saida)
            self.assertIn("| caso-a | 6/6 (100%) | 2/5 (40%) +1 pend. |", saida)
            self.assertIn("+60 pontos percentuais", saida)
            self.assertIn("caso-a/tem-skill (passa em todas)", saida)
            self.assertIn("sem_skill · cita-r1", saida)
            res = json.loads((d / "r.json").read_text(encoding="utf-8"))
            self.assertEqual(res["rodada"]["configs"], ["com_skill", "sem_skill"])

    def test_pior_com_skill_e_sinalizado(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "casos.json").write_text(json.dumps(CASOS), encoding="utf-8")
            montar(d, "com_skill", None)
            montar(d, "sem_skill", "# Skill\nR1\n")
            _, saida = rodar(str(d / "rodada"), "--casos", str(d / "casos.json"))
            self.assertIn("PIOROU com com_skill: caso-a", saida)

    def test_tipo_desconhecido_falha_alto(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            casos = {"casos": [{"nome": "caso-a", "checagens": [{"id": "x", "tipo": "parece_bom"}]}]}
            (d / "casos.json").write_text(json.dumps(casos), encoding="utf-8")
            montar(d, "com_skill", "# a\n")
            r = subprocess.run([sys.executable, str(SCRIPT), str(d / "rodada"), "--casos", str(d / "casos.json")],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("tipo de checagem desconhecido", r.stderr)

    def test_gatilhos(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t, "g.json")
            p.write_text(json.dumps([
                {"consulta": "cria skill", "deve_disparar": True, "disparou": True},
                {"consulta": "minha skill não carrega", "deve_disparar": True, "disparou": False},
                {"consulta": "faz o README", "deve_disparar": False, "disparou": True, "vizinha": "readme-design"},
                {"consulta": "lista skills", "deve_disparar": False, "disparou": False},
            ]), encoding="utf-8")
            codigo, saida = rodar("--gatilhos", str(p))
            self.assertEqual(codigo, 0)
            self.assertIn("2/4 (50%) certos", saida)
            self.assertIn("NÃO DISPAROU: minha skill não carrega", saida)
            self.assertIn("(era da readme-design)", saida)

    def test_sem_argumentos_ou_rodada_inexistente(self):
        self.assertEqual(rodar()[0], 1)
        self.assertEqual(rodar("nao-existe", "--casos", "nao-existe.json")[0], 1)


if __name__ == "__main__":
    unittest.main()
