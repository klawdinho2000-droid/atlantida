import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
from io import BytesIO

st.set_page_config(
    page_title="Cadastro Bancário Atlântida",
    page_icon="🏦",
    layout="wide"
)

DB_NAME = "cadastros_bancarios.db"

def conectar():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

conn = conectar()
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS cadastros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cpf TEXT,
    banco TEXT,
    agencia TEXT,
    conta TEXT,
    tipo TEXT,
    pix TEXT,
    parentesco TEXT,
    criado_em TEXT
)
""")
conn.commit()

def carregar_dados():
    return pd.read_sql_query("SELECT * FROM cadastros ORDER BY nome ASC", conn)

def salvar(nome, cpf, banco, agencia, conta, tipo, pix, parentesco):
    cursor.execute("""
        INSERT INTO cadastros
        (nome, cpf, banco, agencia, conta, tipo, pix, parentesco, criado_em)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        nome, cpf, banco, agencia, conta, tipo, pix, parentesco,
        datetime.now().strftime("%d/%m/%Y %H:%M")
    ))
    conn.commit()

def excluir(id_cadastro):
    cursor.execute("DELETE FROM cadastros WHERE id = ?", (id_cadastro,))
    conn.commit()

def gerar_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Cadastros")
    return output.getvalue()

st.title("🏦 Cadastro Bancário Atlântida")
st.caption("Sistema online para salvar, consultar, excluir, imprimir e exportar cadastros bancários.")

with st.sidebar:
    st.header("Menu")
    pagina = st.radio(
        "Escolha uma opção:",
        ["Salvar cadastro", "Consultar cadastros", "Excluir cadastro", "Imprimir / Exportar"]
    )

if pagina == "Salvar cadastro":
    st.subheader("Salvar novo cadastro")

    with st.form("form_cadastro", clear_on_submit=True):
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            nome = st.text_input("Nome *")
            cpf = st.text_input("CPF")
        with col2:
            banco = st.text_input("Banco")
            agencia = st.text_input("Agência")
        with col3:
            conta = st.text_input("Conta")
            tipo = st.selectbox("Tipo", ["", "Conta Corrente", "Conta Poupança", "Conta Salário", "PIX"])
        with col4:
            pix = st.text_input("PIX")
            parentesco = st.text_input("Parentesco")

        enviar = st.form_submit_button("Salvar cadastro")

        if enviar:
            if not nome.strip():
                st.error("O campo Nome é obrigatório.")
            else:
                salvar(nome.strip(), cpf.strip(), banco.strip(), agencia.strip(), conta.strip(), tipo, pix.strip(), parentesco.strip())
                st.success("Cadastro salvo com sucesso.")

elif pagina == "Consultar cadastros":
    st.subheader("Consultar cadastros")

    df = carregar_dados()

    busca = st.text_input("Buscar por nome, CPF, banco ou PIX")

    if busca:
        busca_lower = busca.lower()
        df = df[
            df["nome"].fillna("").str.lower().str.contains(busca_lower) |
            df["cpf"].fillna("").str.lower().str.contains(busca_lower) |
            df["banco"].fillna("").str.lower().str.contains(busca_lower) |
            df["pix"].fillna("").str.lower().str.contains(busca_lower)
        ]

    st.dataframe(df, use_container_width=True, hide_index=True)

elif pagina == "Excluir cadastro":
    st.subheader("Excluir cadastro")

    df = carregar_dados()

    if df.empty:
        st.info("Nenhum cadastro encontrado.")
    else:
        opcoes = {
            f'{row["id"]} - {row["nome"]} - CPF: {row["cpf"]}': row["id"]
            for _, row in df.iterrows()
        }

        escolhido = st.selectbox("Selecione o cadastro para excluir", list(opcoes.keys()))

        if st.button("Excluir cadastro selecionado", type="primary"):
            excluir(opcoes[escolhido])
            st.success("Cadastro excluído com sucesso.")
            st.rerun()

elif pagina == "Imprimir / Exportar":
    st.subheader("Imprimir / Exportar")

    df = carregar_dados()

    if df.empty:
        st.info("Nenhum cadastro encontrado.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)

        excel = gerar_excel(df)

        st.download_button(
            label="Baixar em Excel",
            data=excel,
            file_name="cadastros_bancarios_atlantida.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        csv = df.to_csv(index=False, sep=";").encode("utf-8-sig")

        st.download_button(
            label="Baixar em CSV",
            data=csv,
            file_name="cadastros_bancarios_atlantida.csv",
            mime="text/csv"
        )

        st.info("Para imprimir, use CTRL + P no navegador.")
