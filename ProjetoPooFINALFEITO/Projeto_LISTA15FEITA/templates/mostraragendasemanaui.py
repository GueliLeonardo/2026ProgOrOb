import streamlit as st
import pandas as pd
from datetime import date, timedelta
from service import Service

class MostrarAgendaSemanaUI:
    def main():
        st.header("Agenda da Semana")
        hoje = date.today()
        st.caption(f"Horários agendados de {hoje.strftime('%d/%m/%Y')} a {(hoje + timedelta(days = 6)).strftime('%d/%m/%Y')}")
        horarios = Service.horario_agenda_da_semana()
        if len(horarios) == 0: st.write("Nenhum horário agendado para os próximos sete dias")
        else:
            dic = []
            for obj in horarios:
                cliente = Service.cliente_listar_id(obj.get_id_cliente())
                servico = Service.servico_listar_id(obj.get_id_servico())
                profissional = Service.profissional_listar_id(obj.get_id_profissional())
                if cliente != None: cliente = cliente.get_nome()
                if servico != None: servico = servico.get_descricao()
                if profissional != None: profissional = profissional.get_nome()
                dic.append({"id" : obj.get_id(), "data e hora" : obj.get_data(),
                "cliente" : cliente, "serviço" : servico, "profissional" : profissional})
            df = pd.DataFrame(dic)
            st.dataframe(df, hide_index = True, column_config = {
                "data e hora" : st.column_config.DatetimeColumn("data e hora", format = "DD/MM/YYYY HH:mm")})
