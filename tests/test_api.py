
import json
from pathlib import Path
from typing import get_args

from fastapi.testclient import TestClient

from api.main import app, DadosEntrada


client = TestClient(app)

META = json.loads(
    (Path(__file__).resolve().parent.parent / "models" / "modelo.json").read_text(encoding="utf-8")
)


def entrada_valida(**trocas):
    """Uma pessoa típica, com todos os campos dentro da faixa."""
    dados = {
        "Age": 25,
        "Sleep Hours": 7,
        "Physical Activity (hrs/week)": 3,
        "Caffeine Intake (mg/day)": 100,
        "Alcohol Consumption (drinks/week)": 2,
        "Stress Level (1-10)": 5,
        "Heart Rate (bpm)": 75,
        "Breathing Rate (breaths/min)": 16,
        "Sweating Level (1-5)": 2,
        "Diet Quality (1-10)": 7,
        "Gender": "Male",
        "Occupation": "Student",
        "Smoking": "No",
        "Family History of Anxiety": "No",
        "Dizziness": "No",
        "Recent Major Life Event": "No"
    }
    dados.update(trocas)
    return dados


def campos_com_erro(resposta):
    return [erro["loc"][-1] for erro in resposta.json()["detail"]]


# ==========================================
# 1. ROTAS DE APOIO
# ==========================================

def test_rota_inicial():
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert resposta.json()["projeto"] == "Respira"


def test_health():
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "online"
    assert resposta.json()["modelo_carregado"] is True
    assert resposta.json()["modelo"] == META["versao"]


def test_informacoes_modelo():
    resposta = client.get("/modelo")

    assert resposta.status_code == 200
    assert resposta.json()["projeto"] == "Respira"


# ==========================================
# 2. OS CINCO CASOS DA ENTREGA 4
# ==========================================

def test_entrada_valida():
    resposta = client.post("/predict", json=entrada_valida())

    assert resposta.status_code == 200

    resultado = resposta.json()

    assert resultado["projeto"] == "Respira"
    assert 1 <= resultado["previsao"] <= 10
    assert resultado["escala"] == "1 a 10"
    assert resultado["modelo"] == META["versao"]          # versão do modelo na resposta
    assert resultado["faixa"] in {"leve", "moderada", "alta"}
    assert resultado["intervalo"][0] <= resultado["previsao"] <= resultado["intervalo"][1]
    assert resultado["aviso"]
    assert "188" in resultado["apoio"]
    assert resultado["alertas"] == []


def test_campo_opcional_em_branco():
    dados = entrada_valida(**{"Diet Quality (1-10)": None, "Heart Rate (bpm)": None})

    resposta = client.post("/predict", json=dados)

    assert resposta.status_code == 200                      # o imputer resolve
    assert 1 <= resposta.json()["previsao"] <= 10


def test_campo_opcional_ausente():
    dados = entrada_valida()
    del dados["Alcohol Consumption (drinks/week)"]

    resposta = client.post("/predict", json=dados)

    assert resposta.status_code == 200


def test_fora_da_faixa():
    resposta = client.post("/predict", json=entrada_valida(Age=150))

    assert resposta.status_code == 422
    assert "Age" in campos_com_erro(resposta)


def test_categoria_desconhecida():
    resposta = client.post("/predict", json=entrada_valida(Occupation="Medicina"))

    assert resposta.status_code == 422
    assert "Occupation" in campos_com_erro(resposta)


def test_campo_obrigatorio_faltando():
    dados = entrada_valida()
    del dados["Stress Level (1-10)"]

    resposta = client.post("/predict", json=dados)

    assert resposta.status_code == 422
    assert "Stress Level (1-10)" in campos_com_erro(resposta)


# ==========================================
# 3. REGRAS EXTRAS
# ==========================================

def test_campo_desconhecido_recusado():
    # terapia e medicação saíram do modelo na E3: a API recusa
    resposta = client.post("/predict", json=entrada_valida(Medication="No"))

    assert resposta.status_code == 422
    assert "Medication" in campos_com_erro(resposta)


def test_alerta_fora_do_treino():
    # 10 anos é válido (passa na validação), mas o treino só tinha 18 a 64
    resposta = client.post("/predict", json=entrada_valida(Age=10))

    assert resposta.status_code == 200
    assert any("Idade" in alerta for alerta in resposta.json()["alertas"])


def test_alerta_estresse_alto():
    resposta = client.post("/predict", json=entrada_valida(**{"Stress Level (1-10)": 9}))

    assert resposta.status_code == 200
    assert any("Estresse alto" in alerta for alerta in resposta.json()["alertas"])


def test_categorias_iguais_ao_treino():
    # o contrato da API tem que aceitar exatamente as categorias vistas no treino
    campos = DadosEntrada.model_fields
    for nome, campo in campos.items():
        coluna = campo.alias
        info = META["entradas"].get(coluna, {})
        if info.get("tipo") in {"nominal", "binaria"}:
            assert set(get_args(campo.annotation)) == set(info["valores"]), coluna
