"""Exercita a instalação mínima documentada, fora do checkout."""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstalacaoTest(unittest.TestCase):
    def test_ficha_encontra_todas_as_skills_no_pacote(self):
        with tempfile.TemporaryDirectory() as pasta:
            pacote = Path(pasta)
            for nome in ("agents", "skills"):
                shutil.copytree(ROOT / nome, pacote / nome)

            ficha = pacote / "agents/agent-author.md"
            destinos = re.findall(r"\]\(([^)]+/SKILL\.md)\)", ficha.read_text(encoding="utf-8"))
            instaladas = set((pacote / "skills").glob("*/SKILL.md"))
            self.assertTrue(instaladas)
            self.assertCountEqual([(ficha.parent / alvo).resolve() for alvo in destinos], instaladas)
