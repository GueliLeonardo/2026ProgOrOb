import streamlit as st
import pandas as pd
from datetime import date, timedelta
from service import Service

class TotalizarAtendimentosProfissionaisUI:
    def main():
        st.header("Total de Atendimentos dos Profissionais")
        col1, col2 = st.columns(2)
        with col1:
            data_inicial = st.date_input("Data inicial", date.today() - timedelta(days = 30),
                                         format = "DD/MM/YYYY", key = "totprof_data_inicial")
        with col2:
            data_final = st.date_input("Data final", date.today(),
                                       format = "DD/MM/YYYY", key = "totprof_data_final")
        try:
            totais = Service.horario_totalizar_atendimentos_profissionais(data_inicial, data_final)
        except ValueError as erro:
            st.error(erro)
            return
        if len(totais) == 0: st.write("Nenhum profissional cadastrado")
        else:
            df = pd.DataFrame(totais).rename(columns = {"profissional" : "Profissional", "total" : "Total de serviços"})
            st.dataframe(df, hide_index = True)
            if df["Total de serviços"].sum() == 0:
                st.info("Nenhum serviço realizado no período informado")
            else:
                st.bar_chart(df, x = "Profissional", y = "Total de serviços")
