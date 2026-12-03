import csv
import hashlib
import os
import time
from pathlib import Path

from validator.config import MODEL_NAME
from validator.client import chamar_modelo
from validator.parser import parsear_resposta, RespostaInvalidaError


def texto_de(caminho, id_):
    with open(caminho, encoding="utf-8") as f:
        return next(l["requisito"] for l in csv.DictReader(f) if l["id"] == id_)


def rodar(arquivo, texto, rotulo):
    os.environ["PROMPT_FILE"] = arquivo
    try:
        r = parsear_resposta(chamar_modelo(texto))
        falhas = [c.nome for c in r.criterios if not c.atende]
        print(f"  {rotulo}: completo={r.completo} critérios reprovados={len(falhas)}")
    except RespostaInvalidaError as e:
        print(f"  {rotulo}: INVÁLIDA -> {str(e).replace(chr(10), ' ')[:260]}")
    time.sleep(3)


print("Modelo:", MODEL_NAME)

print("\n1) Arquivos de prompt")
pasta = Path("src/validator/prompts")
for nome in ["system_prompt.md", "system_prompt_v1.md", "system_prompt_v2.md"]:
    dados = (pasta / nome).read_bytes()
    print(f"  {nome:<22} {len(dados):>6} bytes  sha1={hashlib.sha1(dados).hexdigest()[:10]}")

print("\n2) Requisito 5 (completo nas rodadas anteriores): prompt original e v1")
t5 = texto_de("dados/requisitos.csv", "5")
for arq in ["system_prompt.md", "system_prompt_v1.md"]:
    for i in range(3):
        rodar(arq, t5, f"{arq} rep {i + 1}")

print("\n3) Motivo das respostas inválidas do v2")
for id_ in ["201", "202", "203", "204"]:
    t = texto_de("dados/teste_v2_congelado.csv", id_)
    for i in range(2):
        rodar("system_prompt_v2.md", t, f"v2 id {id_} rep {i + 1}")