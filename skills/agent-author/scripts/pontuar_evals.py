#!/usr/bin/env python3
"""Pontua as rodadas de avaliação: a versão nova (ficha do agente ou skill) contra a linha de base.

Só biblioteca padrão. Lê evals/casos.json, aplica as checagens determinísticas na pasta
`saida/` de cada configuração e lê as rubricas de `avaliacao.json` (gravado pelo avaliador).

Uso:
    python pontuar_evals.py <rodada> --casos evals/casos.json [--json resultado.json]
    python pontuar_evals.py --gatilhos resultado-gatilhos.json

Layout da rodada: <rodada>/<caso>/<configuração>/saida/... (+ avaliacao.json opcional).
Sai com código 1 se a rodada ou os arquivos não existirem; o placar em si não reprova.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

EXT_TEXTO = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".js", ".ts", ".html", ".csv",
             ".toml", ".ini", ".sh", ".ps1", ".sql", ".xml", ".css", ".prw", ".tlpp"}
ORDEM = ("com_skill", "com_ficha", "versao_nova", "sem_skill", "generico", "versao_atual")


def arquivos(saida: Path, alvo: str | None) -> list[Path]:
    """Arquivos de saida/ que casam com `alvo` pelo caminho ou pelo nome, em qualquer subpasta.
    `alvo` com `/` no início fica preso à profundidade escrita: `/*.md` só pega a raiz de saida/,
    para a cópia de trabalho guardada numa subpasta não contar como a entrega."""
    todos = [p for p in sorted(saida.rglob("*")) if p.is_file()]
    if alvo and alvo.startswith("/"):
        pat = alvo[1:]
        return [p for p in todos if fnmatch.fnmatch(rel := p.relative_to(saida).as_posix(), pat)
                and rel.count("/") == pat.count("/")]
    if alvo:
        return [p for p in todos if fnmatch.fnmatch(p.relative_to(saida).as_posix(), alvo)
                or fnmatch.fnmatch(p.name, alvo)]
    return [p for p in todos if p.suffix.lower() in EXT_TEXTO]


def ler(ps: list[Path]) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in ps)


def seguir(dado: object, campo: str) -> tuple[bool, object]:
    """Segue `a.b.0.c` dentro do JSON. Devolve (achou, valor)."""
    for parte in [p for p in campo.split(".") if p]:
        if isinstance(dado, dict) and parte in dado:
            dado = dado[parte]
        elif isinstance(dado, list) and parte.isdigit() and int(parte) < len(dado):
            dado = dado[int(parte)]
        else:
            return False, None
    return True, dado


def checar_json(c: dict, saida: Path) -> tuple[bool, str]:
    """A resposta inteira precisa ser JSON, como o orquestrador vai ler. Sem `valor`: o campo existe
    e não está vazio. Com `valor`: igual a ele; se for lista, igual a um dos itens."""
    ps = arquivos(saida, c.get("alvo") or "*.json")
    if not ps:
        return False, f"nenhum arquivo em saida/ casa com {c.get('alvo') or '*.json'}"
    try:
        dado = json.loads(ps[0].read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError as e:
        return False, f"{ps[0].name} não é JSON puro ({e.msg}, linha {e.lineno})"
    campo = str(c.get("campo", ""))
    achou, v = seguir(dado, campo)
    if not achou:
        return False, f"campo {campo!r} ausente"
    if "valor" not in c:
        return v not in (None, "", [], {}), repr(v)[:60]
    esperado = c["valor"]
    return (v in esperado if isinstance(esperado, list) else v == esperado), f"{campo} = {v!r}"[:80]


def checar(c: dict, run: Path, rubricas: dict) -> tuple[bool | None, str]:
    """Devolve (passou, evidência). None = pendente (rubrica sem avaliação)."""
    tipo, valor, alvo = c["tipo"], c.get("valor"), c.get("alvo")
    saida = run / "saida"
    if tipo == "rubrica":
        r = rubricas.get(c["id"])
        if r is None:
            return None, "sem avaliacao.json para esta rubrica"
        return bool(r.get("passou")), str(r.get("evidencia", ""))[:120]
    if not saida.is_dir():
        return False, "sem pasta saida/"
    if tipo == "arquivo":
        achados = arquivos(saida, str(valor))
        return bool(achados), achados[0].relative_to(saida).as_posix() if achados else "nenhum arquivo casa"
    if tipo == "json":
        return checar_json(c, saida)
    ps = arquivos(saida, alvo)
    if not ps:
        return False, f"nenhum arquivo em saida/ casa com {alvo or 'texto'}"
    texto = ler(ps)
    if tipo == "max_linhas":
        n = max(p.read_text(encoding="utf-8", errors="replace").count("\n") + 1 for p in ps)
        return n <= int(valor or 0), f"{n} linhas"
    caixa = c.get("ignorar_caixa", False)
    if tipo in ("contem", "nao_contem"):
        a, b = (str(valor).lower(), texto.lower()) if caixa else (str(valor), texto)
        tem = a in b
        return (tem if tipo == "contem" else not tem), ("encontrado" if tem else "ausente")
    if tipo in ("regex", "nao_regex"):
        m = re.search(str(valor), texto, re.I if caixa else 0)
        ok = bool(m) if tipo == "regex" else not m
        return ok, (repr(m.group(0)[:60]) if m else "sem casamento")
    raise ValueError(f"tipo de checagem desconhecido: {tipo!r} (caso {c.get('id')})")


def pontuar_rodada(rodada: Path, casos: dict) -> dict:
    resultado: dict = {"casos": [], "configs": []}
    configs: set[str] = set()
    for caso in casos["casos"]:
        pasta = rodada / caso["nome"]
        runs = sorted([p for p in pasta.iterdir() if p.is_dir()]) if pasta.is_dir() else []
        linha = {"nome": caso["nome"], "configs": {}}
        for run in runs:
            configs.add(run.name)
            av = run / "avaliacao.json"
            rubricas = json.loads(av.read_text(encoding="utf-8")) if av.is_file() else {}
            checks = []
            for c in caso.get("checagens", []):
                passou, ev = checar(c, run, rubricas)
                checks.append({"id": c["id"], "tipo": c["tipo"], "passou": passou, "evidencia": ev})
            feitos = [x for x in checks if x["passou"] is not None]
            linha["configs"][run.name] = {
                "passou": sum(1 for x in feitos if x["passou"]), "total": len(feitos),
                "pendentes": len(checks) - len(feitos), "checagens": checks}
        resultado["casos"].append(linha)
    resultado["configs"] = sorted(configs, key=lambda n: (ORDEM.index(n) if n in ORDEM else len(ORDEM), n))
    return resultado


def taxa(p: int, t: int) -> str:
    return f"{p}/{t} ({100 * p / t:.0f}%)" if t else "—"


def relatorio(res: dict) -> str:
    cfgs = res["configs"]
    out = ["| caso | " + " | ".join(cfgs) + " |", "|---|" + "---|" * len(cfgs)]
    tot = {c: [0, 0] for c in cfgs}
    nao_discrimina, piorou = [], []
    for caso in res["casos"]:
        cel = []
        for c in cfgs:
            r = caso["configs"].get(c)
            if not r:
                cel.append("sem rodada")
                continue
            tot[c][0] += r["passou"]
            tot[c][1] += r["total"]
            cel.append(taxa(r["passou"], r["total"]) + (f" +{r['pendentes']} pend." if r["pendentes"] else ""))
        out.append(f"| {caso['nome']} | " + " | ".join(cel) + " |")
        rs = [caso["configs"][c] for c in cfgs if c in caso["configs"]]
        if len(rs) > 1:
            for i, ch in enumerate(rs[0]["checagens"]):
                vals = {r["checagens"][i]["passou"] for r in rs}
                if None not in vals and len(vals) == 1:
                    nao_discrimina.append(f"{caso['nome']}/{ch['id']} ({'passa' if vals == {True} else 'falha'} em todas)")
            if rs[0]["total"] and rs[1]["total"] and rs[0]["passou"] / rs[0]["total"] < rs[1]["passou"] / rs[1]["total"]:
                piorou.append(caso["nome"])
    out.append("| **total** | " + " | ".join(f"**{taxa(*tot[c])}**" for c in cfgs) + " |")
    if len(cfgs) > 1 and tot[cfgs[0]][1] and tot[cfgs[1]][1]:
        d = 100 * (tot[cfgs[0]][0] / tot[cfgs[0]][1] - tot[cfgs[1]][0] / tot[cfgs[1]][1])
        out.append(f"\n{cfgs[0]} − {cfgs[1]}: {d:+.0f} pontos percentuais")
    if piorou:
        out.append(f"\nPIOROU com {cfgs[0]}: " + ", ".join(piorou))
    if nao_discrimina:
        out.append("\nChecagens que não discriminam (troque ou corte):\n- " + "\n- ".join(nao_discrimina))
    falhas = [(caso["nome"], c, ch) for caso in res["casos"] for c, r in caso["configs"].items()
              for ch in r["checagens"] if ch["passou"] is False]
    if falhas:
        out.append("\nFalhas:")
        out += [f"- {n} · {c} · {ch['id']}: {ch['evidencia']}" for n, c, ch in falhas]
    return "\n".join(out)


def pontuar_gatilhos(itens: list[dict]) -> tuple[dict, str]:
    vp = [i for i in itens if i["deve_disparar"] and i.get("disparou")]
    fn = [i for i in itens if i["deve_disparar"] and not i.get("disparou")]
    fp = [i for i in itens if not i["deve_disparar"] and i.get("disparou")]
    vn = [i for i in itens if not i["deve_disparar"] and not i.get("disparou")]
    res = {"acertos": len(vp) + len(vn), "total": len(itens), "falsos_negativos": len(fn), "falsos_positivos": len(fp)}
    linhas = [f"Gatilhos: {taxa(res['acertos'], res['total'])} certos · "
              f"{len(vp)}/{len(vp) + len(fn)} deve-disparar dispararam · "
              f"{len(fp)}/{len(fp) + len(vn)} quase-acertos dispararam"]
    for i in fn:
        linhas.append(f"- NÃO DISPAROU: {i['consulta'][:100]}")
    for i in fp:
        linhas.append(f"- DISPAROU SEM DEVER: {i['consulta'][:100]}" + (f" (era da {i['vizinha']})" if i.get("vizinha") else ""))
    return res, "\n".join(linhas)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Pontua rodadas de avaliação contra a linha de base.")
    ap.add_argument("rodada", nargs="?", type=Path, help="pasta da rodada (<rodada>/<caso>/<config>/saida)")
    ap.add_argument("--casos", type=Path, help="evals/casos.json")
    ap.add_argument("--gatilhos", type=Path, help="lista com consulta, deve_disparar e disparou")
    ap.add_argument("--json", type=Path, help="grava o resultado completo neste arquivo")
    args = ap.parse_args(argv)
    saida: dict = {}
    if args.gatilhos:
        if not args.gatilhos.is_file():
            print(f"arquivo não existe: {args.gatilhos}")
            return 1
        saida["gatilhos"], txt = pontuar_gatilhos(json.loads(args.gatilhos.read_text(encoding="utf-8")))
        print(txt)
    if args.rodada:
        if not args.casos or not args.casos.is_file() or not args.rodada.is_dir():
            print("informe a pasta da rodada e --casos evals/casos.json (os dois precisam existir)")
            return 1
        res = pontuar_rodada(args.rodada, json.loads(args.casos.read_text(encoding="utf-8")))
        saida["rodada"] = res
        print(relatorio(res))
    if not saida:
        ap.print_help()
        return 1
    if args.json:
        args.json.write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    sys.exit(main())
