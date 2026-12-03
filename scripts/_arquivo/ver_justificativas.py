import csv
from validator.client import chamar_modelo
from validator.parser import parsear_resposta

IDS = {"6", "7", "8"}

with open("dados/requisitos.csv", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        if linha["id"] in IDS:
            r = parsear_resposta(chamar_modelo(linha["requisito"]))
            print(f'\n--- Requisito {linha["id"]}: {linha["requisito"]}')
            for c in r.criterios:
                if not c.atende:
                    print(f"  X {c.nome}: {c.justificativa}")