from pydantic import BaseModel, model_validator
from typing import Optional

NOMES_ESPERADOS = {
    "ator_definido", "acao_especifica", "objeto_definido",
    "atomico", "restricoes_negocio", "testavel",
}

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

    @model_validator(mode="after")
    def checar_coerencia(self):
        if {c.nome for c in self.criterios} != NOMES_ESPERADOS:
            raise ValueError("Critérios faltando ou com nome inesperado")
        todos_ok = all(c.atende for c in self.criterios)
        if self.completo != todos_ok:
            raise ValueError("'completo' incoerente com os critérios")
        return self