import csv

with open("dados/requisitos.csv", encoding="utf-8") as f:
    for linha in csv.DictReader(f):
        print(linha["id"], linha["fonte"], linha["gabarito_completo"], linha["requisito"][:50])