import json
from pydantic import ValidationError
from validator.schema import ResultadoAnalise

class RespostaInvalidaError(Exception):
    pass

def limpar_json(texto: str) -> str:
    texto = texto.strip()
    if texto.startswith("```"):
        texto = texto.split("```")[1]
        texto = texto.replace("json", "", 1).strip()
    return texto

def parsear_resposta(texto_bruto: str) -> ResultadoAnalise:
    limpo = limpar_json(texto_bruto)
    try:
        dados = json.loads(limpo)
        return ResultadoAnalise(**dados)
    except (json.JSONDecodeError, ValidationError) as e:
        raise RespostaInvalidaError(f"Resposta do modelo não seguiu o schema esperado: {e}")