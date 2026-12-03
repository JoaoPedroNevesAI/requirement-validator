import csv

CRITERIOS = {"ator_definido", "acao_especifica", "objeto_definido",
             "atomico", "restricoes_negocio", "testavel"}

with open("dados/teste_v2.csv", encoding="utf-8") as f:
    linhas = list(csv.DictReader(f))

for l in linhas:
    falhas = {x for x in l["falhas_gabarito"].split(";") if x}
    erros = []
    if l["gabarito_completo"] not in ("true", "false"):
        erros.append("gabarito deve ser true ou false")
    if not falhas <= CRITERIOS:
        erros.append(f"critério desconhecido: {falhas - CRITERIOS}")
    if l["gabarito_completo"] == "true" and falhas:
        erros.append("completo, mas com falhas listadas")
    if l["gabarito_completo"] == "false" and not falhas:
        erros.append("incompleto, mas sem falhas listadas")
    if not l["requisito"].strip():
        erros.append("requisito vazio")
    print(l["id"], l["gabarito_completo"], len(falhas), "OK" if not erros else "ERRO: " + "; ".join(erros))

print(len(linhas), "requisitos;", sum(l["gabarito_completo"] == "true" for l in linhas), "completos")