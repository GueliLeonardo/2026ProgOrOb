import streamlit as st

class FotoUI:
    # Componente reutilizado nas telas que permitem incluir ou alterar a foto
    # (abrir conta, cadastros de clientes/profissionais e perfis).

    def escolher(rotulo, chave):
        # Mostra o campo de envio e devolve os bytes da imagem escolhida (ou None).
        # A chave precisa ser única em cada tela, senão o Streamlit acusa widget duplicado.
        arquivo = st.file_uploader(rotulo, type = ["png", "jpg", "jpeg"], key = chave)
        if arquivo is None: return None
        foto = arquivo.getvalue()
        try:
            st.image(foto, caption = "Pré-visualização", width = 120)
        except Exception:
            pass   # arquivo corrompido: quem valida é o Service ao salvar
        return foto

    def mostrar(foto, legenda = None, largura = 150):
        # Mostra a foto atual do usuário (ou um aviso quando não existe).
        if foto: st.image(foto, caption = legenda, width = largura)
        else: st.caption("Sem foto cadastrada")
