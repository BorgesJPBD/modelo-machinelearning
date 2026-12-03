
import json
from pathlib import Path
from typing import Literal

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
# ==========================================

modelo = joblib.load(CAMINHO_MODELO)

with open(CAMINHO_METADADOS, "r", encoding="utf-8") as arquivo:
    metadados = json.load(arquivo)


# ==========================================
# 3. CONFIGURAÇÃO DA API
# ==========================================

app = FastAPI(
    title="Respira API",
    description="API de estimativa do nível de ansiedade utilizando Machine Learning.",
    version="1.0.0"
)


# ==========================================
# 4. VALIDAÇÃO DOS DADOS COM PYDANTIC
# ==========================================

class DadosEntrada(BaseModel):

    model_config = ConfigDict(
        populate_by_name=True,
        extra="forbid"
    )

    idade: float = Field(alias="Age", ge=0, le=120)

    horas_sono: float = Field(
        alias="Sleep Hours", ge=0, le=24
    )

    atividade_fisica: float = Field(
        alias="Physical Activity (hrs/week)", ge=0, le=168
    )

    cafeina: float = Field(
        alias="Caffeine Intake (mg/day)", ge=0, le=2000
    )

    consumo_alcool: float = Field(
        alias="Alcohol Consumption (drinks/week)", ge=0, le=200
    )

    nivel_estresse: int = Field(
        alias="Stress Level (1-10)", ge=1, le=10
    )

    frequencia_cardiaca: float = Field(
        alias="Heart Rate (bpm)", ge=30, le=220
    )

    frequencia_respiratoria: float = Field(
        alias="Breathing Rate (breaths/min)", ge=4, le=60
    )

    nivel_sudorese: int = Field(
        alias="Sweating Level (1-5)", ge=1, le=5
    )

    qualidade_dieta: int = Field(
        alias="Diet Quality (1-10)", ge=1, le=10
    )

    genero: Literal["Female", "Male", "Other"] = Field(
        alias="Gender"
    )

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

    fumante: Literal["Yes", "No"] = Field(alias="Smoking")

    historico_familiar: Literal["Yes", "No"] = Field(
        alias="Family History of Anxiety"
    )

    tontura: Literal["Yes", "No"] = Field(alias="Dizziness")

    evento_recente: Literal["Yes", "No"] = Field(
        alias="Recent Major Life Event"
    )


# ==========================================
# 5. ENDPOINT PRINCIPAL
# ==========================================

@app.get("/")
def inicio():
    return {
        "projeto": "Respira",
        "mensagem": "API funcionando!",
        "documentacao": "/docs"
    }


# ==========================================
# 6. ENDPOINT DE SAÚDE
# ==========================================

@app.get("/health")
def verificar_saude():
    return {
        "status": "online",
        "modelo_carregado": modelo is not None
    }


# ==========================================
# 7. ENDPOINT DE INFORMAÇÕES DO MODELO
# ==========================================

@app.get("/modelo")
def informacoes_modelo():
    return metadados


# ==========================================
# 8. ENDPOINT DE PREVISÃO
# ==========================================

@app.post("/predict")
def realizar_previsao(dados: DadosEntrada):

    try:
        # Converte os dados recebidos em dicionário
        dados_dict = dados.model_dump(by_alias=True)

        # Cria um DataFrame
        df = pd.DataFrame([dados_dict])

        # Aplica a limpeza já utilizada na E3
        df = limpar(df)

        # Realiza a previsão
        resultado = modelo.predict(df)[0]

        # Limita o resultado entre 1 e 10
        resultado = max(1.0, min(10.0, float(resultado)))

        return {
            "projeto": "Respira",
            "previsao": round(resultado, 2),
            "escala": "1 a 10",
            "metrica_mae": metadados["teste"]["mae"],
            "aviso": (
                "Estimativa produzida por um modelo experimental. "
                "Não representa diagnóstico ou avaliação clínica."
            )
        }

    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao realizar previsão: {str(erro)}"
        )
