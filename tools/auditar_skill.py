#!/usr/bin/env python3
"""Audita skills de agente (SKILL.md e arquivos da pasta). Ferramenta de quem mantém este repo:
confere que skills/agent-author continua uma skill bem formada.

Só biblioteca padrão. ERRO = quebra carregamento ou leitura (frontmatter, nome, link, caminho
de máquina). AVISO = corrigir ou justificar (gatilho, passo sem critério, frase sem efeito,
ênfase demais, regra duplicada). INFO = conferir.

Uso:
    python auditar_skill.py <pasta-da-skill | repo com várias skills> [--json]

Sai com código 1 se houver ERRO.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

IGNORAR_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", "dist", "build"}
JANELA_GATILHO = 57          # o índice de skills de alguns agentes corta aqui
MAX_DESCRICAO = 1024
LINHAS_AVISO, LINHAS_ERRO = 300, 500
MAX_ENFASE = 3
MIN_LINHA_DUPLICADA = 70

RE_NOME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# Sinal de gatilho: "Use ao/quando/para…", "Quando…", "When…" ou frase que abre com "Ao/Para <verbo>".
RE_GATILHO = re.compile(r"(?i)\b(?:use|usar|utilize|quando|when)\b|^(?:ao|para|for)\s")
RE_FLUXO_NA_DESCRICAO = re.compile(r"→|->|\b(?:primeiro|depois|em seguida|then|first)\b.*\b(?:depois|então|then|finally|por fim)\b", re.I)
RE_CAMINHO_LOCAL = re.compile(r"([A-Za-z]:\\Users\\[^\s`'\"]+|/home/[a-z0-9_-]+/|/Users/[A-Za-z0-9_-]+/)")
# "TBD" fica de fora: há times que usam para Trunk-Based Development. Sensível à caixa de
# propósito: "todo" minúsculo é português ("todo arquivo"), não pendência.
RE_PLACEHOLDER = re.compile(r"\b(TODO|FIXME|XXX)\b|\[PREENCHER\]")
RE_LINK_LOCAL = re.compile(r"`((?:references|scripts|templates|assets)/[^`\s]+)`|\]\(((?:references|scripts|templates|assets)/[^)\s]+)\)")
RE_ENFASE = re.compile(r"\b(NUNCA|SEMPRE|JAMAIS|OBRIGATÓRIO|CRÍTICO|IMPORTANTE|NEVER|ALWAYS|MUST|CRITICAL|IMPORTANT)\b")
FRASES_SEM_EFEITO = [
    "seja cuidadoso", "tenha cuidado", "boas práticas", "melhores práticas", "quando apropriado",
    "se necessário", "de forma adequada", "conforme necessário", "be careful", "best practices",
    "as needed", "when appropriate", "as appropriate", "if necessary",
]
RE_SECAO_PASSOS = re.compile(r"(?i)^#{2,3}\s+.*\b(procedimento|procedure|workflow|fluxo|passos|steps|modo|mode)\b")
RE_PRONTO = re.compile(r"(?i)pronto quando|done when|completion criteri|crit[ée]rio de pronto")


class Achados:
    def __init__(self) -> None:
        self.itens: list[tuple[str, str, str]] = []

    def add(self, nivel: str, onde: str, msg: str) -> None:
        self.itens.append((nivel, onde, msg))

    def tem_erro(self) -> bool:
        return any(n == "ERRO" for n, _, _ in self.itens)


def sem_codigo(texto: str) -> str:
    """Tira blocos ``` e trechos `inline` (exemplo não é regra) mantendo as linhas."""
    texto = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), texto, flags=re.S)
    return re.sub(r"`[^`\n]*`", "``", texto)


def sem_citacao(texto: str) -> str:
    """Tira trechos entre aspas: frase citada como exemplo do que evitar não é a regra."""
    return re.sub(r"\"[^\"\n]*\"|“[^”\n]*”", '""', texto)


def ler_frontmatter(texto: str) -> tuple[dict[str, str] | None, str, list[str]]:
    """Parser mínimo de frontmatter YAML: chaves de topo com valor escalar (simples, entre aspas
    ou bloco > |). Devolve (campos, corpo, problemas)."""
    problemas: list[str] = []
    if texto.startswith("\ufeff"):
        problemas.append("BOM antes do frontmatter")
        texto = texto[1:]
    if not texto.startswith("---\n") and not texto.startswith("---\r\n"):
        return None, texto, problemas + ["frontmatter não começa com --- no primeiro byte"]
    linhas = texto.splitlines()
    try:
        fim = next(i for i in range(1, len(linhas)) if linhas[i].strip() == "---")
    except StopIteration:
        return None, texto, problemas + ["frontmatter sem --- de fechamento"]
    campos: dict[str, str] = {}
    i = 1
    while i < fim:
        ln = linhas[i]
        m = re.match(r"^([A-Za-z_][\w-]*):\s?(.*)$", ln)
        if not m:
            i += 1
            continue
        chave, valor = m.group(1), m.group(2).strip()
        if valor in (">", "|", ">-", "|-", ">+", "|+"):
            bloco = []
            i += 1
            while i < fim and (linhas[i].startswith(" ") or not linhas[i].strip()):
                bloco.append(linhas[i].strip())
                i += 1
            sep = " " if valor.startswith(">") else "\n"
            campos[chave] = sep.join(b for b in bloco if b).strip()
            continue
        if valor and valor[0] in "\"'":
            q = valor[0]
            if len(valor) < 2 or not valor.endswith(q):
                problemas.append(f"`{chave}` com aspas sem fechar")
            valor = valor[1:-1] if valor.endswith(q) and len(valor) >= 2 else valor[1:]
            if q == '"':
                valor = valor.replace('\\"', '"')
        elif ": " in valor or valor.endswith(":"):
            problemas.append(f"`{chave}` tem `: ` sem aspas — o YAML lê como mapa; ponha entre aspas")
        elif valor.startswith(("*", "&", "!", "%", "@", "`")):
            problemas.append(f"`{chave}` começa com caractere reservado do YAML; ponha entre aspas")
        campos[chave] = valor
        i += 1
    corpo = "\n".join(linhas[fim + 1:])
    return campos, corpo, problemas


def checar_frontmatter(pasta: Path, campos: dict[str, str] | None, problemas: list[str],
                       corpo: str, a: Achados, onde: str) -> None:
    for p in problemas:
        a.add("ERRO", onde, p)
    if campos is None:
        return
    nome = campos.get("name", "")
    if not nome:
        a.add("ERRO", onde, "frontmatter sem `name`")
    else:
        if not RE_NOME.match(nome) or len(nome) > 64:
            a.add("ERRO", onde, f"`name` {nome!r}: use minúsculas, dígitos e hífen, até 64 caracteres")
        if nome != pasta.name:
            a.add("ERRO", onde, f"`name` {nome!r} difere da pasta {pasta.name!r} — o agente procura pela pasta")
    desc = campos.get("description", "")
    if not desc:
        a.add("ERRO", onde, "frontmatter sem `description` — sem ela a skill nunca dispara")
    else:
        if len(desc) > MAX_DESCRICAO:
            a.add("ERRO", onde, f"`description` com {len(desc)} caracteres (limite {MAX_DESCRICAO})")
        if not RE_GATILHO.search(desc[:JANELA_GATILHO]):
            a.add("AVISO", onde, f"os primeiros {JANELA_GATILHO} caracteres da `description` não dizem quando usar: "
                                 f"{desc[:JANELA_GATILHO]!r}")
        if RE_FLUXO_NA_DESCRICAO.search(desc):
            a.add("AVISO", onde, "`description` parece contar o fluxo — o agente segue o resumo e pula o corpo; "
                                 "deixe só quando e o quê")
    if not corpo.strip():
        a.add("ERRO", onde, "corpo vazio depois do frontmatter")


def checar_corpo(pasta: Path, texto: str, a: Achados, onde: str) -> None:
    n = texto.count("\n") + 1
    if n > LINHAS_ERRO:
        a.add("ERRO", onde, f"{n} linhas (teto {LINHAS_ERRO}) — mova detalhe de um passo só para references/")
    elif n > LINHAS_AVISO:
        a.add("AVISO", onde, f"{n} linhas (alvo < {LINHAS_AVISO}) — confira o que só um passo usa")

    limpo = sem_codigo(texto)
    if not re.search(r"(?im)^#{2,3}\s+(quando usar|when to use|uso)\b", limpo):
        a.add("AVISO", onde, "sem seção \"Quando usar\" — diga quando usar e quando não")
    if not re.search(r"(?im)^#{2,3}\s+(verifica|verification|checklist|pronto)", limpo):
        a.add("INFO", onde, "sem seção de verificação — como o agente prova que terminou?")

    # passos numerados sem critério de pronto. Critério único depois da lista (fora dos itens)
    # vale para a seção inteira.
    secoes: list[dict] = []
    for ln in limpo.splitlines():
        if re.match(r"^#{1,6}\s", ln):
            secoes.append({"passos": bool(RE_SECAO_PASSOS.match(ln)), "itens": [], "solto": []})
            continue
        if not secoes or not secoes[-1]["passos"]:
            continue
        sec = secoes[-1]
        m = re.match(r"^(\d+)\.\s", ln)
        if m:
            sec["itens"].append((m.group(1), [ln]))
        elif sec["itens"] and (ln.startswith((" ", "\t")) or not ln.strip()):
            sec["itens"][-1][1].append(ln)
        else:
            sec["solto"].append(ln)
    sem_criterio, com_criterio = [], []
    for sec in secoes:
        if not sec["passos"] or RE_PRONTO.search("\n".join(sec["solto"])):
            continue
        for num, linhas in sec["itens"]:
            (com_criterio if RE_PRONTO.search("\n".join(linhas)) else sem_criterio).append(num)
    if sem_criterio and (com_criterio or len(sem_criterio) >= 3):
        a.add("AVISO", onde, "passo(s) sem *Pronto quando*: " + ", ".join(sem_criterio))

    sem_aspas = sem_citacao(limpo).lower()
    for frase in FRASES_SEM_EFEITO:
        if frase in sem_aspas:
            a.add("AVISO", onde, f"frase sem efeito {frase!r} — troque por critério checável ou apague")
    enfase = RE_ENFASE.findall(sem_citacao(limpo))
    if len(enfase) > MAX_ENFASE:
        a.add("AVISO", onde, f"{len(enfase)} palavras de ênfase em maiúscula ({', '.join(sorted(set(enfase)))}) — "
                             "guarde para um invariante, com o motivo")

    for m in RE_PLACEHOLDER.finditer(sem_citacao(limpo)):
        a.add("ERRO", onde, f"marca de pendência {m.group(0)!r} fora de bloco de código")
        break
    for m in RE_CAMINHO_LOCAL.finditer(texto):
        a.add("ERRO", onde, f"caminho de máquina local: {m.group(0)}")

    for m in RE_LINK_LOCAL.finditer(texto):
        rel = (m.group(1) or m.group(2)).rstrip(".,;:)")
        if any(c in rel for c in "<>*{"):
            continue
        if not (pasta / rel).exists():
            a.add("ERRO", onde, f"aponta para {rel}, que não existe na pasta da skill")


def checar_pasta(pasta: Path, a: Achados) -> None:
    skill = pasta / "SKILL.md"
    onde = skill.as_posix()
    texto = skill.read_text(encoding="utf-8").replace("\r\n", "\n")
    campos, corpo, problemas = ler_frontmatter(texto)
    checar_frontmatter(pasta, campos, problemas, corpo, a, onde)
    checar_corpo(pasta, texto, a, onde)

    textos = {skill: texto}
    for sub in ("references", "templates"):
        for arq in sorted((pasta / sub).rglob("*.md")) if (pasta / sub).is_dir() else []:
            rel = arq.relative_to(pasta).as_posix()
            t = arq.read_text(encoding="utf-8").replace("\r\n", "\n")
            textos[arq] = t
            if rel not in texto and arq.name not in texto:
                a.add("AVISO", rel, "o SKILL.md não aponta para este arquivo — sem ponteiro ele nunca é lido")
            for m in RE_CAMINHO_LOCAL.finditer(t):
                a.add("ERRO", rel, f"caminho de máquina local: {m.group(0)}")
            for m in RE_PLACEHOLDER.finditer(sem_citacao(sem_codigo(t))):
                a.add("ERRO", rel, f"marca de pendência {m.group(0)!r} fora de bloco de código")
                break
    if (pasta / "scripts").is_dir():
        for arq in sorted((pasta / "scripts").iterdir()):
            if arq.is_file() and arq.suffix in {".py", ".sh", ".js", ".ps1"} and arq.name not in texto:
                a.add("AVISO", f"scripts/{arq.name}", "o SKILL.md não diz quando rodar este script")

    # fonte única: a mesma linha longa em dois arquivos da skill
    vistos: dict[str, set[str]] = defaultdict(set)
    for arq, t in textos.items():
        for ln in sem_codigo(t).splitlines():
            ln = ln.strip(" -*>#|")
            if len(ln) >= MIN_LINHA_DUPLICADA:
                vistos[ln].add(arq.relative_to(pasta).as_posix())
    for ln, onde_ln in vistos.items():
        if len(onde_ln) > 1:
            a.add("AVISO", " + ".join(sorted(onde_ln)), f"mesma linha em dois arquivos (fonte única): {ln[:60]!r}…")


def achar_skills(raiz: Path) -> list[Path]:
    if (raiz / "SKILL.md").is_file():
        return [raiz]
    achadas = []
    for p in sorted(raiz.rglob("SKILL.md")):
        if not any(parte in IGNORAR_DIRS for parte in p.relative_to(raiz).parts):
            achadas.append(p.parent)
    return achadas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audita skills de agente (SKILL.md e a pasta).")
    ap.add_argument("caminho", type=Path, help="pasta da skill ou repo com skills")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    args = ap.parse_args(argv)
    raiz = args.caminho.resolve()
    a = Achados()
    pastas = achar_skills(raiz)
    if not pastas:
        a.add("ERRO", str(raiz), "nenhum SKILL.md encontrado")
    for pasta in pastas:
        checar_pasta(pasta, a)
    for pasta in pastas:
        if not any((p / "evals").is_dir() for p in (pasta, *list(pasta.parents)[:2], raiz)):
            a.add("INFO", pasta.name, "sem evals/ — eficácia não comprovada contra linha de base")
            break

    if args.json:
        print(json.dumps([{"nivel": n, "onde": o, "msg": m} for n, o, m in a.itens], ensure_ascii=False, indent=2))
    else:
        base = raiz if raiz.is_dir() else raiz.parent
        for nivel in ("ERRO", "AVISO", "INFO"):
            for n, onde, msg in a.itens:
                if n == nivel:
                    try:
                        onde = Path(onde).resolve().relative_to(base).as_posix()
                    except (ValueError, OSError):
                        pass
                    print(f"{n:5}  {onde}: {msg}")
        cont = {n: sum(1 for x, _, _ in a.itens if x == n) for n in ("ERRO", "AVISO", "INFO")}
        print(f"\n{len(pastas)} skill(s) · {cont['ERRO']} erro · {cont['AVISO']} aviso · {cont['INFO']} info")
    return 1 if a.tem_erro() else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    sys.exit(main())
