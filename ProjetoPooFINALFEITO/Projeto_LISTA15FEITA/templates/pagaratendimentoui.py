import streamlit as st
from service import Service
import time

class PagarAtendimentoUI:
    def main():
        st.header("Pagar Atendimento")
        horarios = Service.horario_listar_a_pagar(st.session_state["usuario_id"])
        if len(horarios) == 0: st.write("Nenhum atendimento confirmado aguardando pagamento")
        else:
            op = st.selectbox("Informe o atendimento", horarios, format_func = PagarAtendimentoUI.descricao)
            servico = Service.servico_listar_id(op.get_id_servico())
            if servico != None:
                valor = f"{servico.get_valor():.2f}".replace(".", ",")
                st.write(f"Valor a pagar: R$ {valor}")
            if st.button("Pagar"):
                try:
                    Service.horario_pagar(op.get_id(), st.session_state["usuario_id"])
                    st.success("Pagamento registrado com sucesso")
                    time.sleep(2)
                    st.rerun()
                except ValueError as erro:
                    st.error(erro)

    def descricao(horario):
        # texto mostrado no selectbox: data - serviço - profissional
        servico = Service.servico_listar_id(horario.get_id_servico())
        profissional = Service.profissional_listar_id(horario.get_id_profissional())
        servico = servico.get_descricao() if servico != None else "-"
        profissional = profissional.get_nome() if profissional != None else "-"
        return f"{horario.get_data().strftime('%d/%m/%Y %H:%M')} - {servico} - {profissional}"
