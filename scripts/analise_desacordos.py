import csv
import json
from collections import defaultdict

ARQ = "resultados/gemini-3.5-flash-lite_20261031_0126.csv"
IDS = ["6", "9", "10", "11", "12", "17", "18"]

texto = {}
for caminho in ["dados/requisitos.csv", "dados/requisitos_github.csv"]:
    with open(caminho, encoding="utf-8") as f:
        for l in csv.DictReader(f):
            texto[l["id"]] = l["requisito"]

chamadas = defaultdict(list)
with open(ARQ, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["status"] == "ok" and r["id"] in IDS:
            chamadas[r["id"]].append(r)

for id_ in IDS:
    print("\n" + "=" * 70)
    print(f"ID {id_}: {texto[id_]}")
    lista = chamadas[id_]
    n = len(lista)
    contagem = defaultdict(int)
    justs = {}
    for r in lista:
        for c in [x for x in r["falhas"].split(";") if x]:
            contagem[c] += 1
        for c, j in json.loads(r["justificativas"] or "{}").items():
            justs.setdefault(c, j)  # primeira justificativa vista
    for c, k in sorted(contagem.items(), key=lambda x: -x[1]):
        if k > n / 2:
            print(f"  [{k}/{n}] {c}: {justs[c]}")