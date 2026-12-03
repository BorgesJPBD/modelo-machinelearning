# Respira

Estimativa do nível de ansiedade a partir de hábitos de vida e sinais vitais.

**Entregas 1, 2, 3 e 4 · Machine Learning · Projeto Final**

> ⚠️ Projeto acadêmico desenvolvido com dados sintéticos. Não é uma ferramenta de triagem clínica, diagnóstico ou substituição de avaliação profissional.

---

## 1. Grupo e repositório

| Campo | Informação |
|---|---|
| Projeto | Respira |
| Repositório | [modelo-machinelearning](https://github.com/BorgesJPBD/modelo-machinelearning) |
| Linguagem | Python |
| Área | Machine Learning |
| Instituição | IFMS |

---

## 2. Objetivo do projeto

O Respira tem como objetivo desenvolver um modelo de Machine Learning capaz de estimar um nível de ansiedade em uma escala de 1 a 10, utilizando informações relacionadas a hábitos de vida e indicadores físicos.

O projeto foi desenvolvido em etapas, envolvendo análise exploratória, preparação dos dados, treinamento e avaliação do modelo, disponibilização de uma API e criação de uma interface gráfica para interação com o usuário.

---

## 3. Tecnologias utilizadas

- Python 3.12
- Pandas
- NumPy
- Matplotlib
- Scikit-learn
- Joblib
- FastAPI
- Streamlit
- Pydantic
- Pytest
- Uvicorn

---

## 4. Desenvolvimento do modelo

### 4.1. Preparação dos dados

A preparação dos dados envolve:

- Tratamento de valores ausentes.
- Remoção de registros duplicados.
- Padronização de variáveis categóricas.
- Conversão de variáveis numéricas.
- Verificação de valores fora dos limites esperados.
- Preparação das variáveis para treinamento.

O processo de limpeza está implementado em `src/limpeza.py`.

### 4.2. Modelo utilizado

O algoritmo escolhido para a versão final foi o **HistGradientBoostingRegressor**, utilizado para realizar uma tarefa de regressão.

O modelo recebe informações sobre hábitos de vida e indicadores físicos e produz uma estimativa numérica entre 1 e 10.

### 4.3. Variáveis utilizadas

O modelo final utiliza 16 variáveis de entrada:

| Categoria | Variáveis |
|---|---|
| Informações pessoais | Age, Gender, Occupation |
| Hábitos de vida | Sleep Hours, Physical Activity (hrs/week), Caffeine Intake (mg/day), Alcohol Consumption (drinks/week), Smoking, Diet Quality (1-10) |
| Histórico e acontecimentos | Family History of Anxiety, Recent Major Life Event |
| Indicadores físicos | Heart Rate (bpm), Breathing Rate (breaths/min), Sweating Level (1-5), Dizziness |
| Estresse | Stress Level (1-10) |

As variáveis `Medication` e `Therapy Sessions (per month)` foram excluídas do modelo final devido ao risco de vazamento de informação e causalidade reversa.

### 4.4. Métricas de avaliação

Resultados obtidos na avaliação do modelo:

| Métrica | Resultado |
|---|---:|
| MAE | 0.818 |
| RMSE | 1.0232 |
| R² | 0.7741 |
| MAE (faixa 8 a 10) | 0.8305 |

Essas métricas representam o desempenho do modelo nos dados de avaliação utilizados no projeto.

---

## 5. Fluxo de funcionamento

O funcionamento da aplicação ocorre em três etapas:

```text
Formulário (Streamlit)       API (FastAPI)          Resposta
─────────────────────        ─────────────          ────────
16 variáveis            →    Valida os dados   →    Estimativa (1-10)
Hábitos e indicadores        Aplica limpeza         MAE do modelo
Informações pessoais         Executa predict()      Aviso experimental
```

O usuário preenche o formulário na interface Streamlit. Os dados são enviados para a API FastAPI, que valida as informações, aplica o tratamento necessário e utiliza o modelo treinado para gerar a estimativa.

---

## 6. Entrega 4 — API e aplicação

Nesta etapa, o modelo foi integrado a uma API e a uma interface gráfica, permitindo realizar previsões sem precisar executar diretamente os notebooks de treinamento.

### 6.1. API com FastAPI

Arquivo principal: `api/main.py`

A API disponibiliza os seguintes endpoints:

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/` | Apresenta informações da API |
| GET | `/health` | Verifica o funcionamento da API |
| GET | `/modelo` | Retorna informações e métricas do modelo |
| POST | `/predict` | Recebe os dados e retorna uma estimativa |

A documentação interativa pode ser acessada pelo Swagger em:

`http://127.0.0.1:8000/docs`

### 6.2. Interface com Streamlit

Arquivo principal: `app/app.py`

A interface permite:

- Preencher as 16 variáveis utilizadas pelo modelo.
- Enviar as informações para a API.
- Visualizar a estimativa gerada.
- Consultar a métrica MAE do modelo.
- Visualizar o aviso de caráter experimental da ferramenta.

### 6.3. Testes automatizados

Arquivo principal: `tests/test_api.py`

Foram implementados cinco testes automatizados:

| Teste | Objetivo |
|---|---|
| Rota principal | Verificar o funcionamento do endpoint `/` |
| Health check | Verificar o estado da API |
| Metadados | Verificar as informações do modelo |
| Previsão | Verificar se a API consegue gerar uma estimativa |
| Validação | Verificar se entradas inválidas são rejeitadas |

Resultado da execução:

```text
5 passed, 1 warning
```

Todos os cinco testes foram executados com sucesso. O aviso apresentado é relacionado à compatibilidade entre bibliotecas e não representa falha nos testes.

---

## 7. Como executar o projeto

### 7.1. Clonar o repositório

```bash
git clone https://github.com/BorgesJPBD/modelo-machinelearning.git
```

Acesse a pasta:

```bash
cd modelo-machinelearning
```

### 7.2. Criar o ambiente virtual

```bash
python -m venv .venv
```

Ative o ambiente virtual no Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 7.3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 7.4. Executar a API

Na raiz do projeto, execute:

```bash
uvicorn api.main:app --reload
```

A API ficará disponível em:

`http://127.0.0.1:8000`

Documentação Swagger:

`http://127.0.0.1:8000/docs`

### 7.5. Executar a interface

Abra outro terminal, acesse a pasta do projeto, ative o ambiente virtual e execute:

```bash
streamlit run app/app.py
```

A interface ficará disponível em:

`http://localhost:8501`

### 7.6. Executar os testes

Com o ambiente virtual ativado, execute:

```bash
python -m pytest -v
```

---

## 8. Estrutura do projeto

```text
modelo-machinelearning/
│
├── api/
│   ├── __init__.py
│   └── main.py
│
├── app/
│   └── app.py
│
├── data/
│
├── models/
│   ├── pipeline.joblib
│   └── modelo.json
│
├── notebooks/
│
├── src/
│   └── limpeza.py
│
├── tests/
│   ├── __init__.py
│   └── test_api.py
│
├── requirements.txt
└── README.md
```

---

## 9. Limitações do projeto

- O projeto utiliza dados sintéticos para fins acadêmicos.
- As estimativas não representam diagnósticos ou avaliações clínicas.
- O modelo não substitui profissionais de saúde.
- A variável de saída é uma estimativa experimental entre 1 e 10.
- As variáveis `Medication` e `Therapy Sessions (per month)` não são utilizadas pelo modelo final.
- O MAE representa o erro médio absoluto observado na avaliação, não uma garantia de precisão para cada previsão individual.

---

## 10. Considerações finais

O desenvolvimento do Respira permitiu aplicar conceitos de Machine Learning em um projeto prático, passando pelas etapas de preparação dos dados, treinamento, avaliação, integração com API e desenvolvimento de interface gráfica.

A quarta entrega tornou possível utilizar o modelo por meio de uma aplicação, facilitando a entrada de dados e a visualização dos resultados.

O projeto também proporcionou experiência com integração de tecnologias Python, organização de código, testes automatizados e versionamento com Git e GitHub.
