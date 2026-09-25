from pydantic import BaseModel
from typing import Optional

class Criterio(BaseModel):
    nome: str
    atende: bool
    justificativa: str

class SugestaoReescrita(BaseModel):
    user_story: str
    criterios_aceite_gherkin: list[str]

class ResultadoAnalise(BaseModel):
    criterios: list[Criterio]
    completo: bool
    perguntas_abertas: list[str]
    sugestao_reescrita: Optional[SugestaoReescrita] = None