import csv
import random

ARQUIVOS = ["dados/requisitos.csv", "dados/requisitos_github.csv"]

linhas = []
for caminho in ARQUIVOS:
    with open(caminho, encoding="utf-8") as f:
        for l in csv.DictReader(f):
            linhas.append({"id": l["id"], "requisito": l["requisito"]})

random.Random(42).shuffle(linhas)  # ordem embaralhada, sempre a mesma

with open("dados/para_avaliador.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["n", "requisito", "completo (S/N)", "criterios que faltam (1-6)", "observacao"])
    for n, l in enumerate(linhas, start=1):
        w.writerow([n, l["requisito"], "", "", ""])

with open("dados/mapa_avaliador.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["n", "id"])
    for n, l in enumerate(linhas, start=1):
        w.writerow([n, l["id"]])

print(len(linhas), "requisitos exportados em dados/para_avaliador.csv")