
import os

import streamlit as st
import requests


# ==========================================
# 1. CONFIGURAÇÃO DA PÁGINA
# ==========================================

st.set_page_config(
    page_title="Respira | Estimativa de ansiedade",
    layout="centered"
)


# ==========================================
# 2. ESTILIZAÇÃO CSS
# (o tema claro está fixado em .streamlit/config.toml)
# ==========================================

st.markdown("""
<style>

header[data-testid="stHeader"],
div[data-testid="stToolbar"],
#MainMenu, footer {
    display: none !important;
}

.stApp {
    background: #ffffff;
}

.block-container {
    max-width: 760px;
    padding-top: 0;
    padding-bottom: 4rem;
}

/* ---------- cabeçalho ---------- */
.faixa-topo {
    height: 6px;
    background: #1e5a3a;
    margin: 0 0 32px;
}

.cabecalho {
    border-bottom: 1px solid #d8ddd9;
    padding-bottom: 20px;
    margin-bottom: 20px;
}

.cabecalho h1 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 40px !important;
    font-weight: 700 !important;
    color: #1e5a3a !important;
    margin: 0 !important;
    padding: 0 !important;
}

.cabecalho .subtitulo {
    font-size: 17px;
    color: #4a524d;
    margin: 4px 0 0;
}

.intro {
    font-size: 16px;
    line-height: 1.6;
    color: #2b302d;
    margin: 0 0 6px;
}

.status {
    font-size: 14px;
    margin: 0 0 8px;
}

.status.ok  { color: #4a524d; }
.status.off { color: #a3361b; font-weight: 600; }

/* ---------- seções do formulário ---------- */
div[data-testid="stForm"] {
    border: none;
    padding: 0;
}

.secao {
    border-top: 1px solid #d8ddd9;
    padding-top: 22px;
    margin: 18px 0 4px;
}

.secao h3 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 22px !important;
    font-weight: 700 !important;
    color: #1f2421 !important;
    margin: 0 !important;
    padding: 0 !important;
}

.secao p {
    font-size: 14px;
    color: #6a726d;
    margin: 4px 0 0;
}

/* botão */
.stFormSubmitButton button {
    background: #1e5a3a;
    color: #ffffff;
    border: none;
    border-radius: 4px;
    padding: 12px;
    margin-top: 12px;
}

.stFormSubmitButton button p {
    font-size: 17px;
    font-weight: 600;
}

.stFormSubmitButton button:hover {
    background: #164630;
    color: #ffffff;
}

/* ---------- resultado ---------- */
.resultado {
    border: 1px solid #c9d0cb;
    border-left: 6px solid;
    padding: 24px 28px;
    margin-top: 28px;
}

.resultado.leve     { border-left-color: #2e7d4f; }
.resultado.moderada { border-left-color: #c48a12; }
.resultado.alta     { border-left-color: #b03a1e; }

.resultado .rotulo {
    font-size: 14px;
    color: #6a726d;
    margin: 0;
}

.resultado .linha-nota {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 30px;
    color: #1f2421;
    margin: 2px 0 18px;
}

.resultado .linha-nota b {
    font-size: 44px;
}

/* escala de 1 a 10 em casas */
.escala {
    display: flex;
    gap: 4px;
    margin: 0 0 6px;
}

.escala div {
    flex: 1;
    text-align: center;
    font-size: 14px;
    padding: 8px 0;
    border: 1px solid #c9d0cb;
    color: #4a524d;
    background: #ffffff;
}

.escala div.provavel {
    background: #e6ebe7;
}

.escala div.atual {
    background: #1f2421;
    border-color: #1f2421;
    color: #ffffff;
    font-weight: 700;
}

.escala-legenda {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    color: #6a726d;
    margin: 0 0 16px;
}

.resultado .explica {
    font-size: 15.5px;
    line-height: 1.6;
    color: #2b302d;
    margin: 0;
}

.nota-texto {
    font-size: 15px;
    line-height: 1.6;
    color: #2b302d;
    margin: 18px 0 0 !important;
    padding: 2px 0 2px 14px;
    border-left: 3px solid #d8ddd9;
}

.nota-texto.alerta { border-left-color: #c48a12; }
.nota-texto.apoio  { border-left-color: #2f5f8a; }

.versao {
    font-size: 13px;
    color: #8a918c;
    margin-top: 16px !important;
}

.rodape {
    border-top: 1px solid #d8ddd9;
    color: #8a918c;
    font-size: 13px;
    line-height: 1.6;
    margin-top: 40px;
    padding-top: 14px;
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

FAIXAS = {
    "leve": (
        "ansiedade leve",
        "Pelos hábitos informados, a estimativa ficou na parte baixa da escala."
    ),
    "moderada": (
        "ansiedade moderada",
        "A estimativa ficou no meio da escala. Sono, cafeína e estresse "
        "são os fatores que mais pesam no modelo."
    ),
    "alta": (
        "ansiedade alta",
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


def api_online():
    try:
        return requests.get(f"{API}/health", timeout=1.5).status_code == 200
    except requests.exceptions.RequestException:
        return False


def virgula(valor):
    return f"{valor:.1f}".replace(".", ",")


def secao(titulo, detalhe=""):
    extra = f"<p>{detalhe}</p>" if detalhe else ""
    st.markdown(f'<div class="secao"><h3>{titulo}</h3>{extra}</div>', unsafe_allow_html=True)


def escala_html(nota, de, ate):
    # dez casas, de 1 a 10: a casa da nota fica escura e a faixa provável, cinza
    casas = []
    for n in range(1, 11):
        if n == round(nota):
            classe = "atual"
        elif de - 0.5 <= n <= ate + 0.5:
            classe = "provavel"
        else:
            classe = ""
        casas.append(f'<div class="{classe}">{n}</div>')
    return '<div class="escala">' + "".join(casas) + "</div>"


# ==========================================
# 4. CABEÇALHO
# ==========================================

st.markdown("""
<div class="faixa-topo"></div>
<div class="cabecalho">
<h1>Respira</h1>
<p class="subtitulo">Estimativa do nível de ansiedade a partir de hábitos de vida</p>
</div>
<p class="intro">Responda às perguntas abaixo. Ao final, o modelo estima o seu nível de
ansiedade numa escala de 1 a 10. Leva cerca de um minuto, nada do que você digita é
guardado e o resultado não é um diagnóstico.</p>
""", unsafe_allow_html=True)

if api_online():
    st.markdown('<p class="status ok">Servidor: conectado.</p>', unsafe_allow_html=True)
else:
    st.markdown(
        '<p class="status off">Servidor desligado. Inicie a API para calcular a estimativa.</p>',
        unsafe_allow_html=True
    )


# ==========================================
# 5. FORMULÁRIO
# ==========================================

with st.form("formulario_respira", border=False):

    secao("1. Sobre você")

    col1, col2, col3 = st.columns(3)

    with col1:
        idade = st.number_input("Idade (anos)", min_value=0, max_value=120, value=25, step=1)

    with col2:
        genero = st.selectbox("Gênero", list(GENEROS), format_func=GENEROS.get)

    with col3:
        ocupacao = st.selectbox("Ocupação", list(OCUPACOES), format_func=OCUPACOES.get)

    secao("2. Hábitos")

    col1, col2 = st.columns(2)

    with col1:
        horas_sono = st.number_input(
            "Horas de sono por noite",
            min_value=0.0, max_value=24.0, value=7.0, step=0.5
        )

        cafeina = st.number_input(
            "Cafeína por dia (mg)",
            min_value=0, max_value=2000, value=100, step=10,
            help="Referência: 1 xícara de café coado (150 ml) ≈ 80 mg; "
                 "1 lata de energético ≈ 80 mg; 1 lata de refrigerante de cola ≈ 35 mg."
        )

        atividade_fisica = st.number_input(
            "Atividade física por semana (horas)",
            min_value=0.0, max_value=168.0, value=3.0, step=0.5
        )

    with col2:
        consumo_alcool = st.number_input(
            "Doses de bebida alcoólica por semana",
            min_value=0, max_value=200, value=2, step=1,
            help="1 dose ≈ 1 lata de cerveja, 1 taça de vinho ou 1 dose de destilado."
        )

        qualidade_dieta = st.slider(
            "Qualidade da alimentação (1 = muito ruim, 10 = ótima)",
            min_value=1, max_value=10, value=6
        )

        fumante = st.radio(
            "Você fuma?", list(SIM_NAO),
            format_func=SIM_NAO.get, horizontal=True
        )

    secao("3. Como você está se sentindo")

    nivel_estresse = st.slider(
        "Nível de estresse (1 = nenhum, 10 = extremo)",
        min_value=1, max_value=10, value=5
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        tontura = st.radio(
            "Tem sentido tontura?", list(SIM_NAO),
            format_func=SIM_NAO.get, horizontal=True
        )

    with col2:
        historico_familiar = st.radio(
            "Alguém da família tem ansiedade?", list(SIM_NAO),
            format_func=SIM_NAO.get, horizontal=True
        )

    with col3:
        evento_recente = st.radio(
            "Passou por algo marcante?", list(SIM_NAO),
            format_func=SIM_NAO.get, horizontal=True,
            help="Perda, mudança, separação, novo emprego..."
        )

    secao(
        "4. Sinais do corpo (opcional)",
        "Se não souber, deixe em branco. O modelo completa com um valor típico."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        frequencia_cardiaca = st.number_input(
            "Batimentos por minuto",
            min_value=30, max_value=220, value=None, step=1,
            placeholder="ex.: 75",
            help="Em repouso. Relógio, celular ou medidor de pressão mostram esse número."
        )

    with col2:
        frequencia_respiratoria = st.number_input(
            "Respirações por minuto",
            min_value=4, max_value=60, value=None, step=1,
            placeholder="ex.: 16",
            help="Conte quantas vezes você respira em 1 minuto, em repouso."
        )

    with col3:
        nivel_sudorese = st.selectbox(
            "Suor sem motivo",
            [None, 1, 2, 3, 4, 5],
            format_func=lambda v: "Não sei" if v is None else {
                1: "1 - nada", 2: "2 - pouco", 3: "3 - às vezes",
                4: "4 - bastante", 5: "5 - muito"}[v]
        )

    enviar = st.form_submit_button("Calcular estimativa", use_container_width=True)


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

    r = resposta.json()
    nome_faixa, texto = FAIXAS[r["faixa"]]
    de, ate = r["intervalo"]

    alertas = "".join(
        f'<div class="nota-texto alerta"><b>Atenção.</b> {alerta}</div>' for alerta in r["alertas"]
    )

    # HTML montado sem linhas em branco nem recuo, para o Markdown não
    # transformar nenhum trecho em bloco de código
    html = (
        f'<div class="resultado {r["faixa"]}">'
        '<p class="rotulo">Resultado</p>'
        f'<p class="linha-nota"><b>{virgula(r["previsao"])}</b> de 10, {nome_faixa}</p>'
        f'{escala_html(r["previsao"], de, ate)}'
        '<div class="escala-legenda"><span>leve</span><span>moderada</span><span>alta</span></div>'
        f'<p class="explica">{texto} O modelo costuma errar cerca de '
        f'{virgula(r["margem"])} ponto: o valor provável está entre '
        f'{virgula(de)} e {virgula(ate)} (casas em cinza).</p>'
        '</div>'
        f'{alertas}'
        f'<div class="nota-texto"><b>Aviso.</b> {r["aviso"]}</div>'
        f'<div class="nota-texto apoio"><b>Onde buscar apoio.</b> {r["apoio"]}</div>'
        f'<div class="versao">Modelo {r["modelo"]}</div>'
    )

    st.markdown(html, unsafe_allow_html=True)


# ==========================================
# 7. RODAPÉ
# ==========================================

st.markdown("""
<div class="rodape">
Respira, projeto acadêmico de Machine Learning do IFMS Campus Três Lagoas.
Modelo treinado com dados sintéticos do Kaggle. Nenhum dado digitado é armazenado.
</div>
""", unsafe_allow_html=True)
