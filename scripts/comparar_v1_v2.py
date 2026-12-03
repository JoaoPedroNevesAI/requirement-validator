import csv
import os
import statistics
import time
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from validator.config import MODEL_NAME
from validator.client import chamar_modelo
from validator.parser import parsear_resposta, RespostaInvalidaError

ARQ_TESTE = "dados/teste_v2_congelado.csv"
VERSOES = {"v1": "system_prompt_v1.md", "v2": "system_prompt_v2.md"}
REPETICOES = 3
PAUSA = 5
CRITERIOS = ["ator_definido", "acao_especifica", "objeto_definido",
             "atomico", "restricoes_negocio", "testavel"]

with open(ARQ_TESTE, encoding="utf-8") as f:
    teste = list(csv.DictReader(f))

gab = {}
for l in teste:
    falhas = {x for x in l["falhas_gabarito"].split(";") if x}
    gab[l["id"]] = (l["gabarito_completo"] == "true", falhas)


def chamar(versao, texto):
    os.environ["PROMPT_FILE"] = VERSOES[versao]
    for _ in range(4):
        try:
            return chamar_modelo(texto)
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                time.sleep(20)
            else:
                raise
    raise RuntimeError("limite de requisições (429) persistente")


def conjunto(reg):
    return frozenset(x for x in reg["falhas"].split(";") if x)


# coleta: v1 e v2 alternados, para não misturar efeito de horário
registros = []
for rodada in range(1, REPETICOES + 1):
    for l in teste:
        for v in VERSOES:
            reg = {"versao": v, "id": l["id"], "rodada": rodada, "status": "ok",
                   "completo": "", "falhas": "", "latencia_s": "", "falhas": "", "reescrita": ""}
            t0 = time.perf_counter()
            try:
                r = parsear_resposta(chamar(v, l["requisito"]))
                reg["completo"] = r.completo
                reg["falhas"] = ";".join(c.nome for c in r.criterios if not c.atende)
                reg["reescrita"] = r.sugestao_reescrita is not None
            except RespostaInvalidaError:
                reg["status"] = "invalida"
            except Exception as e:
                reg["status"] = "erro_api:" + type(e).__name__
            reg["latencia_s"] = round(time.perf_counter() - t0, 2)
            registros.append(reg)
            time.sleep(PAUSA)
    print(f"rodada {rodada}/{REPETICOES} concluída")

Path("resultados").mkdir(exist_ok=True)
saida = f"resultados/teste_v1_v2_{MODEL_NAME}_{datetime.now():%Y%m%d_%H%M}.csv"
with open(saida, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(registros[0].keys()))
    w.writeheader()
    w.writerows(registros)


def analisar(versao):
    regs = [r for r in registros if r["versao"] == versao]
    ok = [r for r in regs if r["status"] == "ok"]
    por_id = defaultdict(list)
    for r in ok:
        por_id[r["id"]].append(r)

    vp = fp = fn = vn = cv = cc = 0
    crit = {c: [0, 0] for c in CRITERIOS}
    prev = {}
    for id_, lista in por_id.items():
        n = len(lista)
        votos = [r["completo"] for r in lista]
        previsto = Counter(votos).most_common(1)[0][0]
        prev[id_] = previsto
        completo_gab, falhas_gab = gab[id_]
        if completo_gab and previsto:
            vp += 1
        elif not completo_gab and previsto:
            fp += 1
        elif completo_gab and not previsto:
            fn += 1
        else:
            vn += 1
        cv += len(set(votos)) == 1
        cc += len({conjunto(r) for r in lista}) == 1
        for c in CRITERIOS:
            reprovou = sum(c in conjunto(r) for r in lista) > n / 2
            crit[c][0] += reprovou == (c in falhas_gab)
            crit[c][1] += 1

    n = vp + fp + fn + vn
    acc = (vp + vn) / n if n else 0
    prec = vp / (vp + fp) if vp + fp else 0
    rec = vp / (vp + fn) if vp + fn else 0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
    pe = (((vp + fp) * (vp + fn)) + ((vn + fn) * (vn + fp))) / (n * n) if n else 0
    kappa = (acc - pe) / (1 - pe) if pe != 1 else 0
    lat = statistics.median([float(r["latencia_s"]) for r in ok]) if ok else 0
    return {"ok": len(ok), "total": len(regs),
            "inval": sum(r["status"] == "invalida" for r in regs),
            "erros": sum(r["status"].startswith("erro_api") for r in regs),
            "vp": vp, "fp": fp, "fn": fn, "vn": vn, "n": n,
            "acc": acc, "prec": prec, "rec": rec, "f1": f1, "kappa": kappa,
            "cv": cv, "cc": cc, "lat": lat, "crit": crit, "prev": prev,
            "incompletas": sum(r["completo"] is False for r in ok),
            "sem_reescrita": sum(r["completo"] is False and r["reescrita"] is False for r in ok)}


res = {v: analisar(v) for v in VERSOES}
print(f"\nModelo: {MODEL_NAME} | teste: {ARQ_TESTE} | resultados: {saida}")
for v, m in res.items():
    print(f"\n=== {v} ({VERSOES[v]}) ===")
    print(f"Chamadas válidas: {m['ok']}/{m['total']} | inválidas: {m['inval']} | erros da API: {m['erros']}")
    print(f"Matriz (positivo = completo): VP={m['vp']} FP={m['fp']} FN={m['fn']} VN={m['vn']}")
    print(f"Acurácia={m['acc']:.2f} Precisão={m['prec']:.2f} Recall={m['rec']:.2f} F1={m['f1']:.2f} Kappa={m['kappa']:.2f}")
    print(f"Consistência: veredito {m['cv']}/{m['n']} | mesmo conjunto de critérios {m['cc']}/{m['n']}")
    print(f"Latência mediana: {m['lat']:.1f}s")

print("\nAcerto por critério (modelo × gabarito por critério):")
print(f"{'critério':<22}{'v1':<8}{'v2':<8}")
for c in CRITERIOS:
    a, b = res["v1"]["crit"][c], res["v2"]["crit"][c]
    print(f"{c:<22}{str(a[0]) + '/' + str(a[1]):<8}{str(b[0]) + '/' + str(b[1]):<8}")

nome = {True: "completo", False: "incompleto", None: "-"}
print("\nPor requisito (maioria das repetições):")
print(f"{'id':<6}{'gabarito':<12}{'v1':<12}{'v2':<12}")
for l in teste:
    i = l["id"]
    print(f"{i:<6}{nome[gab[i][0]]:<12}{nome[res['v1']['prev'].get(i)]:<12}{nome[res['v2']['prev'].get(i)]:<12}")