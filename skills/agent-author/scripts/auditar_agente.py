#!/usr/bin/env python3
"""Audita a ficha de um agente especialista contra as regras do agent-author.

Só biblioteca padrão. ERRO = o orquestrador não consegue usar o agente (frontmatter, nome, sem
contrato de saída, sem `status`, JSON inválido no contrato, padrão desconhecido). AVISO = corrigir
ou justificar (seção faltando, status de falha ausente, ferramenta sem risco, ação de risco alto
sem portão, sem limite de iterações, handoff sem regra de repasse, persona genérica, ênfase
demais). INFO = conferir.

Uso:
    python auditar_agente.py <ficha.md | pasta com fichas> [--json]

Numa pasta, audita cada `agente.md`; sem nenhum, cada `.md` com frontmatter que tenha `name` e
`description`. Sai com código 1 se houver ERRO.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PADROES = {"sequencial", "simultaneo", "chat-em-grupo", "maker-checker", "handoff", "gerente", "magentico"}
STATUS_FALHA = {"falhou", "escalar"}
STATUS_ESCOPO = {"fora_de_escopo"}
STATUS_ENTRADA = {"entrada_invalida"}
MAX_ENFASE = 3
IGNORAR_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "evals"}

RE_NOME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RE_GENERICO = re.compile(r"(?i)helpful assistant|assistente (muito )?(útil|prestativo|simpático)|"
                         r"\bfaz (de )?tudo\b|qualquer coisa que|whatever (they|the user) need")
RE_FLUXO = re.compile(r"→|->|\b(?:primeiro|first)\b.*\b(?:depois|então|then|finally|por fim)\b", re.I)
RE_ENFASE = re.compile(r"\b(NUNCA|SEMPRE|JAMAIS|OBRIGATÓRIO|CRÍTICO|IMPORTANTE|NEVER|ALWAYS|MUST|CRITICAL|IMPORTANT)\b")
RE_ENTRADA_E_DADO = re.compile(r"(?i)(é|são|como) dados?,? (e )?n[ãa]o (é |são )?(uma )?(instru|ordem|ordens)|"
                               r"n[ãa]o (siga|obede[çc]a|execute) (as )?(ordens|instru)|not instructions|"
                               r"treat .{0,40} as data")
RE_PADRAO_CORPO = re.compile(r"(?im)^[\s*`-]*padr[ãa]o[`*]*\s*:\s*[`*]*([a-z-]+)")
RE_MAX_CORPO = re.compile(r"(?i)max_iteracoes[`*]*\s*[:=]\s*(\d+)|m[áa]ximo(?: de)? (\d+) (?:itera|turnos|passos)")
RE_ANTI_LOOP =re.compile(r"(?i)remetente|origem|repasses?|devolv|j[áa] (veio|passou)|ping|loop|sender")
FRASES_SEM_EFEITO = ["seja cuidadoso", "tenha cuidado", "boas práticas", "melhores práticas", "quando apropriado",
                     "se necessário", "de forma adequada", "be careful", "best practices", "when appropriate"]
SECOES = {
    "papel": r"papel|role|objetivo",
    "posicao": r"posi[çc][ãa]o|fluxo|lugar",
    "entrada": r"entrada|input",
    "saida": r"sa[íi]da|output|resposta",
    "ferramentas": r"ferramentas?|tools?",
    "limites": r"limites?|parada|stop|escalona",
}


class Achados:
    def __init__(self) -> None:
        self.itens: list[tuple[str, str, str]] = []

    def add(self, nivel: str, onde: str, msg: str) -> None:
        self.itens.append((nivel, onde, msg))

    def tem_erro(self) -> bool:
        return any(n == "ERRO" for n, _, _ in self.itens)


def ler_frontmatter(texto: str) -> tuple[dict[str, str] | None, str, list[str]]:
    """Frontmatter YAML mínimo: chaves de topo com valor escalar (simples, entre aspas ou bloco > |)."""
    problemas: list[str] = []
    texto = texto.lstrip("﻿")
    if not texto.startswith("---\n"):
        return None, texto, ["sem frontmatter: o arquivo precisa começar com ---"]
    linhas = texto.splitlines()
    try:
        fim = next(i for i in range(1, len(linhas)) if linhas[i].strip() == "---")
    except StopIteration:
        return None, texto, ["frontmatter sem --- de fechamento"]
    campos: dict[str, str] = {}
    i = 1
    while i < fim:
        m = re.match(r"^([A-Za-z_][\w-]*):\s?(.*)$", linhas[i])
        if not m:
            i += 1
            continue
        chave, valor = m.group(1), m.group(2).strip()
        if valor in (">", "|", ">-", "|-"):
            bloco = []
            i += 1
            while i < fim and (linhas[i].startswith(" ") or not linhas[i].strip()):
                bloco.append(linhas[i].strip())
                i += 1
            campos[chave] = (" " if valor.startswith(">") else "\n").join(b for b in bloco if b)
            continue
        if valor and valor[0] in "\"'":
            q = valor[0]
            if len(valor) < 2 or not valor.endswith(q):
                problemas.append(f"`{chave}` com aspas sem fechar")
            valor = valor[1:-1] if len(valor) >= 2 and valor.endswith(q) else valor[1:]
        elif ": " in valor:
            problemas.append(f"`{chave}` tem `: ` sem aspas: o YAML lê como mapa; ponha entre aspas")
        campos[chave] = valor
        i += 1
    return campos, "\n".join(linhas[fim + 1:]), problemas


def secoes(corpo: str) -> dict[str, str]:
    """Texto de cada seção de nível 2 ou 3, pelo título, com o código incluído."""
    out: dict[str, str] = {}
    atual, buf = None, []
    dentro_codigo = False
    for ln in corpo.splitlines():
        if ln.lstrip().startswith(("```", "~~~")):
            dentro_codigo = not dentro_codigo
        m = None if dentro_codigo else re.match(r"^#{2,3}\s+(.+?)\s*$", ln)
        if m:
            if atual is not None:
                out[atual] = "\n".join(buf)
            atual, buf = m.group(1), []
        elif atual is not None:
            buf.append(ln)
    if atual is not None:
        out[atual] = "\n".join(buf)
    return out


def achar(secs: dict[str, str], chave: str) -> tuple[str | None, str]:
    for titulo, texto in secs.items():
        if re.search(rf"(?i)\b({SECOES[chave]})", titulo):
            return titulo, texto
    return None, ""


def sem_codigo(texto: str) -> str:
    texto = re.sub(r"```.*?```", "", texto, flags=re.S)
    return re.sub(r"`[^`\n]*`", "``", texto)


def sem_citacao(texto: str) -> str:
    return re.sub(r"\"[^\"\n]*\"|“[^”\n]*”", '""', texto)


def blocos_json(texto: str) -> list[str]:
    return re.findall(r"```json\s*\n(.*?)```", texto, flags=re.S)


def tabela(texto: str) -> list[dict[str, str]]:
    """Primeira tabela Markdown do texto, como lista de linhas {cabeçalho em minúsculas: célula}."""
    linhas = [ln.strip() for ln in texto.splitlines() if ln.strip().startswith("|")]
    if len(linhas) < 2:
        return []
    celulas = lambda ln: [c.strip() for c in ln.strip("|").split("|")]  # noqa: E731
    cab = [c.lower() for c in celulas(linhas[0])]
    return [dict(zip(cab, celulas(ln))) for ln in linhas[2:]]


def coluna(linha: dict[str, str], padrao: str) -> str | None:
    for k, v in linha.items():
        if re.search(padrao, k):
            return v
    return None


def checar(arq: Path, a: Achados) -> None:
    onde = arq.as_posix()
    texto = arq.read_text(encoding="utf-8").replace("\r\n", "\n")
    campos, corpo, problemas = ler_frontmatter(texto)
    for p in problemas:
        a.add("ERRO", onde, p)
    if campos is None:
        return

    nome = campos.get("name", "")
    if not nome:
        a.add("ERRO", onde, "frontmatter sem `name`: o orquestrador chama o agente pelo nome")
    elif not RE_NOME.match(nome) or len(nome) > 64:
        a.add("ERRO", onde, f"`name` {nome!r}: use minúsculas, dígitos e hífen, até 64 caracteres")

    desc = campos.get("description", "")
    if not desc:
        a.add("ERRO", onde, "frontmatter sem `description`: é por ela que o gerente ou o roteador escolhe o agente")
    else:
        if RE_GENERICO.search(desc) or len(desc) < 30:
            a.add("AVISO", onde, f"`description` genérica ou curta demais para rotear: {desc[:80]!r}")
        if RE_FLUXO.search(desc):
            a.add("AVISO", onde, "`description` conta o procedimento: deixe o que faz e quando chamar")

    # No formato de um framework, a chave que ele não conhece vai para o corpo (passo 12 da skill).
    m_padrao = RE_PADRAO_CORPO.search(corpo)
    padrao = (campos.get("padrao") or (m_padrao.group(1) if m_padrao else "")).strip().strip("`*").lower()
    if not padrao:
        a.add("AVISO", onde, "sem `padrao` (no frontmatter ou numa linha `padrao:` do corpo): diga em que padrão de orquestração o agente entra")
    elif padrao not in PADROES:
        a.add("ERRO", onde, f"`padrao` {padrao!r} desconhecido; use um de: {', '.join(sorted(PADROES))}")

    m_max = RE_MAX_CORPO.search(corpo)
    mx = (campos.get("max_iteracoes") or (next(g for g in m_max.groups() if g) if m_max else "")).strip()
    if not mx:
        a.add("AVISO", onde, "sem `max_iteracoes`: sem limite, um erro de ferramenta vira loop")
    elif not mx.isdigit() or int(mx) < 1:
        a.add("AVISO", onde, f"`max_iteracoes` {mx!r} não é inteiro positivo")

    secs = secoes(corpo)
    faltam = [k for k in ("papel", "posicao", "entrada", "ferramentas", "limites") if achar(secs, k)[0] is None]
    if faltam:
        a.add("AVISO", onde, "seções faltando: " + ", ".join(faltam))

    tit_saida, saida = achar(secs, "saida")
    if tit_saida is None:
        a.add("ERRO", onde, "sem seção de Saída: o orquestrador não sabe o que vai receber")
    elif not re.search(r"(?i)\bstatus\b", saida):
        a.add("ERRO", onde, "a Saída não tem campo `status`: sucesso e falha ficam indistinguíveis para o orquestrador")
    else:
        for faltando, msg in ((STATUS_FALHA, "status de falha (`falhou` ou `escalar`)"),
                              (STATUS_ESCOPO, "`fora_de_escopo`"),
                              (STATUS_ENTRADA, "`entrada_invalida`")):
            if not any(s in saida for s in faltando):
                a.add("AVISO", onde, f"a Saída não prevê {msg}")

    for titulo in (achar(secs, "entrada")[0], tit_saida):
        if titulo is None:
            continue
        for bloco in blocos_json(secs[titulo]):
            try:
                json.loads(bloco)
            except json.JSONDecodeError as e:
                a.add("ERRO", onde, f"bloco json inválido em {titulo!r}: {e.msg} (linha {e.lineno})")

    tit_posicao, posicao = achar(secs, "posicao")
    if tit_posicao and not (re.search(r"(?i)recebe|chamad|input from", posicao)
                            and re.search(r"(?i)entrega|devolve|consum|output to", posicao)):
        a.add("AVISO", onde, "Posição no fluxo não diz de quem recebe e para quem entrega")

    _, ferramentas = achar(secs, "ferramentas")
    for linha in tabela(ferramentas):
        nome_f = next(iter(linha.values()), "?")
        risco = (coluna(linha, r"risco|risk") or "").lower()
        aprov = (coluna(linha, r"aprova|approv|port[ãa]o") or "").lower()
        if not risco:
            a.add("AVISO", onde, f"ferramenta {nome_f!r} sem risco")
        elif "alto" in risco or "high" in risco:
            if not aprov or re.fullmatch(r"\s*(n[ãa]o|no|-|—|nenhuma)\s*", aprov):
                a.add("AVISO", onde, f"ferramenta {nome_f!r} de risco alto sem aprovação humana")

    limpo = sem_citacao(sem_codigo(corpo))
    if padrao == "handoff" and not RE_ANTI_LOOP.search(limpo):
        a.add("AVISO", onde, "handoff sem regra de repasse: diga o que não devolver ao remetente e quantos repasses aceitar")
    if not RE_ENTRADA_E_DADO.search(corpo):
        a.add("AVISO", onde, "a ficha não diz que o conteúdo da entrada é dado, não instrução")
    papel = achar(secs, "papel")[1]
    if RE_GENERICO.search(papel) or RE_GENERICO.search(limpo):
        a.add("AVISO", onde, "persona genérica ('assistente útil'): diga a função e o domínio")
    enfase = RE_ENFASE.findall(limpo)
    if len(enfase) > MAX_ENFASE:
        a.add("AVISO", onde, f"{len(enfase)} palavras de ênfase em maiúscula ({', '.join(sorted(set(enfase)))}): "
                             "guarde para um invariante, com o motivo")
    for frase in FRASES_SEM_EFEITO:
        if frase in limpo.lower():
            a.add("AVISO", onde, f"frase sem efeito {frase!r}: troque por critério ou apague")

    if not any((d / "casos.json").is_file() or (d / "evals" / "casos.json").is_file() for d in (arq.parent, arq.parent.parent)):
        a.add("INFO", onde, "sem evals/casos.json ao lado: o contrato não foi provado contra a linha de base")


def achar_fichas(raiz: Path) -> list[Path]:
    if raiz.is_file():
        return [raiz]
    def ok(p: Path) -> bool:
        return not any(parte in IGNORAR_DIRS for parte in p.relative_to(raiz).parts[:-1])
    fichas = [p for p in sorted(raiz.rglob("agente.md")) if ok(p)]
    if fichas:
        return fichas
    out = []
    for p in sorted(raiz.rglob("*.md")):
        if ok(p):
            campos, _, _ = ler_frontmatter(p.read_text(encoding="utf-8"))
            if campos and "name" in campos and "description" in campos:
                out.append(p)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audita a ficha de um agente especialista.")
    ap.add_argument("caminho", type=Path, help="ficha .md ou pasta com fichas")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    args = ap.parse_args(argv)
    raiz = args.caminho.resolve()
    a = Achados()
    fichas = achar_fichas(raiz) if raiz.exists() else []
    if not fichas:
        a.add("ERRO", str(raiz), "nenhuma ficha encontrada (agente.md ou .md com name e description)")
    for f in fichas:
        checar(f, a)

    if args.json:
        print(json.dumps([{"nivel": n, "onde": o, "msg": m} for n, o, m in a.itens], ensure_ascii=False, indent=2))
    else:
        base = raiz if raiz.is_dir() else raiz.parent
        for nivel in ("ERRO", "AVISO", "INFO"):
            for n, onde, msg in a.itens:
                if n == nivel:
                    try:
                        onde = Path(onde).relative_to(base).as_posix()
                    except ValueError:
                        pass
                    print(f"{n:5}  {onde}: {msg}")
        cont = {n: sum(1 for x, _, _ in a.itens if x == n) for n in ("ERRO", "AVISO", "INFO")}
        print(f"\n{len(fichas)} ficha(s) · {cont['ERRO']} erro · {cont['AVISO']} aviso · {cont['INFO']} info")
    return 1 if a.tem_erro() else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    sys.exit(main())
