import random

class Simulador:

    #constantes
    DURACAO_CONTAGEM=0.5
    CONTAGENS_COLETA=20

    #estados agente
    ESTADO_OCIOSO="ocioso"
    ESTADO_DESLOCAMENTO="deslocamento"
    ESTADO_MINIGAME="minigame"

    #tipo de tarefa
    TIPO_NORMAL="normal"
    TIPO_COMPULSORIA="compulsoria"
    TIPO_RELAXANTE="relaxante"

    #cura e dano
    CURA_RELAXANTE=25.0
    DANO_INATIVIDADE=10.0

    def __init__(self, agente, minigames, tarefas, tarefas_compulsorias, dificuldade, dda):

        #referencias a dados externos
        self.agente=agente
        self.minigames=minigames
        self.dda=dda

        #informações partida
        self.tarefas_restantes=list(tarefas)
        self.tarefas_compulsorias=list(tarefas_compulsorias)
        self.tarefas_concluidas=[]
        self.ansiedade=0

        #controle tempo
        self.contagem=0
        self.avancos_relogio=0
        self.avancos_sem_task=0
        self.contagens_avanco_relogio=15
        self.limite_avancos_sem_task=2
        self.intervalos_avancos_dano=2
        self.primeiro_dano_inatividade_aplicado=False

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

        #valores anteriores para primeiro ciclo
        self.ansiedade_anterior=self.ansiedade
        self.tarefas_concluidas_anterior=0
        self.avancos_relogio_anterior=0

        #dificuldade
        self.dificuldade=dificuldade

        #dda
        if self.dda is not None:
            self.dificuldade=1

        self.dda_ultima=False
        self.ultima_decisao=None

        #ajustes de dificuldade
        match self.dificuldade:
            case 0:
                self.cura_compulsoria=5
                self.modificador_dano_ansiedade=0
            case 1:
                self.cura_compulsoria=5
                self.modificador_dano_ansiedade=5
            case 2:
                self.cura_compulsoria=0
                self.modificador_dano_ansiedade=5

        self.contagens_maxima=self.contagens_avanco_relogio*48

        #valores para media
        self.soma_ansiedade=self.ansiedade
        self.quantidades_amostras=1
        self.soma_dificuldade=self.dificuldade
        self.minigames_dificeis=0

        #valores analise dda
        self.aumentou_dificuldade=0
        self.diminuiu_dificuldade=0
        self.manteve_dificuldade=0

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
            #4 - verifica vitória/derrota
            self._processar_estado_agente()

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

        if self.contagem%self.contagens_avanco_relogio==0:
            self.avancos_relogio+=1
            self.avancos_sem_task+=1

        if self.primeiro_dano_inatividade_aplicado:
            limite_atual=self.intervalos_avancos_dano

        else:
            limite_atual=self.limite_avancos_sem_task

        if self.avancos_sem_task>=limite_atual:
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

        #verifica resultado da partida
        self._verificar_resultado()

        #se terminou tarefa, inicia próximo ciclo, se tiver mais tarefas restantes e a partida não acabou
        if self.estado==self.ESTADO_OCIOSO and not self.partida_encerrada:
            self._iniciar_proximo_ciclo()

    def _processar_deslocamento(self):

        if self.contagem>=self.contagem_chegada_prevista:
            self.comodo_atual=self.minigames[self.minigame_atual]["comodo"]
            self._iniciar_minigame()

    def _iniciar_minigame(self):

        tempo_conclusao=self.agente.obter_tempo_conclusao(self.minigame_atual)

        contagens_conclusao=round(tempo_conclusao/self.DURACAO_CONTAGEM)
        self.contagem_termino_prevista=self.contagem+contagens_conclusao

        if self.tipo_tarefa_atual!=self.TIPO_RELAXANTE:
            if self.minigames[self.minigame_atual]["minigame_dificil"]:
                self.minigames_dificeis+=1

        self.estado=self.ESTADO_MINIGAME

    def _processar_minigame(self):

        if self.contagem>=self.contagem_termino_prevista:
            self._concluir_minigame()

    def _concluir_minigame(self):

        #erro dos minigames + dano
        if self.tipo_tarefa_atual==self.TIPO_RELAXANTE:
            dano_ansiedade=0

        else:
            distribuicao=self.agente.obter_distribuicao_erros(self.minigame_atual)

            numero_erros=random.choices(
                population=list(distribuicao.keys()),
                weights=list(distribuicao.values()),
                k=1
            )[0]

            dano_ansiedade=numero_erros*(self.minigames[self.minigame_atual]["dano_erro"]+self.modificador_dano_ansiedade)
        
        self.ansiedade+=dano_ansiedade

        #cura dos minigame
        if self.tipo_tarefa_atual==self.TIPO_COMPULSORIA or self.tipo_tarefa_atual==self.TIPO_RELAXANTE:

            if self.ansiedade<100:
                if self.tipo_tarefa_atual==self.TIPO_COMPULSORIA:
                    cura=self.cura_compulsoria

                elif self.tipo_tarefa_atual==self.TIPO_RELAXANTE:
                    cura=self.CURA_RELAXANTE

                self.ansiedade=max(0,self.ansiedade-cura)

        #controle das tasks
        if self.tipo_tarefa_atual==self.TIPO_COMPULSORIA:
            self.ultima_tarefa_compulsoria=True

        elif self.tipo_tarefa_atual==self.TIPO_NORMAL:

            self.ultima_tarefa_compulsoria=False

            self.tarefa_concluida_nessa_contagem=True

            self.tarefas_restantes.remove(self.minigame_atual)
            self.tarefas_concluidas.append(self.minigame_atual)

        #finalizar minigame
        self.minigame_anterior=self.minigame_atual

        if self.tipo_tarefa_atual!=self.TIPO_RELAXANTE:
            self.tarefa_pendente=None
            self.tipo_tarefa_pendente=None

        self.estado=self.ESTADO_OCIOSO

    def _resolver_dano_inatividade(self):

        if self.tarefa_concluida_nessa_contagem:

            self.avancos_sem_task=0
            self.primeiro_dano_inatividade_aplicado=False
            self.dano_inatividade_pendente=False

        elif self.dano_inatividade_pendente:

            self.ansiedade+=self.DANO_INATIVIDADE

            self.avancos_sem_task=0
            self.dano_inatividade_pendente=False
            self.primeiro_dano_inatividade_aplicado=True

    def _obter_chance_compulsoria(self):

        if self.ansiedade<40 and self.dificuldade<2:
            chance=0

        elif (self.ansiedade<70 and self.dificuldade<2) or (self.ansiedade<40 and self.dificuldade>=2):
            chance=1/3

        elif self.dificuldade<2 or (self.ansiedade<70 and self.dificuldade>=2):
            chance=2/3

        else:
            chance=1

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
            #if self.dificuldade<=0 and self.minigames[self.tarefa_pendente]["minigame_dificil"]:
            #    self.tarefa_pendente=random.choice(self.tarefas_compulsorias)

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

        elif self.contagem>=self.contagens_maxima:
            self.resultado="derrota_tempo"

        if self.resultado is not None:
            self.partida_encerrada=True

    def _coletar_dados(self):

        self.soma_ansiedade+=self.ansiedade
        self.soma_dificuldade+=self.dificuldade
        self.quantidades_amostras+=1

        if (self.contagem%self.CONTAGENS_COLETA==0):
            self._registrar_observacao()

    def _registrar_observacao(self):

        #valores
        total_tarefas_concluidas=len(self.tarefas_concluidas)

        #montagem observacao
        observacao={
            "id_observacao": len(self.observacoes)+1,

            "tarefas_restantes": len(self.tarefas_restantes),
            "tempo_decorrido": self.avancos_relogio,
            "ansiedade": self.ansiedade,

            "tarefas_concluidas_intervalo": total_tarefas_concluidas-self.tarefas_concluidas_anterior,
            "tempo_intervalo": self.avancos_relogio-self.avancos_relogio_anterior,
            "ansiedade_intervalo": self.ansiedade-self.ansiedade_anterior,

            "dificuldade": self.dificuldade
        }

        if self.dda is not None:
            #desempenho,decisao=self.dda.avaliar_1(observacao)
            #if decisao!=0:
            #    if self.dda_ultima:
            #        self.dda_ultima=False
            #    elif decisao==self.ultima_decisao:
            #        self._aplicar_mudanca_dda(decisao)
            decisao=self.dda.avaliar_c(observacao,self.dificuldade)
            self.dificuldade=decisao
            observacao["decisao_dda"]=decisao
            #observacao["desempenho"]=desempenho
            self.ultima_decisao=decisao

        #adiciona na lista
        self.observacoes.append(observacao)

        #atualiza valores
        self.tarefas_concluidas_anterior=total_tarefas_concluidas
        self.avancos_relogio_anterior=self.avancos_relogio
        self.ansiedade_anterior=self.ansiedade

    def _aplicar_mudanca_dda(self, decisao):

        dificuldade_anterior=self.dificuldade

        self.dificuldade+=decisao
        self.dificuldade=max(0,min(self.dificuldade,2))

        match self.dificuldade-dificuldade_anterior:
            case -1:
                self.diminuiu_dificuldade+=1
            case 0:
                self.manteve_dificuldade+=1
            case 1:
                self.aumentou_dificuldade+=1

        if self.dificuldade!=dificuldade_anterior:
            match self.dificuldade:
                case 0:
                    self.cura_compulsoria=5
                    self.modificador_dano_ansiedade=0
                case 1:
                    self.cura_compulsoria=5
                    self.modificador_dano_ansiedade=5
                case 2:
                    self.cura_compulsoria=0
                    self.modificador_dano_ansiedade=5


    def _registrar_analise_final(self):

        #determinar resultado para o ML
        if self.resultado=="vitoria":
            resultado="vitoria"
            motivo_derrota=None

        elif self.resultado=="derrota_ansiedade":
            resultado="derrota"
            motivo_derrota="ansiedade"

        elif self.resultado=="derrota_tempo":
            resultado="derrota"
            motivo_derrota="tempo"

        else:
            raise ValueError("Resultado da partida desconhecido.")

        #desempenho_medio=0

        #atualizar observacoes
        for observacao in self.observacoes:
            observacao["resultado"]=resultado
            #if self.dda is not None:
                #desempenho_medio+=observacao["desempenho"]

        #calc ansiedade media
        ansiedade_media=self.soma_ansiedade/self.quantidades_amostras
        dificuldade_media=self.soma_dificuldade/self.quantidades_amostras

        #if self.dda is not None:
            #desempenho_medio/=len(self.observacoes)

        #registrar analise final
        self.resumo_partida={
            "resultado": resultado,
            "motivo_derrota": motivo_derrota,
            "tempo_total": self.tempo_simulado,
            "avancos_totais": self.avancos_relogio,
            "tarefas_concluidas": len(self.tarefas_concluidas),
            "ansiedade_final": self.ansiedade,
            "ansiedade_media": ansiedade_media,
            "minigames_dificeis": self.minigames_dificeis,
            "dificuldade": self.dificuldade if self.dda is None else -1,
            "dificuldade_media": dificuldade_media,
            "aumentos_dificuldade": self.aumentou_dificuldade,
            "dificuldade_mantida": self.manteve_dificuldade,
            "diminuicoes_dificuldade": self.diminuiu_dificuldade,
            #"desempenho": desempenho_medio if self.dda is not None else 0
        }