
import os

import streamlit as st
import requests


# ==========================================
# 1. CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Respira | Estimativa",
    page_icon="🌿",
    layout="wide"
)


# ==========================================
# 2. ESTILIZAÇÃO CSS
# (o tema claro está fixado em .streamlit/config.toml)
# ==========================================

st.markdown("""
<style>

.block-container {
    max-width: 1050px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #174d35 !important;
}

.hero {
    background: linear-gradient(135deg, #174d35, #2d8054);
    padding: 35px;
    border-radius: 18px;
    margin-bottom: 25px;
}

.hero h1 {
    color: #ffffff !important;
    font-size: 42px;
    margin-bottom: 5px;
}

.hero p {
    color: #e4f3e8 !important;
    font-size: 16px;
    margin: 0;
}

div[data-testid="stForm"] {
    background-color: white;
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #e2ebe3;
}

.stFormSubmitButton button {
    background-color: #247447;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 12px;
    font-weight: bold;
}

.stFormSubmitButton button:hover {
    background-color: #185b36;
    color: white;
}

.resultado {
    border-radius: 15px;
    padding: 25px;
    text-align: center;
    margin-top: 10px;
    border: 1px solid;
}

.resultado h2 {
    font-size: 40px;
    margin: 4px 0;
}

.resultado p {
    margin: 2px 0;
    color: #34483c;
}

.leve     { background-color: #e5f3e9; border-color: #b8ddc3; }
.moderada { background-color: #fff6e0; border-color: #f0d48a; }
.alta     { background-color: #fde8e6; border-color: #f2b8b0; }

.aviso {
    background-color: #fff8e5;
    border-left: 5px solid #d9a441;
    padding: 15px;
    border-radius: 8px;
    color: #655020;
    margin-top: 15px;
}

.apoio {
    background-color: #eaf2fb;
    border-left: 5px solid #3b78b5;
    padding: 15px;
    border-radius: 8px;
    color: #1f3f60;
    margin-top: 15px;
}

.rodape {
    text-align: center;
    color: #84958a;
    font-size: 13px;
    margin-top: 35px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. CONFIGURAÇÕES E RÓTULOS EM PORTUGUÊS
# ==========================================

API = os.getenv("RESPIRA_API", "http://127.0.0.1:8000")

GENEROS = {"Female": "Feminino", "Male": "Masculino", "Other": "Outro"}

OCUPACOES = {
    "Student": "Estudante",
    "Teacher": "Professor(a)",
    "Engineer": "Engenheiro(a)",
    "Doctor": "Médico(a)",
    "Nurse": "Enfermeiro(a)",
    "Lawyer": "Advogado(a)",
    "Scientist": "Cientista",
    "Artist": "Artista",
    "Musician": "Músico(a)",
    "Chef": "Cozinheiro(a) / chef",
    "Athlete": "Atleta",
    "Freelancer": "Autônomo(a) / freelancer",
    "Other": "Outra",
}

SIM_NAO = {"No": "Não", "Yes": "Sim"}

# para traduzir os erros 422 da API
CAMPOS_PT = {
    "Age": "Idade",
    "Gender": "Gênero",
    "Occupation": "Ocupação",
    "Sleep Hours": "Horas de sono",
    "Physical Activity (hrs/week)": "Atividade física",
    "Caffeine Intake (mg/day)": "Cafeína",
    "Alcohol Consumption (drinks/week)": "Álcool",
    "Diet Quality (1-10)": "Qualidade da alimentação",
    "Heart Rate (bpm)": "Frequência cardíaca",
    "Breathing Rate (breaths/min)": "Frequência respiratória",
    "Sweating Level (1-5)": "Suor",
    "Stress Level (1-10)": "Nível de estresse",
    "Smoking": "Fumante",
    "Family History of Anxiety": "Histórico familiar",
    "Dizziness": "Tontura",
    "Recent Major Life Event": "Evento marcante recente",
}

MENSAGENS = {
    "leve": (
        "Ansiedade leve",
        "Pelos hábitos informados, a estimativa ficou na parte baixa da escala."
    ),
    "moderada": (
        "Ansiedade moderada",
        "A estimativa ficou no meio da escala. Sono, cafeína e estresse "
        "são os fatores que mais pesam no modelo."
    ),
    "alta": (
        "Ansiedade alta",
        "A estimativa ficou na parte alta da escala. Vale conversar com "
        "um profissional de saúde."
    ),
}


def traduzir_erro(erro):
    campo = CAMPOS_PT.get(str(erro["loc"][-1]), str(erro["loc"][-1]))
    tipo = erro.get("type", "")
    if tipo == "missing":
        return f"{campo}: preencha este campo."
    if tipo.startswith(("greater_than", "less_than")):
        return f"{campo}: valor fora do permitido."
    if tipo == "literal_error":
        return f"{campo}: escolha uma das opções da lista."
    if tipo == "extra_forbidden":
        return f"{campo}: campo não usado pelo modelo."
    return f"{campo}: valor inválido."


# ==========================================
# 4. CABEÇALHO
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🌿 Respira</h1>
    <p>
        Uma estimativa do seu nível de ansiedade, de 1 a 10,
        a partir dos seus hábitos e de alguns sinais do corpo.
    </p>
</div>
""", unsafe_allow_html=True)

