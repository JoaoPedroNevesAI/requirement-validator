import csv
import glob
from collections import Counter

CRITERIOS = ["ator_definido", "acao_especifica", "objeto_definido",
             "atomico", "restricoes_negocio", "testavel"]

arq = sorted(glob.glob("resultados/teste_v1_v2_*.csv"))[-1]
print("Arquivo:", arq)
with open(arq, encoding="utf-8") as f:
    regs = list(csv.DictReader(f))


def falhas(r):
    return [x for x in r["falhas"].split(";") if x]


for v in ("v1", "v2"):
    todas = [r for r in regs if r["versao"] == v]
    ok = [r for r in todas if r["status"] == "ok"]
    print(f"\n=== {v}: {len(ok)} válidas de {len(todas)} ===")
    cont = Counter(c for r in ok for c in falhas(r))
    for c in CRITERIOS:
        print(f"  {c:<20} reprovado em {cont[c]}/{len(ok)} chamadas")
    print(f"  chamadas sem nenhum critério reprovado: {sum(not falhas(r) for r in ok)}")

print("\nMédia de critérios reprovados por chamada (0 a 6):")
print(f"{'id':<6}{'v1':<8}{'v2':<8}")
for i in sorted({r["id"] for r in regs}, key=int):
    linha = f"{i:<6}"
    for v in ("v1", "v2"):
        ns = [len(falhas(r)) for r in regs if r["versao"] == v and r["id"] == i and r["status"] == "ok"]
        linha += f"{(sum(ns) / len(ns)) if ns else float('nan'):<8.1f}"
    print(linha)

print("\nChamadas não válidas:")
for r in regs:
    if r["status"] != "ok":
        print(f"  {r['versao']} id {r['id']} rodada {r['rodada']}: {r['status']}")