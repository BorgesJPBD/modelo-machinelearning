import json
from pathlib import Path
from typing import List, Literal, Optional

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from src.limpeza import limpar


# ==========================================
# 1. CAMINHOS DOS ARQUIVOS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CAMINHO_MODELO = BASE_DIR / "models" / "pipeline.joblib"
CAMINHO_METADADOS = BASE_DIR / "models" / "modelo.json"


# ==========================================
# 2. CARREGAMENTO DO MODELO E METADADOS
# (uma vez, quando a API sobe)
# ==========================================

modelo = joblib.load(CAMINHO_MODELO)

with open(CAMINHO_METADADOS, "r", encoding="utf-8") as arquivo:
    metadados = json.load(arquivo)

VERSAO_MODELO = metadados["versao"]
MAE_TESTE = float(metadados["teste"]["mae"])
NOTA_MIN = float(metadados["saida"]["min"])   # Margem média de erro usada no intervalo
NOTA_MAX = float(metadados["saida"]["max"])

AVISO = (
    "Estimativa produzida por um modelo experimental, treinado com dados sintéticos. "
    "É apoio à reflexão, não diagnóstico nem avaliação clínica."
)

APOIO = (
    "Se você está sofrendo, converse com alguém. CVV: ligue 188 (24 h, gratuito) "
    "ou acesse cvv.org.br. Procure também a UBS ou o CAPS da sua cidade. "
    "Em emergência, ligue 192 (SAMU)."
)

# nomes em português para as mensagens de alerta
NOMES_PT = {
    "Age": "Idade",
    "Sleep Hours": "Horas de sono",
    "Physical Activity (hrs/week)": "Atividade física",
    "Caffeine Intake (mg/day)": "Cafeína",
    "Alcohol Consumption (drinks/week)": "Álcool",
    "Stress Level (1-10)": "Nível de estresse",
    "Heart Rate (bpm)": "Frequência cardíaca",
    "Breathing Rate (breaths/min)": "Frequência respiratória",
    "Sweating Level (1-5)": "Nível de sudorese",
    "Diet Quality (1-10)": "Qualidade da dieta",
}


# ==========================================
# 3. CONFIGURAÇÃO DA API
# ==========================================

app = FastAPI(
    title="Respira API",
    description=(
        "API de estimativa do nível de ansiedade (1 a 10) utilizando Machine Learning. "
        "Não grava os dados enviados."
    ),
    version="1.1.0"
)


# ==========================================
# 4. CONTRATO DE ENTRADA (PYDANTIC)
# Limites = limites de domínio da limpeza (src/limpeza.py).
# Categorias = as vistas no treino (models/modelo.json).
# Campos Optional podem ficar em branco: o imputer do pipeline resolve.
# ==========================================

SimNao = Literal["Yes", "No"]


class DadosEntrada(BaseModel):

    model_config = ConfigDict(
        populate_by_name=True,
        extra="forbid"
    )

    # ---- obrigatórios ----
    idade: float = Field(alias="Age", ge=0, le=120)

    horas_sono: float = Field(alias="Sleep Hours", ge=0, le=24)

    cafeina: float = Field(alias="Caffeine Intake (mg/day)", ge=0, le=2000)

    nivel_estresse: int = Field(alias="Stress Level (1-10)", ge=1, le=10)

    genero: Literal["Female", "Male", "Other"] = Field(alias="Gender")

    ocupacao: Literal[
        "Artist",
        "Athlete",
        "Chef",
        "Doctor",
        "Engineer",
        "Freelancer",
        "Lawyer",
        "Musician",
        "Nurse",
        "Other",
        "Scientist",
        "Student",
        "Teacher"
    ] = Field(alias="Occupation")

    fumante: SimNao = Field(alias="Smoking")

    historico_familiar: SimNao = Field(alias="Family History of Anxiety")

    tontura: SimNao = Field(alias="Dizziness")

    evento_recente: SimNao = Field(alias="Recent Major Life Event")

    # ---- opcionais (a pessoa pode não saber) ----
    atividade_fisica: Optional[float] = Field(
        None, alias="Physical Activity (hrs/week)", ge=0, le=168
    )

    consumo_alcool: Optional[float] = Field(
        None, alias="Alcohol Consumption (drinks/week)", ge=0, le=200
    )

    frequencia_cardiaca: Optional[float] = Field(
        None, alias="Heart Rate (bpm)", ge=30, le=220
    )

    frequencia_respiratoria: Optional[float] = Field(
        None, alias="Breathing Rate (breaths/min)", ge=4, le=60
    )

    nivel_sudorese: Optional[int] = Field(
        None, alias="Sweating Level (1-5)", ge=1, le=5
    )

    qualidade_dieta: Optional[int] = Field(
        None, alias="Diet Quality (1-10)", ge=1, le=10
    )