st.info(
    "Preencha o formulário e clique em **Calcular estimativa**. "
    "Os campos marcados como *opcional* podem ficar em branco se você não souber. "
    "Nada do que você digita é guardado. "
    "A ferramenta não faz diagnóstico."
)


# ==========================================
# 5. FORMULÁRIO
# ==========================================

with st.form("formulario_respira"):

    st.subheader("1. Sobre você")

    col1, col2, col3 = st.columns(3)

    with col1:
        idade = st.number_input(
            "Idade (anos)",
            min_value=0,
            max_value=120,
            value=25,
            step=1
        )

    with col2:
        genero = st.selectbox(
            "Gênero",
            list(GENEROS),
            format_func=GENEROS.get
        )

    with col3:
        ocupacao = st.selectbox(
            "Ocupação",
            list(OCUPACOES),
            format_func=OCUPACOES.get
        )

    st.divider()

    st.subheader("2. Hábitos")

    col1, col2 = st.columns(2)

    with col1:
        horas_sono = st.number_input(
            "Horas de sono por noite",
            min_value=0.0,
            max_value=24.0,
            value=7.0,
            step=0.5
        )

        cafeina = st.number_input(
            "Cafeína por dia (mg)",
            min_value=0,
            max_value=2000,
            value=100,
            step=10,
            help="Referência: 1 xícara de café coado (150 ml) ≈ 80 mg; 1 lata de energético ≈ 80 mg; "
                 "1 lata de refrigerante de cola ≈ 35 mg."
        )

        atividade_fisica = st.number_input(
            "Atividade física por semana (horas)",
            min_value=0.0,
            max_value=168.0,
            value=3.0,
            step=0.5
        )

    with col2:
        consumo_alcool = st.number_input(
            "Doses de bebida alcoólica por semana",
            min_value=0,
            max_value=200,
            value=2,
            step=1,
            help="1 dose ≈ 1 lata de cerveja, 1 taça de vinho ou 1 dose de destilado."
        )

        qualidade_dieta = st.slider(
            "Qualidade da alimentação (1 = muito ruim, 10 = ótima)",
            min_value=1,
            max_value=10,
            value=6
        )

        fumante = st.radio(
            "Você fuma?",
            list(SIM_NAO),
            format_func=SIM_NAO.get,
            horizontal=True
        )

    st.divider()

    st.subheader("3. Como você está se sentindo")

    col1, col2 = st.columns(2)

    with col1:
        nivel_estresse = st.slider(
            "Nível de estresse (1 = nenhum, 10 = extremo)",
            min_value=1,
            max_value=10,
            value=5
        )

        tontura = st.radio(
            "Tem sentido tontura?",
            list(SIM_NAO),
            format_func=SIM_NAO.get,
            horizontal=True
        )

    with col2:
        historico_familiar = st.radio(
            "Alguém da família tem ansiedade?",
            list(SIM_NAO),
            format_func=SIM_NAO.get,
            horizontal=True
        )

        evento_recente = st.radio(
            "Passou por um acontecimento marcante recentemente? "
            "(perda, mudança, separação, novo emprego...)",
            list(SIM_NAO),
            format_func=SIM_NAO.get,
            horizontal=True
        )

    st.divider()

    st.subheader("4. Sinais do corpo · opcional")
    st.caption("Se não souber, deixe em branco. O modelo completa com um valor típico.")

    col1, col2, col3 = st.columns(3)

    with col1:
        frequencia_cardiaca = st.number_input(
            "Batimentos por minuto (em repouso)",
            min_value=30,
            max_value=220,
            value=None,
            step=1,
            placeholder="ex.: 75",
            help="Relógio, celular ou medidor de pressão mostram esse número."
        )

    with col2:
        frequencia_respiratoria = st.number_input(
            "Respirações por minuto",
            min_value=4,
            max_value=60,
            value=None,
            step=1,
            placeholder="ex.: 16",
            help="Conte quantas vezes você respira em 1 minuto, em repouso."
        )

    with col3:
        nivel_sudorese = st.selectbox(
            "Quanto você tem suado sem motivo?",
            [None, 1, 2, 3, 4, 5],
            format_func=lambda v: "Não sei" if v is None else {
                1: "1 · nada", 2: "2 · pouco", 3: "3 · às vezes",
                4: "4 · bastante", 5: "5 · muito"}[v]
        )

    st.divider()

    enviar = st.form_submit_button(
        "🌿 Calcular estimativa",
        use_container_width=True
    )


