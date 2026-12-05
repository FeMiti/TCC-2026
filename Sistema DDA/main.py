import pandas as pd
import random

from Agentes.perfis import perfis
from Minigames.minigames import minigames
from Minigames.tarefas import tarefas, tarefas_compulsorias
from Agentes.agente import Agente
from Simulações.simulador import Simulador

PARTIDAS_POR_PERFIL=1000

SEED_SIMULACAO=42

random.seed(SEED_SIMULACAO)

dados_ml=[]
dados_analise=[]

id_partida=0

for nome_perfil in ["Cauteloso","Apressado","Experiente","Novato"]:

    dados_perfil=perfis[nome_perfil]

    for dificuldade in range(3):

        for i in range(PARTIDAS_POR_PERFIL):

            id_partida+=1

            agente=Agente(nome_perfil,dados_perfil)

            simulador=Simulador(
                agente,
                minigames,
                tarefas,
                tarefas_compulsorias,
                dificuldade
            )

            observacoes, resumo=simulador.executar()

            for observacao in observacoes:
                observacao["id_partida"]=id_partida
                observacao["perfil"]=nome_perfil

            resumo["id_partida"]=id_partida
            resumo["perfil"]=nome_perfil

            dados_ml.extend(observacoes)
            dados_analise.append(resumo)

df_ml=pd.DataFrame(dados_ml)
df_analise=pd.DataFrame(dados_analise)

df_ml.to_csv("dados_ml.csv",index=False,encoding="utf-8-sig")
df_analise.to_csv("analise_partidas.csv", index=False, encoding="utf-8-sig")