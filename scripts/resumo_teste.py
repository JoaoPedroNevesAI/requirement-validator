import csv

with open("dados/teste_v2.csv", encoding="utf-8") as f:
    for l in csv.DictReader(f):
        print(l["id"], l["gabarito_completo"], f'texto={len(l["requisito"])} car.', "|", l["falhas_gabarito"])