class Saida(BaseModel):
    projeto: str
    previsao: float
    faixa: str
    intervalo: List[float]
    margem: float
    escala: str
    modelo: str
    alertas: List[str]
    aviso: str
    apoio: str
# Define o formato padronizado da resposta JSON retornada pelo /predict

# ==========================================
# 5. REGRAS DA RESPOSTA
# ==========================================

def classificar(nota: float) -> str:
    if nota < 4:
        return "leve"
    if nota < 7:
        return "moderada"
    return "alta"


def gerar_alertas(dados: dict) -> List[str]:
    """Limites da análise de erros da E3 (README, 'Para quem não usar')."""
    alertas = []

    # fora das faixas vistas no treino: as árvores não extrapolam
    for coluna, info in metadados["entradas"].items():
        if info.get("tipo") != "numerica" or not info.get("usada"):
            continue
        valor = dados.get(coluna)
        if valor is None:
            continue
        if valor < info["min"] or valor > info["max"]:
            alertas.append(
                f"{NOMES_PT.get(coluna, coluna)} = {valor:g} está fora do que o modelo viu "
                f"no treino ({info['min']:g} a {info['max']:g}): a estimativa é menos confiável."
            )

    # estresse alto: zona em que o modelo tende a subestimar
    if dados.get("Stress Level (1-10)", 0) >= 8:
        alertas.append(
            "Estresse alto (8 ou mais): nessa situação o modelo tende a subestimar a ansiedade. "
            "Vale conversar com um profissional de saúde, qualquer que seja o resultado."
        )

    return alertas


# ==========================================
# 6. ENDPOINTS
# ==========================================

@app.get("/")
def inicio():
    return {
        "projeto": "Respira",
        "mensagem": "API funcionando!",
        "documentacao": "/docs"
    }


@app.get("/health")
def verificar_saude():
    return {
        "status": "online",
        "modelo_carregado": modelo is not None,
        "modelo": VERSAO_MODELO
    }


@app.get("/modelo")
def informacoes_modelo():
    return metadados


@app.post("/predict", response_model=Saida)
def realizar_previsao(dados: DadosEntrada):

    # 1. validado pelo pydantic; campos em branco viram None
    dados_dict = dados.model_dump(by_alias=True)

    try:
        # 2. a mesma limpeza do treino (None vira NaN; o imputer resolve)
        df = limpar(pd.DataFrame([dados_dict]))

        # 3. previsão, recortada para a escala 1-10
        resultado = float(modelo.predict(df)[0])
    except Exception:
        # sem detalhes técnicos para o usuário; o erro aparece no terminal da API
        raise HTTPException(
            status_code=500,
            detail="Erro interno ao calcular a estimativa."
        )

    resultado = max(NOTA_MIN, min(NOTA_MAX, resultado))

    # 4. a API não grava nada do que foi enviado
    return {
        "projeto": "Respira",
        "previsao": round(resultado, 1),
        "faixa": classificar(resultado),
        "intervalo": [
            round(max(NOTA_MIN, resultado - MAE_TESTE), 1),
            round(min(NOTA_MAX, resultado + MAE_TESTE), 1),
        ],
        "margem": round(MAE_TESTE, 2),
        "escala": "1 a 10",
        "modelo": VERSAO_MODELO,
        "alertas": gerar_alertas(dados_dict),
        "aviso": AVISO,
        "apoio": APOIO
    }
