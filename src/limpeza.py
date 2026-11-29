"""Limpeza linha a linha do projeto Respira.

Mesma função da Entrega 2 (notebooks/01_eda.ipynb, seção 2), agora num módulo
para ser importada pelo notebook da E3 e pela API da E4.

Regra: nada aqui aprende com os dados. Tudo que aprende (imputer, scaler,
encoder) está dentro do Pipeline salvo em models/pipeline.joblib.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ALVO = "Anxiety Level (1-10)"

COLS_BINARIAS = ["Smoking", "Family History of Anxiety", "Dizziness",
                 "Medication", "Recent Major Life Event"]
COLS_NOMINAIS = ["Gender", "Occupation"]

# limites de domínio (min, max) -- não aprendem nada dos dados
LIMITES = {
    "Age": (0, 120),
    "Sleep Hours": (0, 24),
    "Physical Activity (hrs/week)": (0, 168),
    "Caffeine Intake (mg/day)": (0, 2000),
    "Alcohol Consumption (drinks/week)": (0, 200),
    "Stress Level (1-10)": (1, 10),
    "Heart Rate (bpm)": (30, 220),
    "Breathing Rate (breaths/min)": (4, 60),
    "Sweating Level (1-5)": (1, 5),
    "Therapy Sessions (per month)": (0, 31),
    "Diet Quality (1-10)": (1, 10),
}
COLS_NUMERICAS = list(LIMITES)
COLS_ENTRADA = COLS_NUMERICAS + COLS_NOMINAIS + COLS_BINARIAS

AUSENTES_TEXTO = {"", "?", "na", "n/a", "nan", "none", "null", "-"}
SIM = {"yes", "y", "sim", "s", "true", "1"}
NAO = {"no", "n", "nao", "não", "false", "0"}


def _bin(v):
    if pd.isna(v):
        return np.nan
    t = str(v).strip().lower()
    if t in AUSENTES_TEXTO:
        return np.nan
    if t in SIM:
        return "Yes"
    if t in NAO:
        return "No"
    return np.nan  # valor desconhecido numa binária: trata como ausente


def _txt(v):
    if pd.isna(v):
        return np.nan
    t = str(v).strip()
    return np.nan if t.lower() in AUSENTES_TEXTO else t.title()


def limpar(df, verbose=False):
    """Limpeza linha a linha. Não aprende nada dos dados; roda igual no treino e na API.

    - padroniza nomes de colunas, binárias (Yes/No) e texto das nominais;
    - ausentes disfarçados ("?", "NA", "") viram NaN;
    - valores fora do limite de domínio viram NaN (o imputer do pipeline resolve);
    - garante que todas as colunas de entrada existam (coluna faltando vira NaN).
    Não mexe no alvo.
    """
    d = df.copy()
    d.columns = [c.strip() for c in d.columns]
    d = d.drop_duplicates()
    for c in COLS_ENTRADA:
        if c not in d:
            d[c] = np.nan
    for c in COLS_BINARIAS:
        d[c] = d[c].map(_bin).astype(object)
    for c in COLS_NOMINAIS:
        d[c] = d[c].map(_txt).astype(object)
    for c, (lo, hi) in LIMITES.items():
        d[c] = pd.to_numeric(d[c], errors="coerce").astype(float)
        fora = (d[c] < lo) | (d[c] > hi)
        if verbose and fora.sum():
            print(f"  {c}: {int(fora.sum())} valores fora de [{lo}, {hi}] -> NaN")
        d.loc[fora, c] = np.nan
    return d


def construir_pre(sem=()):
    """Pré-processador da E2: um caminho por tipo de coluna, sem fit.

    `sem` lista colunas que ficam de fora (usado na ablação da E3). As colunas
    excluídas podem continuar chegando na API: o ColumnTransformer as ignora.
    """
    sem = set(sem)
    num_cols = [c for c in COLS_NUMERICAS if c not in sem]
    nom_cols = [c for c in COLS_NOMINAIS if c not in sem]
    bin_cols = [c for c in COLS_BINARIAS if c not in sem]
    num = Pipeline([("imp", SimpleImputer(strategy="median")),
                    ("esc", StandardScaler())])
    nom = Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                    ("ohe", OneHotEncoder(handle_unknown="ignore"))])
    bina = Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                     ("ohe", OneHotEncoder(drop="if_binary", handle_unknown="ignore"))])
    return ColumnTransformer([("num", num, num_cols),
                              ("nom", nom, nom_cols),
                              ("bin", bina, bin_cols)], remainder="drop")
