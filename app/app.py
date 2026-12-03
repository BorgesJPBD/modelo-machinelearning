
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
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #f5f8f5;
}

.block-container {
    max-width: 1050px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

header {
    background-color: transparent !important;
}

h1, h2, h3 {
    color: #174d35 !important;
}

p, label, span {
    color: #34483c;
}

.hero {
    background: linear-gradient(135deg, #174d35, #2d8054);
    padding: 35px;
    border-radius: 18px;
    color: white;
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
}

.section {
    background-color: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e2ebe3;
    margin-bottom: 15px;
}

div[data-testid="stForm"] {
    background-color: white;
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #e2ebe3;
}

.stButton button,
.stFormSubmitButton button {
    background-color: #247447;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 12px;
    font-weight: bold;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #185b36;
    color: white;
}

.resultado {
    background-color: #e5f3e9;
    border: 1px solid #b8ddc3;
    border-radius: 15px;
    padding: 25px;
    text-align: center;
    margin-top: 20px;
}

.resultado h2 {
    color: #174d35;
    font-size: 36px;
}

.aviso {
    background-color: #fff8e5;
    border-left: 5px solid #d9a441;
    padding: 15px;
    border-radius: 8px;
    color: #655020;
    margin-top: 15px;
}

.rodape {
    text-align: center;
    color: #84958a;
    font-size: 13px;
    margin-top: 35px;
}

div[data-testid="stAlert"] p {
    color: #ffffff !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. CONFIGURAÇÕES
# ==========================================

API_URL = "http://127.0.0.1:8000/predict"


# ==========================================
# 4. CABEÇALHO
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🌿 Respira</h1>
    <p>
        Uma ferramenta experimental de estimativa
        do nível de ansiedade utilizando Machine Learning.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style="
    background-color: #247447;
    color: #ffffff;
    padding: 15px;
    border-radius: 10px;
    margin-bottom: 20px;
">
    Preencha as informações abaixo para gerar uma estimativa.
    A ferramenta não realiza diagnósticos ou avaliações clínicas.
</div>
""", unsafe_allow_html=True)


# ==========================================
# 5. FORMULÁRIO
# ==========================================

with st.form("formulario_respira"):

    st.header("01. Informações pessoais")

    col1, col2, col3 = st.columns(3)

    with col1:
        idade = st.number_input(
            "Idade",
            min_value=0,
            max_value=120,
            value=25
        )

    with col2:
        genero = st.selectbox(
            "Gênero",
            ["Female", "Male", "Other"]
        )

    with col3:
        ocupacao = st.selectbox(
            "Ocupação",
            [
                "Artist", "Athlete", "Chef", "Doctor",
                "Engineer", "Freelancer", "Lawyer",
                "Musician", "Nurse", "Other",
                "Scientist", "Student", "Teacher"
            ]
        )

    st.divider()

    st.header("02. Hábitos e rotina")

    col1, col2 = st.columns(2)

    with col1:
        horas_sono = st.number_input(
            "Horas de sono por dia",
            min_value=0.0,
            max_value=24.0,
            value=7.0
        )

        atividade_fisica = st.number_input(
            "Atividade física (horas por semana)",
            min_value=0.0,
            max_value=168.0,
            value=3.0
        )

        cafeina = st.number_input(
            "Cafeína (mg por dia)",
            min_value=0.0,
            max_value=2000.0,
            value=100.0
        )

    with col2:
        consumo_alcool = st.number_input(
            "Álcool (doses por semana)",
            min_value=0.0,
            max_value=200.0,
            value=2.0
        )

        qualidade_dieta = st.slider(
            "Qualidade da dieta",
            min_value=1,
            max_value=10,
            value=7
        )

    st.divider()

    st.header("03. Indicadores físicos")

    col1, col2, col3 = st.columns(3)

    with col1:
        frequencia_cardiaca = st.number_input(
            "Frequência cardíaca (bpm)",
            min_value=30.0,
            max_value=220.0,
            value=75.0
        )

    with col2:
        frequencia_respiratoria = st.number_input(
            "Frequência respiratória",
            min_value=4.0,
            max_value=60.0,
            value=16.0
        )

    with col3:
        nivel_sudorese = st.slider(
            "Nível de sudorese",
            min_value=1,
            max_value=5,
            value=2
        )

    st.divider()

    st.header("04. Outros indicadores")

    col1, col2 = st.columns(2)

    with col1:
        nivel_estresse = st.slider(
            "Nível de estresse",
            min_value=1,
            max_value=10,
            value=5
        )

        fumante = st.selectbox(
            "É fumante?",
            ["No", "Yes"]
        )

    with col2:
        historico_familiar = st.selectbox(
            "Histórico familiar de ansiedade?",
            ["No", "Yes"]
        )

        tontura = st.selectbox(
            "Apresenta tontura?",
            ["No", "Yes"]
        )

    evento_recente = st.selectbox(
        "Passou por algum evento importante recentemente?",
        ["No", "Yes"]
    )

    st.divider()

    enviar = st.form_submit_button(
        "🌿 Gerar estimativa",
        use_container_width=True
    )


# ==========================================
# 6. PROCESSAMENTO DA PREVISÃO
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

        with st.spinner("Processando informações..."):

            resposta = requests.post(
                API_URL,
                json=dados,
                timeout=30
            )

        if resposta.status_code == 200:

            resultado = resposta.json()

            st.markdown("""
            <div class="section">
                <h3>Resultado da estimativa</h3>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(
                f"""
                <div class="resultado">
                    <p>Valor estimado pelo modelo</p>
                    <h2>{resultado["previsao"]:.2f} / 10</h2>
                    <p>Escala de 1 a 10</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.metric(
                "Erro médio absoluto (MAE)",
                resultado["metrica_mae"]
            )

            st.markdown(
                f"""
                <div class="aviso">
                    <strong>Aviso:</strong><br>
                    {resultado["aviso"]}
                </div>
                """,
                unsafe_allow_html=True
            )

        else:

            st.error(
                f"Erro na API: {resposta.status_code}"
            )

            st.write(resposta.text)

    except requests.exceptions.ConnectionError:

        st.error(
            "Não foi possível conectar à API. "
            "Verifique se o servidor FastAPI está iniciado."
        )

    except requests.exceptions.Timeout:

        st.error("A API demorou muito para responder.")

    except requests.exceptions.RequestException as erro:

        st.error(f"Erro na comunicação com a API: {erro}")


# ==========================================
# 7. RODAPÉ
# ==========================================

st.markdown("""
<div class="rodape">
    <p>Respira | Projeto experimental de Machine Learning</p>
    <p>Desenvolvido para fins acadêmicos.</p>
</div>
""", unsafe_allow_html=True)
