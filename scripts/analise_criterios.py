import csv
from collections import defaultdict

ARQ = "resultados/gemini-3.5-flash-lite_20261031_0126.csv"
ARQUIVOS = ["dados/requisitos.csv", "dados/requisitos_github.csv"]
CRITERIOS = ["ator_definido", "acao_especifica", "objeto_definido",
             "atomico", "restricoes_negocio", "testavel"]

# id -> (grupo, gabarito é completo?)
meta = {}
for caminho in ARQUIVOS:
    with open(caminho, encoding="utf-8") as f:
        for l in csv.DictReader(f):
            grupo = l["fonte"].split(":")[0]  # "proprio" ou "github"
            meta[l["id"]] = (grupo, l["gabarito_completo"].strip().lower() == "true")

# conjuntos de critérios reprovados, por requisito (só chamadas válidas)
chamadas = defaultdict(list)
with open(ARQ, encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["status"] == "ok":
            chamadas[r["id"]].append({x for x in r["falhas"].split(";") if x})

reprovados = defaultdict(lambda: defaultdict(int))
totais = defaultdict(int)
desacordos = []

for id_, lista in chamadas.items():
    grupo, completo = meta[id_]
    n = len(lista)
    totais[grupo] += 1
    # critério reprovado = reprovado na maioria das repetições
    maioria = [c for c in CRITERIOS if sum(c in s for s in lista) > n / 2]
    for c in maioria:
        reprovados[grupo][c] += 1
    if completo and maioria:
        desacordos.append((id_, maioria))

for grupo, n in totais.items():
    print(f"\n{grupo} (n={n})")
    for c in CRITERIOS:
        r = reprovados[grupo][c]
        print(f"  {c:20s} {r}/{n}  {r/n:.0%}")

print("\nGabarito 'completo' mas o modelo reprovou (base da análise de erros):")
for id_, crit in sorted(desacordos, key=lambda x: int(x[0])):
    print(f"  id {id_}: {', '.join(crit)}")