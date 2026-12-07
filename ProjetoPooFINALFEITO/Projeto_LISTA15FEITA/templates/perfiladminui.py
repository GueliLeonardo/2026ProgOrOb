import streamlit as st
from service import Service
from templates.fotoui import FotoUI
import time

class PerfilAdminUI:
    def main():
        st.header("Meus Dados")
        op = Service.cliente_listar_id(st.session_state["usuario_id"])
        FotoUI.mostrar(op.get_foto(), "Minha foto")
        nome = st.text_input("Informe o novo nome", op.get_nome(), disabled = True)
        email = st.text_input("Informe o novo e-mail", op.get_email(), disabled = True)
        fone = st.text_input("Informe o novo fone", op.get_fone())
        senha = st.text_input("Informe a nova senha", op.get_senha(), type="password")
        foto = FotoUI.escolher("Alterar foto (deixe vazio para manter a atual)", "foto_perfil_admin")
        if st.button("Atualizar"):
            try:
                id = op.get_id()
                Service.cliente_atualizar(id, nome, email, fone, senha, foto)
                st.success("Dados atualizado com sucesso")
                time.sleep(2)
                st.rerun()
            except ValueError as erro:
                st.error(erro)
                        