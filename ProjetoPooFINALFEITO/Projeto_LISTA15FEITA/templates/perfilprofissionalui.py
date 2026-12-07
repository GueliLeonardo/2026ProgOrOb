import streamlit as st
from service import Service
from templates.fotoui import FotoUI
import time

class PerfilProfissionalUI:
    def main():
        st.header("Meus Dados")
        op = Service.profissional_listar_id(st.session_state["usuario_id"])
        FotoUI.mostrar(op.get_foto(), "Minha foto")
        nome = st.text_input("Informe o novo nome", op.get_nome())
        email = st.text_input("Informe o novo e-mail", op.get_email())
        especialidade = st.text_input("Informe a nova especialidade", op.get_especialidade())
        senha = st.text_input("Informe a nova senha", op.get_senha(), type="password")
        foto = FotoUI.escolher("Alterar foto (deixe vazio para manter a atual)", "foto_perfil_profissional")
        if st.button("Atualizar"):
            try:
                id = op.get_id()
                Service.profissional_atualizar(id, nome, email, especialidade, senha, foto)
                st.success("Profissional atualizado com sucesso")
                time.sleep(2)
                st.rerun()
            except ValueError as erro:
                st.error(erro)
                        