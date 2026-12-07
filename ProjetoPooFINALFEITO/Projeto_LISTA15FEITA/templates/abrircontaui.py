import streamlit as st
from service import Service
from templates.fotoui import FotoUI
import time

class AbrirContaUI:
    def main():
        st.header("Abrir Conta no Sistema")
        nome = st.text_input("Informe o nome")
        email = st.text_input("Informe o e-mail")
        fone = st.text_input("Informe o fone")
        senha = st.text_input("Informe a senha", type="password")
        foto = FotoUI.escolher("Foto (opcional)", "foto_abrir_conta")
        if st.button("Inserir"):
            try:
                Service.cliente_inserir(nome, email, fone, senha, foto)
                st.success("Conta criada com sucesso")
                time.sleep(2)
                st.rerun()
            except ValueError as erro:
                st.error(erro)
            