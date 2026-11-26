import random

class Simulador:

    #constantes
    DURACAO_CONTAGEM=0.5
    CONTAGENS_AVANCO_RELOGIO=15
    CONTAGENS_COLETA=20
    CONTAGENS_MAXIMA=720

    #estados agente
    ESTADO_OCIOSO="ocioso"
    ESTADO_DESLOCAMENTO="deslocamento"
    ESTADO_MINIGAME="minigame"

    #tipo de tarefa
    TIPO_NORMAL="normal"
    TIPO_COMPULSORIA="compulsoria"
    TIPO_RELAXANTE="relaxante"

    def __init__(self, agente, minigames, tarefas, tarefas_compulsorias, ansiedade_inicial, limite_avancos_sem_task):

        #referencias a dados externos
        self.agente=agente
        self.minigames=minigames

        #informações partida
        self.tarefas_restantes=list(tarefas)
        self.tarefas_compulsorias=list(tarefas_compulsorias)
        self.tarefas_concluidas=[]
        self.ansiedade=ansiedade_inicial

        #controle tempo
        self.contagem=0
        self.avancos_relogio=0
        self.avancos_sem_task=0
        self.limite_avancos_sem_task=limite_avancos_sem_task

        #controle dano inatividade
        self.dano_inatividade_pendente=False
        self.tarefa_concluida_nessa_contagem=False

        #controle tarefas
        self.tarefa_pendente=None
        self.tipo_tarefa_pendente=None
        self.tipo_tarefa_atual=None

        #controle compulsoes
        self.ultima_tarefa_compulsoria=False

        #estado do agente
        self.estado=self.ESTADO_OCIOSO
        self.minigame_atual=None
        self.minigame_anterior=None
        self.comodo_atual="corredor"
        self.contagem_chegada_prevista=None
        self.contagem_termino_prevista=None

        #controle encerramento
        self.partida_encerrada=False
        self.resultado=None

        #dados coletados
        self.observacoes=[]
        self.resumo_partida=None

    @property
    def tempo_simulado(self):
        return self.contagem*self.DURACAO_CONTAGEM

    @property
    def horario_relogio(self):
        minutos_totais=14*60+self.avancos_relogio*5

        horas=minutos_totais//60
        minutos=minutos_totais%60

        return f"{horas:02d}:{minutos:02d}"

    def executar(self):

        #inicia primeiro ciclo
        self._iniciar_proximo_ciclo()

        while not self.partida_encerrada:

            #1 - avança contagem
            self.contagem+=1
            self.tarefa_concluida_nessa_contagem=False

            #2 - atualiza relógio
            self._atualizar_relogio()

            #3 - processa estado agente
            self._processar_estado_agente()

            #4 - verifica vitória/derrota
            self._verificar_resultado()

            #5 - coleta dados, se precisar
            self._coletar_dados()

        #registra dados
        self._registrar_analise_final()

        return self.observacoes, self.resumo_partida

    def _iniciar_proximo_ciclo(self):

        #selecionar tarefa se não tiver
        if self.tarefa_pendente is None:
            self._selecionar_tarefa_pendente()

        #verificar dificuldade
        dificil=self.minigames[self.tarefa_pendente]["minigame_dificil"]

        #calcular chance relaxamento
        chance_relaxar=self.agente.obter_chance_relaxar(self.ansiedade,dificil)

        #iniciar relaxamento se decidir
        if random.random()<chance_relaxar:
            self._iniciar_tarefa("Relaxar",self.TIPO_RELAXANTE)

        #ou, iniciar tarefa pendente
        else:
            self._iniciar_tarefa(self.tarefa_pendente,self.tipo_tarefa_pendente)

    def _atualizar_relogio(self):

        if self.contagem%self.CONTAGENS_AVANCO_RELOGIO==0:
            self.avancos_relogio+=1
            self.avancos_sem_task+=1

        if self.avancos_sem_task>=self.limite_avancos_sem_task:
            self.dano_inatividade_pendente=True

    def _processar_estado_agente(self):

        if self.estado==self.ESTADO_DESLOCAMENTO:
            self._processar_deslocamento()

        elif self.estado==self.ESTADO_MINIGAME:
            self._processar_minigame()

        elif self.estado!=self.ESTADO_OCIOSO:
            raise ValueError("Estado de agente desconhecido")

        #resolve dano inatividade
        self._resolver_dano_inatividade()

        #se terminou tarefa, inicia próximo ciclo, se tiver mais tarefas restantes
        if self.estado==self.ESTADO_OCIOSO and self.tarefas_restantes:
            self._iniciar_proximo_ciclo()

    def _processar_deslocamento(self):
        pass

    def _processar_minigame(self):
        pass

    def _concluir_minigame(self):
        pass

    def _resolver_dano_inatividade(self):
        pass

    def _obter_chance_compulsoria(self):

        if self.ansiedade<40:
            chance=0

        elif self.ansiedade<70:
            chance=1/3

        else:
            chance=2/3

        return random.random()<chance

    def _selecionar_tarefa_pendente(self):

        if self.ultima_tarefa_compulsoria:
            self.tipo_tarefa_pendente=self.TIPO_NORMAL

        elif self._obter_chance_compulsoria():
            self.tipo_tarefa_pendente=self.TIPO_COMPULSORIA

        else:
            self.tipo_tarefa_pendente=self.TIPO_NORMAL

        if self.tipo_tarefa_pendente==self.TIPO_COMPULSORIA:
            self.tarefa_pendente=random.choice(self.tarefas_compulsorias)

        else:
            self.tarefa_pendente=random.choice(self.tarefas_restantes)

    def _iniciar_tarefa(self, tarefa, tipo):

        self.minigame_atual=tarefa
        self.tipo_tarefa_atual=tipo

        mesmo_minigame=self.minigame_anterior==tarefa
        mesmo_comodo=self.comodo_atual==self.minigames[tarefa]["comodo"]

        tempo_deslocamento=self.agente.obter_tempo_deslocamento(mesmo_minigame,mesmo_comodo)

        contagens_deslocamento=round(tempo_deslocamento/self.DURACAO_CONTAGEM)
        self.contagem_chegada_prevista=self.contagem+contagens_deslocamento

        self.estado=self.ESTADO_DESLOCAMENTO

    def _verificar_resultado(self):

        if self.ansiedade>=100:
            self.resultado="derrota_ansiedade"

        elif not self.tarefas_restantes:
            self.resultado="vitoria"

        elif self.contagem>=self.CONTAGENS_MAXIMA:
            self.resultado="derrota_tempo"

        if self.resultado is not None:
            self.partida_encerrada=True

    def _coletar_dados(self):

        if (
            self.contagem%self.CONTAGENS_COLETA==0
            or self.partida_encerrada
        ):
            self._registrar_observacao()

    def _registrar_observacao(self):
        pass

    def _registrar_analise_final(self):
        pass