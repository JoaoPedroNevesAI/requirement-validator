import csv

with open("dados/teste_v2.csv", encoding="utf-8") as f:
    linhas = [r for r in csv.reader(f) if r and r[0] != "id"]

saida = []
for r in linhas:
    id_, fonte, requisito, gab, falhas = (r + [""] * 5)[:5]
    # se o texto longo está na coluna errada, troca de lugar
    if len(requisito.strip()) < 20 and len(fonte.strip()) >= 20:
        requisito, fonte = fonte, "teste"
    saida.append([id_, fonte, requisito, gab, falhas])

with open("dados/teste_v2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "fonte", "requisito", "gabarito_completo", "falhas_gabarito"])
    w.writerows(saida)
print(len(saida), "linhas reescritas")