# ==========================================
# 6. CHAMADA À API E RESPOSTA
# ==========================================

if enviar:

    dados = {
        "Age": idade,
        "Sleep Hours": horas_sono,
        "Physical Activity (hrs/week)": atividade_fisica,
        "Caffeine Intake (mg/day)": cafeina,
        "Alcohol Consumption (drinks/week)": consumo_alcool,
        "Stress Level (1-10)": nivel_estresse,
        "Heart Rate (bpm)": frequencia_cardiaca,
        "Breathing Rate (breaths/min)": frequencia_respiratoria,
        "Sweating Level (1-5)": nivel_sudorese,
        "Diet Quality (1-10)": qualidade_dieta,
        "Gender": genero,
        "Occupation": ocupacao,
        "Smoking": fumante,
        "Family History of Anxiety": historico_familiar,
        "Dizziness": tontura,
        "Recent Major Life Event": evento_recente
    }

    try:
        with st.spinner("Calculando..."):
            resposta = requests.post(f"{API}/predict", json=dados, timeout=30)

    except requests.exceptions.ConnectionError:
        st.error(
            "Não foi possível falar com o servidor do Respira. "
            "Ele parece estar desligado: inicie a API e tente de novo."
        )
        st.stop()

    except requests.exceptions.Timeout:
        st.error("O servidor demorou demais para responder. Tente de novo em instantes.")
        st.stop()

    except requests.exceptions.RequestException:
        st.error("Não foi possível falar com o servidor do Respira. Tente de novo.")
        st.stop()

    if resposta.status_code == 422:
        st.warning("Algumas respostas precisam ser corrigidas:")
        for erro in resposta.json().get("detail", []):
            st.warning(traduzir_erro(erro))
        st.stop()

    if resposta.status_code != 200:
        st.error("O servidor não conseguiu calcular a estimativa agora. Tente de novo.")
        st.stop()

    resultado = resposta.json()
    titulo, texto = MENSAGENS[resultado["faixa"]]
    nota = f"{resultado['previsao']:.1f}".replace(".", ",")
    de, ate = (f"{v:.1f}".replace(".", ",") for v in resultado["intervalo"])
    margem = f"{resultado['margem']:.1f}".replace(".", ",")

    st.subheader("Resultado")

    st.markdown(
        f"""
        <div class="resultado {resultado['faixa']}">
            <p>Estimativa do modelo</p>
            <h2>{titulo}</h2>
            <p style="font-size: 22px;"><strong>{nota}</strong> numa escala de 1 a 10</p>
            <p>O modelo costuma errar cerca de {margem} ponto:
               o valor provável está entre <strong>{de}</strong> e <strong>{ate}</strong>.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write(texto)

    for alerta in resultado["alertas"]:
        st.warning(alerta)

    st.markdown(
        f"""
        <div class="aviso">
            <strong>Aviso:</strong> {resultado["aviso"]}
        </div>
        <div class="apoio">
            <strong>Onde buscar apoio:</strong> {resultado["apoio"]}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(f"Modelo {resultado['modelo']}")


# ==========================================
# 7. RODAPÉ
# ==========================================

st.markdown("""
<div class="rodape">
    <p>Respira · projeto acadêmico de Machine Learning (IFMS) · dados sintéticos do Kaggle</p>
    <p>Nenhum dado digitado é armazenado.</p>
</div>
""", unsafe_allow_html=True)
