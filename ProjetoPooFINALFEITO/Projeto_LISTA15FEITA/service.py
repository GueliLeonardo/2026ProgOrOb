from models.cliente import Cliente
from dao_sql.clientedao import ClienteDAO
from models.servico import Servico
from dao_sql.servicodao import ServicoDAO
from models.horario import Horario
from dao_sql.horariodao import HorarioDAO
from models.atendimento import Atendimento
from dao_sql.atendimentodao import AtendimentoDAO
from models.profissional import Profissional
from dao_sql.profissionaldao import ProfissionalDAO
from datetime import datetime, timedelta

class Service:
    FOTO_TAMANHO_MAXIMO = 2 * 1024 * 1024   # 2 MB

    @staticmethod
    def foto_validar(foto):
        # foto = bytes da imagem enviada pelo usuário (ou None quando não há foto)
        if foto is None: return
        if len(foto) > Service.FOTO_TAMANHO_MAXIMO:
            raise ValueError("A foto deve ter no máximo 2 MB")
        eh_png = foto.startswith(b"\x89PNG\r\n\x1a\n")
        eh_jpg = foto.startswith(b"\xff\xd8\xff")
        if not (eh_png or eh_jpg):
            raise ValueError("A foto deve ser uma imagem PNG ou JPG")

    @staticmethod
    def email_validar(email, tipo, id):
        if email.casefold() == "admin":
            atual = ClienteDAO().listar_id(id) if tipo == "cliente" else None
            if atual == None or atual.get_email() != email:
                raise ValueError("E-mail reservado para o administrador")
            return
        for c in ClienteDAO().listar():
            if c.get_email().casefold() == email.casefold() and not (tipo == "cliente" and c.get_id() == id):
                raise ValueError("E-mail já cadastrado")
        for p in ProfissionalDAO().listar():
            if p.get_email().casefold() == email.casefold() and not (tipo == "profissional" and p.get_id() == id):
                raise ValueError("E-mail já cadastrado")

    @staticmethod
    def cliente_inserir(nome, email, fone, senha, foto = None):
        obj = Cliente(0, nome, email, fone, senha, foto)
        Service.email_validar(email, "cliente", 0)
        Service.foto_validar(foto)
        ClienteDAO().inserir(obj)
    @staticmethod
    def cliente_listar():
        r = ClienteDAO().listar()
        r.sort(key = lambda obj : obj.get_nome().casefold())
        return r
    @staticmethod
    def cliente_listar_id(id):
        return ClienteDAO().listar_id(id)
    @staticmethod
    def cliente_atualizar(id, nome, email, fone, senha, foto = None):
        # foto = None significa "manter a foto atual"
        obj = Cliente(id, nome, email, fone, senha, foto)
        Service.email_validar(email, "cliente", id)
        Service.foto_validar(foto)
        if foto is None:
            atual = ClienteDAO().listar_id(id)
            if atual != None: obj.set_foto(atual.get_foto())
        ClienteDAO().atualizar(obj)
    @staticmethod
    def cliente_excluir(id):
        for h in HorarioDAO().listar():
            if h.get_id_cliente() == id:
                raise ValueError("Cliente possui horário agendado e não pode ser excluído")
        ClienteDAO().excluir(id)
    @staticmethod
    def cliente_criar_admin():
        for c in Service.cliente_listar():
            if c.get_email() == "admin": return
        ClienteDAO().inserir(Cliente(0, "admin", "admin", "fone", "1234"))
    @staticmethod
    def cliente_autenticar(email, senha):
        for c in Service.cliente_listar():
            if c.get_email() == email and c.get_senha() == senha:
                return {"id": c.get_id(), "nome": c.get_nome()}
        return None        


    @staticmethod
    def servico_inserir(descricao, valor):
        obj = Servico(0, descricao, valor)
        ServicoDAO().inserir(obj)
    @staticmethod
    def servico_listar():
        r = ServicoDAO().listar()
        r.sort(key = lambda obj : obj.get_descricao().casefold())
        return r
    @staticmethod
    def servico_listar_id(id):
        return ServicoDAO().listar_id(id)
    @staticmethod
    def servico_atualizar(id, descricao, valor):
        obj = Servico(id, descricao, valor)
        ServicoDAO().atualizar(obj)
    @staticmethod
    def servico_excluir(id):
        ServicoDAO().excluir(id)


    @staticmethod
    def horario_validar_duplicidade(data, id_profissional, id):
        if id_profissional in [None, 0]: return
        for h in HorarioDAO().listar():
            if h.get_id() != id and h.get_id_profissional() == id_profissional and h.get_data() == data:
                raise ValueError("Já existe um horário nessa data e hora para o profissional")

    @staticmethod
    def horario_inserir(data, confirmado, id_cliente, id_servico, id_profissional):
        c = Horario(0, data)
        Service.horario_validar_duplicidade(data, id_profissional, 0)
        c.set_confirmado(confirmado)
        c.set_id_cliente(id_cliente)
        c.set_id_servico(id_servico)
        c.set_id_profissional(id_profissional)
        HorarioDAO().inserir(c)
    @staticmethod
    def horario_listar(): # select com order by
        r = HorarioDAO().listar()
        r.sort(key = lambda obj : obj.get_data())
        return r
    @staticmethod
    def horario_listar_id(id): 
        return HorarioDAO().listar_id(id)
    @staticmethod
    def horario_atualizar(id, data, confirmado, id_cliente, id_servico, id_profissional, pago = None):
        c = Horario(id, data)
        Service.horario_validar_duplicidade(data, id_profissional, id)
        c.set_confirmado(confirmado)
        c.set_id_cliente(id_cliente)
        c.set_id_servico(id_servico)
        c.set_id_profissional(id_profissional)
        # pago = None significa "manter a situação de pagamento atual". Só pode
        # continuar pago se o horário segue confirmado e com cliente.
        if pago is None:
            atual = HorarioDAO().listar_id(id)
            pago = atual.get_pago() if atual != None else False
        c.set_pago(pago and confirmado and id_cliente not in [None, 0])
        HorarioDAO().atualizar(c)
    @staticmethod
    def horario_excluir(id):
        h = HorarioDAO().listar_id(id)
        if h != None and h.get_id_cliente() not in [None, 0]:
            raise ValueError("Horário já agendado por um cliente e não pode ser excluído")
        HorarioDAO().excluir(id)
    @staticmethod
    def horario_listar_disponiveis(id_profissional):
        r = []
        agora = datetime.now()
        for h in Service.horario_listar():
            if h.get_data() >= agora and h.get_confirmado() == False \
            and h.get_id_cliente() == None and h.get_id_profissional() == id_profissional:
                r.append(h)
        r.sort (key = lambda h : h.get_data())
        return r
    @staticmethod
    def horario_abrir_agenda(data, hora_inicio, hora_fim, intervalo, id_profissional):
        data_inicio = datetime.strptime(data + " " + hora_inicio, "%d/%m/%Y %H:%M")
        data_fim = datetime.strptime(data + " " + hora_fim, "%d/%m/%Y %H:%M")
        if intervalo <= 0: raise ValueError("Intervalo deve ser positivo")
        delta = timedelta(minutes = intervalo)
        datas = []
        x = data_inicio
        while x <= data_fim:
            datas.append(x)
            x = x + delta
        for d in datas:
            Horario(0, d)
            Service.horario_validar_duplicidade(d, id_profissional, 0)
        for d in datas:
            Service.horario_inserir(d, False, None, None, id_profissional)
    @staticmethod
    def horario_visualizar_minha_agenda(id_profissional):
        r = []
        for h in Service.horario_listar():
            if h.get_id_profissional() == id_profissional:
                r.append(h)
        r.sort (key = lambda h : h.get_data())
        return r
    @staticmethod
    def horario_visualizar_meus_servicos(id_cliente):  # select com where
        r = []
        for h in Service.horario_listar():
            if h.get_id_cliente() == id_cliente:
                r.append(h)
        r.sort (key = lambda h : h.get_data())
        return r
    @staticmethod
    def horario_confirmar_servico(id_profissional):
        r = []
        for h in Service.horario_listar():
            if h.get_confirmado() == False \
            and h.get_id_cliente() != None and h.get_id_profissional() == id_profissional:
                r.append(h)
        r.sort (key = lambda h : h.get_data())
        return r

    @staticmethod
    def periodo_validar(data_inicial, data_final):
        # Recebe duas datas (date) e devolve o intervalo completo em datetime:
        # da 00:00 do primeiro dia até 23:59 do último dia (inclusive).
        if data_inicial > data_final:
            raise ValueError("A data inicial não pode ser maior que a data final")
        inicio = datetime.combine(data_inicial, datetime.min.time())
        fim = datetime.combine(data_final, datetime.max.time())
        return inicio, fim

    @staticmethod
    def horario_realizado(h):
        # Um serviço é considerado realizado quando foi agendado por um cliente
        # e o profissional já o confirmou.
        return h.get_confirmado() and h.get_id_cliente() not in [None, 0]

    @staticmethod
    def horario_totalizar_atendimentos_profissionais(data_inicial, data_final):
        # Total de serviços realizados por cada profissional no intervalo.
        # Todos os profissionais aparecem, inclusive os que não realizaram nenhum.
        inicio, fim = Service.periodo_validar(data_inicial, data_final)
        totais = {}
        for p in Service.profissional_listar():
            totais[p.get_id()] = {"profissional": p.get_nome(), "total": 0}
        for h in Service.horario_listar():
            if Service.horario_realizado(h) and inicio <= h.get_data() <= fim \
            and h.get_id_profissional() in totais:
                totais[h.get_id_profissional()]["total"] += 1
        return list(totais.values())

    @staticmethod
    def horario_totalizar_meus_atendimentos(id_profissional, data_inicial, data_final):
        # Quantas vezes cada tipo de serviço foi realizado pelo profissional no intervalo.
        # Todos os serviços cadastrados aparecem, inclusive os não realizados (quantidade 0).
        inicio, fim = Service.periodo_validar(data_inicial, data_final)
        totais = {}
        for s in Service.servico_listar():
            totais[s.get_id()] = {"serviço": s.get_descricao(), "quantidade": 0}
        for h in Service.horario_listar():
            if Service.horario_realizado(h) and h.get_id_profissional() == id_profissional \
            and inicio <= h.get_data() <= fim and h.get_id_servico() in totais:
                totais[h.get_id_servico()]["quantidade"] += 1
        return list(totais.values())

    @staticmethod
    def horario_agenda_da_semana():
        # Horários agendados (com cliente) dos próximos sete dias, incluindo o dia
        # atual (hoje + 6 dias), ordenados do mais cedo para o mais tarde.
        hoje = datetime.now().replace(hour = 0, minute = 0, second = 0, microsecond = 0)
        limite = hoje + timedelta(days = 7)
        r = []
        for h in Service.horario_listar():
            if h.get_id_cliente() not in [None, 0] and hoje <= h.get_data() < limite:
                r.append(h)
        r.sort(key = lambda h : h.get_data())
        return r

    @staticmethod
    def horario_listar_a_pagar(id_cliente):
        # Atendimentos do cliente já confirmados pelo profissional e ainda não pagos.
        r = []
        for h in Service.horario_visualizar_meus_servicos(id_cliente):
            if h.get_confirmado() and not h.get_pago():
                r.append(h)
        return r

    @staticmethod
    def horario_pagar(id_horario, id_cliente):
        h = HorarioDAO().listar_id(id_horario)
        if h == None or h.get_id_cliente() != id_cliente:
            raise ValueError("Horário não encontrado para este cliente")
        if not h.get_confirmado():
            raise ValueError("O atendimento ainda não foi confirmado pelo profissional")
        if h.get_pago():
            raise ValueError("Este atendimento já foi pago")
        h.set_pago(True)
        HorarioDAO().atualizar(h)

    @staticmethod
    def atendimento_inserir(data, queixa_principal, historico_saude, avaliacao, prescricao, id_horario):
        obj = Atendimento(0, data, queixa_principal, historico_saude, avaliacao, prescricao, id_horario)
        AtendimentoDAO().inserir(obj)
    @staticmethod
    def atendimento_listar():
        r = AtendimentoDAO().listar()
        r.sort(key = lambda obj : obj.get_data())
        return r
    @staticmethod
    def atendimento_listar_id(id):
        return AtendimentoDAO().listar_id(id)
    @staticmethod
    def atendimento_atualizar(id, data, queixa_principal, historico_saude, avaliacao, prescricao, id_horario):
        obj = Atendimento(id, data, queixa_principal, historico_saude, avaliacao, prescricao, id_horario)
        AtendimentoDAO().atualizar(obj)
    @staticmethod
    def atendimento_excluir(id):
        AtendimentoDAO().excluir(id)


    @staticmethod
    def profissional_inserir(nome, email, especialidade, senha, foto = None):
        obj = Profissional(0, nome, email, especialidade, senha, foto)
        Service.email_validar(email, "profissional", 0)
        Service.foto_validar(foto)
        ProfissionalDAO().inserir(obj)
    @staticmethod
    def profissional_listar():
        r = ProfissionalDAO().listar()
        r.sort(key = lambda obj : obj.get_nome().casefold())
        return r
    @staticmethod
    def profissional_listar_id(id):
        return ProfissionalDAO().listar_id(id)
    @staticmethod
    def profissional_atualizar(id, nome, email, especialidade, senha, foto = None):
        # foto = None significa "manter a foto atual"
        obj = Profissional(id, nome, email, especialidade, senha, foto)
        Service.email_validar(email, "profissional", id)
        Service.foto_validar(foto)
        if foto is None:
            atual = ProfissionalDAO().listar_id(id)
            if atual != None: obj.set_foto(atual.get_foto())
        ProfissionalDAO().atualizar(obj)
    @staticmethod
    def profissional_excluir(id):
        for h in HorarioDAO().listar():
            if h.get_id_profissional() == id:
                raise ValueError("Profissional possui horário cadastrado e não pode ser excluído")
        ProfissionalDAO().excluir(id)
    @staticmethod
    def profissional_autenticar(email, senha):
        for c in Service.profissional_listar():
            if c.get_email() == email and c.get_senha() == senha:
                return {"id": c.get_id(), "nome": c.get_nome()}
        return None        
