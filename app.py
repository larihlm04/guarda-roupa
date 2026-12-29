import streamlit as st
import pandas as pd
import requests
from pathlib import Path

arquivo = Path("minhas_pecas.csv")


# Muda o nome da tela atual
def ir_para(tela):
    st.session_state["tela"] = tela


# ----- TELA 1: INÍCIO -----
def tela_inicio():
    st.title("Meu guarda-roupa")
    st.write("Bem-vinda!")
    st.caption("Versão de demonstração: as peças cadastradas são visíveis para todos.")

    col1, col2 = st.columns(2)
    col1.button("📷 Cadastrar peça", on_click=ir_para, args=("cadastro",))
    col2.button("🧥 Minhas peças", on_click=ir_para, args=("pecas",))
    col1.button("🌤️ O que vestir", on_click=ir_para, args=("vestir",))


# ----- TELA 2: CADASTRO (o seu código) -----
def tela_cadastro():
    st.subheader("Cadastrar peça")

    nome = st.text_input("Nome da peça")
    cor = st.text_input("Cor da peça")
    categoria = st.selectbox("Categoria", ["Blusa", "Vestido", "Sapato", "Casaco", "Calça"])
    clima = st.selectbox("Clima", ["Agradável", "Calor", "Frio"])

    if st.button("Salvar"):
        if nome == "":
            st.warning("Escreva o nome da peça")
        else:
            st.success(f"Peça salva: {nome}, {cor}, {categoria}, {clima}")
            nova = pd.DataFrame([{"nome": nome, "cor": cor, "categoria": categoria, "clima": clima}])
            nova.to_csv(arquivo, mode="a", header=not arquivo.exists(), index=False)


# ----- TELA 3: MINHAS PEÇAS -----
def tela_pecas():
    st.subheader("Minhas peças")
    if arquivo.exists():
        st.dataframe(pd.read_csv(arquivo))
    else:
        st.info("Nenhuma peça cadastrada ainda.")


# ----- TELA 4: O QUE VESTIR -----
def tela_vestir():
    st.subheader("O que vestir hoje?")
    cidade = st.text_input("Sua cidade")

    if cidade:
        # 1. Achar a cidade
        busca = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": cidade, "count": 1, "language": "pt"},
            timeout=30,
        ).json()

        if "results" not in busca:
            st.warning("Não encontrei essa cidade.")
            return

        # 2. Pegar a temperatura máxima de hoje
        local = busca["results"][0]
        previsao = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": local["latitude"],
                "longitude": local["longitude"],
                "daily": "temperature_2m_max",
                "timezone": "auto",
            },
            timeout=30,
        ).json()
        temperatura = previsao["daily"]["temperature_2m_max"][0]

        if temperatura >= 28:
            hoje = "Calor"
        elif temperatura > 20:
            hoje = "Agradável"
        else:
            hoje = "Frio"

        st.write(f"{local['name']}: máxima de {temperatura} °C. Dia de {hoje}!")

        # 3. Mostrar as peças para esse clima
        if arquivo.exists():
            pecas = pd.read_csv(arquivo)
            st.dataframe(pecas[pecas["clima"] == hoje])


# ----- QUAL TELA MOSTRAR -----
if "tela" not in st.session_state:   # na primeira vez, começa no início
    st.session_state["tela"] = "inicio"

tela = st.session_state["tela"]

if tela != "inicio":
    st.button("⬅️ Voltar", on_click=ir_para, args=("inicio",))

if tela == "inicio":
    tela_inicio()
elif tela == "cadastro":
    tela_cadastro()
elif tela == "pecas":
    tela_pecas()
else:
    tela_vestir()
