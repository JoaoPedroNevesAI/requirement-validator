import csv
import requests

REPO = "microsoft/vscode"
LABEL = "feature-request"
QUANTIDADE = 15

url = f"https://api.github.com/repos/{REPO}/issues"
params = {"labels": LABEL, "state": "all", "per_page": 50}
resp = requests.get(url, params=params, timeout=30)
dados = resp.json()

if not isinstance(dados, list):
    print("Erro da API:", dados.get("message"))
    raise SystemExit(1)

# a API também devolve pull requests misturados; aqui ficam só as issues
issues = [i for i in dados if "pull_request" not in i][:QUANTIDADE]

if not issues:
    print("Nenhuma issue encontrada. Confira o REPO e o LABEL.")
    raise SystemExit(1)

with open("dados/requisitos_github.csv", "w", newline="", encoding="utf-8") as f:
    escritor = csv.writer(f)
    escritor.writerow(["id", "fonte", "requisito", "gabarito_completo"])
    for n, issue in enumerate(issues, start=101):
        escritor.writerow([n, f"github:{REPO}#{issue['number']}", issue["title"], ""])

print(f"{len(issues)} requisitos salvos em dados/requisitos_github.csv")