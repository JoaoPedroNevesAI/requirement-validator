import pytest
from validator.parser import parsear_resposta, RespostaInvalidaError

RESPOSTA_VALIDA = '''
{
  "criterios": [
    {"nome": "ator_definido", "atende": false, "justificativa": "teste"},
    {"nome": "acao_especifica", "atende": true, "justificativa": "teste"},
    {"nome": "objeto_definido", "atende": true, "justificativa": "teste"},
    {"nome": "atomico", "atende": true, "justificativa": "teste"},
    {"nome": "restricoes_negocio", "atende": false, "justificativa": "teste"},
    {"nome": "testavel", "atende": false, "justificativa": "teste"}
  ],
  "completo": false,
  "perguntas_abertas": ["pergunta 1"],
  "sugestao_reescrita": {"user_story": "Como X, eu quero Y para Z", "criterios_aceite_gherkin": ["Dado A, Quando B, Então C"]}
}
'''

def test_parseia_resposta_valida():
    resultado = parsear_resposta(RESPOSTA_VALIDA)
    assert resultado.completo is False
    assert len(resultado.criterios) == 6

def test_rejeita_json_invalido():
    with pytest.raises(RespostaInvalidaError):
        parsear_resposta("isso não é json")

def test_rejeita_resposta_incoerente():
    incoerente = RESPOSTA_VALIDA.replace('"completo": false', '"completo": true')
    with pytest.raises(RespostaInvalidaError):
        parsear_resposta(incoerente)