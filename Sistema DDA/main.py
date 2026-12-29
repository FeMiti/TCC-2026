import pandas as pd
import random
import time

from Agentes.perfis import perfis
from Minigames.minigames import minigames
from Minigames.tarefas import tarefas, tarefas_compulsorias
from Agentes.agente import Agente
from Simulações.simulador import Simulador
from Simulações.dda import DDA

PARTIDAS_POR_PERFIL=300

SEED_SIMULACAO=42

random.seed(SEED_SIMULACAO)

dados_ml=[]
dados_analise=[]

id_partida=0
dda=DDA()

inicio=time.perf_counter()

for nome_perfil in ["Cauteloso","Apressado","Experiente","Novato"]:

    print(f"Iniciando a simulação do perfil {nome_perfil}.\n")

    dados_perfil=perfis[nome_perfil]

    for dificuldade in [1]:

        print(f"Iniciando simulação do perfil {nome_perfil} na dificuldade {dificuldade}.\n")

        for i in range(PARTIDAS_POR_PERFIL):

            id_partida+=1

            agente=Agente(nome_perfil,dados_perfil)

            simulador=Simulador(
                agente,
                minigames,
                tarefas,
                tarefas_compulsorias,
                dificuldade,
                dda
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

fim=time.perf_counter()

print(f"Tempo: {fim-inicio:.6} segundos")

df_ml.to_csv("dados_ml_dda9_C1.csv",index=False,encoding="utf-8-sig")
df_analise.to_csv("analise_partidas_dda9_C1.csv", index=False, encoding="utf-8-sig")