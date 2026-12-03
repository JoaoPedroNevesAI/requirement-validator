import csv
import time
from validator.client import chamar_modelo
from validator.parser import parsear_resposta, RespostaInvalidaError

ARQUIVOS = ["dados/requisitos.csv", "dados/requisitos_github.csv"]

for caminho in ARQUIVOS:
    with open(caminho, encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            texto = linha["requisito"]
            try:
                r = parsear_resposta(chamar_modelo(texto))
                falhas = [c.nome for c in r.criterios if not c.atende]
                veredito = "COMPLETO" if r.completo else "INCOMPLETO"
                print(f'{linha["id"]:>4} {veredito:<11} falhas={len(falhas)} | {texto[:50]}')
            except RespostaInvalidaError as e:
                motivo = str(e).replace("\n", " ")[:300]
                print(f'{linha["id"]:>4} INVÁLIDA | {texto[:40]} | {motivo}')
            except Exception as e:
                print(f'{linha["id"]:>4} ERRO: {type(e).__name__} | {texto[:50]}')
            time.sleep(2)