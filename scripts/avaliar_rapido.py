import csv
import json
import statistics
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from validator.config import MODEL_NAME
from validator.client import chamar_modelo
from validator.parser import parsear_resposta, RespostaInvalidaError

ARQUIVOS = ["dados/requisitos.csv", "dados/requisitos_github.csv"]
REPETICOES = 3
WORKERS = 1

linhas = []
for caminho in ARQUIVOS:
    with open(caminho, encoding="utf-8") as f:
        linhas.extend(csv.DictReader(f))


def analisar(tarefa):
    linha, rodada = tarefa
    saida = {
        "id": linha["id"],
        "rodada": rodada,
        "gabarito": linha["gabarito_completo"].strip().lower(),
        "status": "ok",
        "completo": "",
        "n_falhas": "",
        "falhas": "",
        "justificativas": "",
        "perguntas": "",
        "reescrita": "",
        "latencia_s": "",
    }
    t0 = time.perf_counter()
    try:
        bruto = None
        for _ in range(4):
            t0 = time.perf_counter()
            try:
                bruto = chamar_modelo(linha["requisito"])
                break
            except Exception as e:
                if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                    time.sleep(20)  # espera o limite por minuto liberar
                else:
                    raise
        if bruto is None:
            raise RuntimeError("limite de requisições (429) persistente")
        r = parsear_resposta(bruto)
        saida["completo"] = r.completo
        falhos = [c for c in r.criterios if not c.atende]
        saida["n_falhas"] = len(falhos)
        saida["falhas"] = ";".join(c.nome for c in falhos)
        saida["justificativas"] = json.dumps(
            {c.nome: c.justificativa for c in falhos}, ensure_ascii=False
        )
        saida["perguntas"] = " | ".join(r.perguntas_abertas)
        if r.sugestao_reescrita:
            saida["reescrita"] = (
                r.sugestao_reescrita.user_story
                + " || "
                + " | ".join(r.sugestao_reescrita.criterios_aceite_gherkin)
            )
    except RespostaInvalidaError:
        saida["status"] = "invalida"
    except Exception as e:
        saida["status"] = "erro_api:" + type(e).__name__ + ":" + str(e)[:150].replace("\n", " ")
    saida["latencia_s"] = round(time.perf_counter() - t0, 2)
    time.sleep(5)
    return saida


tarefas = [(l, r) for l in linhas for r in range(1, REPETICOES + 1)]
inicio = time.perf_counter()
with ThreadPoolExecutor(max_workers=WORKERS) as ex:
    saida = list(ex.map(analisar, tarefas))
tempo_total = time.perf_counter() - inicio

Path("resultados").mkdir(exist_ok=True)
nome = f"resultados/{MODEL_NAME}_{datetime.now():%Y%m%d_%H%M}.csv"
with open(nome, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(saida[0].keys()))
    w.writeheader()
    w.writerows(saida)

ok = [s for s in saida if s["status"] == "ok"]
invalidas = sum(s["status"] == "invalida" for s in saida)
erros = sum(s["status"].startswith("erro_api") for s in saida)

por_id = {}
for s in ok:
    d = por_id.setdefault(s["id"], {"gab": s["gabarito"] == "true", "votos": []})
    d["votos"].append(s["completo"])

if not por_id:
    print("Nenhuma resposta válida. Veja o CSV em", nome)
    raise SystemExit(1)

vp = fp = fn = vn = consistentes = 0
for d in por_id.values():
    previsto = Counter(d["votos"]).most_common(1)[0][0]
    if d["gab"] and previsto:
        vp += 1
    elif not d["gab"] and previsto:
        fp += 1
    elif d["gab"] and not previsto:
        fn += 1
    else:
        vn += 1
    consistentes += len(set(d["votos"])) == 1

n = len(por_id)
acuracia = (vp + vn) / n
precisao = vp / (vp + fp) if vp + fp else 0
recall = vp / (vp + fn) if vp + fn else 0
f1 = 2 * precisao * recall / (precisao + recall) if precisao + recall else 0
pe = ((vp + fp) / n) * ((vp + fn) / n) + ((vn + fn) / n) * ((vn + fp) / n)
kappa = (acuracia - pe) / (1 - pe) if pe != 1 else 0

lat = sorted(s["latencia_s"] for s in ok)

print(f"\nModelo: {MODEL_NAME} | arquivo: {nome}")
print(f"Chamadas: {len(saida)} | válidas: {len(ok)} | inválidas: {invalidas} | erros da API: {erros}")
print(f"Matriz (positivo = completo): VP={vp} FP={fp} FN={fn} VN={vn}")
print(f"Acurácia={acuracia:.2f} Precisão={precisao:.2f} Recall={recall:.2f} F1={f1:.2f} Kappa={kappa:.2f}")
print(f"Consistência entre as {REPETICOES} rodadas: {consistentes}/{n} requisitos ({consistentes/n:.0%})")
print(f"Latência por chamada: mediana {statistics.median(lat):.1f}s | p95 {lat[int(0.95*(len(lat)-1))]:.1f}s")
print(f"Tempo total do lote: {tempo_total/60:.1f} min com {WORKERS} chamadas em paralelo")