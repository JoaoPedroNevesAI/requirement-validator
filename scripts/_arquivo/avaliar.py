import csv
import statistics
import time
from validator.config import MODEL_NAME
from validator.client import chamar_modelo
from validator.parser import parsear_resposta, RespostaInvalidaError

ARQUIVOS = ["dados/requisitos.csv", "dados/requisitos_github.csv"]

linhas = []
for caminho in ARQUIVOS:
    with open(caminho, encoding="utf-8") as f:
        linhas.extend(csv.DictReader(f))

resultados = []  # (id, gabarito, previsto, texto)
invalidas = 0
erros_api = 0
latencias = []

for linha in linhas:
    gab = linha["gabarito_completo"].strip().lower() == "true"
    t0 = time.perf_counter()
    try:
        r = parsear_resposta(chamar_modelo(linha["requisito"]))
        latencias.append(time.perf_counter() - t0)
        resultados.append((linha["id"], gab, r.completo, linha["requisito"][:45]))
    except RespostaInvalidaError:
        invalidas += 1
    except Exception:
        erros_api += 1
    time.sleep(2)

vp = sum(1 for _, g, p, _ in resultados if g and p)
fp = sum(1 for _, g, p, _ in resultados if not g and p)
fn = sum(1 for _, g, p, _ in resultados if g and not p)
vn = sum(1 for _, g, p, _ in resultados if not g and not p)
n = len(resultados)

acuracia = (vp + vn) / n
precisao = vp / (vp + fp) if vp + fp else 0
recall = vp / (vp + fn) if vp + fn else 0
f1 = 2 * precisao * recall / (precisao + recall) if precisao + recall else 0
pe = ((vp + fp) / n) * ((vp + fn) / n) + ((vn + fn) / n) * ((vn + fp) / n)
kappa = (acuracia - pe) / (1 - pe) if pe != 1 else 0

print(f"\nModelo: {MODEL_NAME}")
print(f"Requisitos: {len(linhas)} | analisados: {n} | respostas inválidas: {invalidas} | erros da API: {erros_api}")
print(f"Matriz (classe positiva = completo): VP={vp} FP={fp} FN={fn} VN={vn}")
print(f"Acurácia={acuracia:.2f} Precisão={precisao:.2f} Recall={recall:.2f} F1={f1:.2f} Kappa={kappa:.2f}")
if latencias:
    print(f"Latência mediana: {statistics.median(latencias):.1f}s")

print("\nDiscordâncias (gabarito x modelo):")
for id_, g, p, t in resultados:
    if g != p:
        print(f"  {id_:>4} gabarito={'completo' if g else 'incompleto':<10} modelo={'completo' if p else 'incompleto':<10} | {t}")