import streamlit as st
import pandas as pd
from datetime import date, timedelta
from service import Service

class TotalizarMeusAtendimentosUI:
    def main():
        st.header("Total dos Meus Atendimentos")
        col1, col2 = st.columns(2)
        with col1:
            data_inicial = st.date_input("Data inicial", date.today() - timedelta(days = 30),
                                         format = "DD/MM/YYYY", key = "totmeus_data_inicial")
        with col2:
            data_final = st.date_input("Data final", date.today(),
                                       format = "DD/MM/YYYY", key = "totmeus_data_final")
        try:
            totais = Service.horario_totalizar_meus_atendimentos(st.session_state["usuario_id"], data_inicial, data_final)
        except ValueError as erro:
            st.error(erro)
            return
        if len(totais) == 0: st.write("Nenhum serviço cadastrado")
        else:
            df = pd.DataFrame(totais).rename(columns = {"serviço" : "Serviço", "quantidade" : "Quantidade"})
            st.dataframe(df, hide_index = True)
            if df["Quantidade"].sum() == 0:
                st.info("Você não realizou nenhum serviço no período informado")
            else:
                st.bar_chart(df, x = "Serviço", y = "Quantidade")
