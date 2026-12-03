
from fastapi.testclient import TestClient

from api.main import app


client = TestClient(app)


# ==========================================
# 1. TESTE DA ROTA INICIAL
# ==========================================

def test_rota_inicial():
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert resposta.json()["projeto"] == "Respira"


# ==========================================
# 2. TESTE DE SAÚDE DA API
# ==========================================

def test_health():
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "online"
    assert resposta.json()["modelo_carregado"] is True


# ==========================================
# 3. TESTE DAS INFORMAÇÕES DO MODELO
# ==========================================

def test_informacoes_modelo():
    resposta = client.get("/modelo")

    assert resposta.status_code == 200
    assert resposta.json()["projeto"] == "Respira"


# ==========================================
# 4. TESTE DE PREVISÃO
# ==========================================

def test_previsao():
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

    resposta = client.post("/predict", json=dados)

    assert resposta.status_code == 200

    resultado = resposta.json()

    assert resultado["projeto"] == "Respira"
    assert 1 <= resultado["previsao"] <= 10
    assert resultado["escala"] == "1 a 10"


# ==========================================
# 5. TESTE DE VALIDAÇÃO DOS DADOS
# ==========================================

def test_idade_invalida():
    dados = {
        "Age": 150,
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

    resposta = client.post("/predict", json=dados)

    assert resposta.status_code == 422
