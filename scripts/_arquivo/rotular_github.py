import csv

# ids que VOCÊ julgar completos, ex.: {"104", "114"}. Vazio = todos incompletos.
EXCECOES = set()

with open("dados/requisitos_github.csv", encoding="utf-8") as f:
    linhas = list(csv.DictReader(f))

for linha in linhas:
    linha["gabarito_completo"] = "true" if linha["id"] in EXCECOES else "false"

with open("dados/requisitos_github.csv", "w", newline="", encoding="utf-8") as f:
    escritor = csv.DictWriter(f, fieldnames=["id", "fonte", "requisito", "gabarito_completo"])
    escritor.writeheader()
    escritor.writerows(linhas)