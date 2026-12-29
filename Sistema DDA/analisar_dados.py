import pandas as pd
from pathlib import Path
import sys

ARQUIVO = Path(__file__).parent/"analise_partidas_dda9_4-50-70.csv"

ORDEM_PERFIS=[
    "Cauteloso",
    "Apressado",
    "Experiente",
    "Novato"
]

NOMES_DIFICULDADES={
    -1: "DDA",
    0: "FÁCIL",
    1: "NORMAL",
    2: "DIFÍCIL"
}

def main():

    print("\n"+"="*55)
    print("ANÁLISE DE DADOS DO SIMULADOR")
    print("="*55)

    #carregar dados
    df=pd.read_csv(ARQUIVO,encoding="utf-8-sig")

    #normalizacao de textos
    df["perfil"]=df["perfil"].str.strip()
    df["resultado"]=df["resultado"].str.strip().str.lower()

    #tratar motivos de derrota ausentes
    df["motivo_derrota"]=(
        df["motivo_derrota"]
        .fillna("nao informado")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    #garantir que numeros sejam numeros
    df["tempo_total"]=pd.to_numeric(
        df["tempo_total"], errors="coerce"
    )

    df["ansiedade_media"]=pd.to_numeric(
        df["ansiedade_media"], errors="coerce"
    )

    #converter dificuldade
    df["dificuldade"]=pd.to_numeric(
        df["dificuldade"], errors="coerce"
    )

    if df["dificuldade"].isna().any():
        raise ValueError("Existem partidas sem dificuldade.")

    df["dificuldade"]=df["dificuldade"].astype(int)

    if not df["dificuldade"].isin([-1, 0, 1, 2]).all():
        raise ValueError("Foi encontrada uma dificuldade desconhecida.")

    #identificar perfis existentes
    perfis_existentes=list(df["perfil"].unique())

    perfis=[
        p for p in ORDEM_PERFIS
        if p in perfis_existentes
    ]

    #incluir perfis adicionais, se existirem
    perfis+=[
        p for p in perfis_existentes
        if p not in perfis 
    ]

    #analise geral
    analisar_grupo(df,perfis,"TODAS AS DIFICULDADES")

    #analise por dificuldade
    for dificuldade in [-1,0,1,2]:

        df_dificuldade=df[
            df["dificuldade"]==dificuldade
        ]

        titulo=(
            f"DIFICULDADE {dificuldade} - "
            f"{NOMES_DIFICULDADES[dificuldade]}"
        )

        if df_dificuldade.empty:
            print(f"\n{titulo}: nenhuma partida registrada.")

        else:
            analisar_grupo(df_dificuldade,perfis,titulo)

def analisar_grupo(df_grupo,perfis,titulo):

    print("\n" + "=" * 55)
    print(titulo)
    print("=" * 55)

    #separar vitorias e derrotas
    vitorias=df_grupo[df_grupo["resultado"]=="vitoria"]
    derrotas=df_grupo[df_grupo["resultado"]=="derrota"]

    #vitorias e derrotas por perfil
    contagem=pd.crosstab(
        df_grupo["perfil"],
        df_grupo["resultado"]
    )

    contagem=contagem.reindex(
        index=perfis,
        columns=["vitoria","derrota"],
        fill_value=0
    )

    contagem["total"]=contagem.sum(axis=1)

    print("\n"+"="*55)
    print("VITÓRIAS E DERROTAS POR PERFIL")
    print("="*55)

    print(contagem.to_string())

    #motivos derrota por perfil

    print("\n"+"="*55)
    print("MOTIVOS DE DERROTA POR PERFIL")
    print("="*55)

    if not derrotas.empty:

        motivos=pd.crosstab(
            derrotas["perfil"],
            derrotas["motivo_derrota"]
        )

        motivos=motivos.reindex(
            index=perfis,
            fill_value=0
        )

        motivos["total"]=motivos.sum(axis=1)

        print(motivos.to_string())

    else:
        print("Nenhuma derrota registrada.")

    #stats gerais
    print("\n"+"="*55)
    print("ESTATÍSTICAS GERAIS")
    print("="*55)

    total_partidas=len(df_grupo)
    total_vitorias=len(vitorias)
    total_derrotas=len(derrotas)

    print(f"Total de partidas: {total_partidas}")
    print(f"Total de vitorias: {total_vitorias}")
    print(f"Total de derrotas: {total_derrotas}")

    print("\nMotivos das derrotas:")

    if not derrotas.empty:
        print(
            derrotas["motivo_derrota"]
            .value_counts()
            .to_string()
        )
    else:
        print("Nenhuma derrota registrada.")

    #tempo medio perfil e result

    tempo_medio=df_grupo.pivot_table(
        index="perfil",
        columns="resultado",
        values="tempo_total",
        aggfunc="mean"
    )

    tempo_medio=tempo_medio.reindex(
        index=perfis,
        columns=["vitoria","derrota"]
    )

    print("\n" + "=" * 55)
    print("TEMPO MÉDIO POR PERFIL")
    print("=" * 55)

    print(tempo_medio.to_string(
        float_format=lambda x: f"{x:.2f}",
        na_rep="-"
    ))

    #ansiedade media perfil e result
    ansiedade_media=df_grupo.pivot_table(
        index="perfil",
        columns="resultado",
        values="ansiedade_media",
        aggfunc="mean"
    )

    ansiedade_media=ansiedade_media.reindex(
        index=perfis,
        columns=["vitoria","derrota"]
    )

    print("\n" + "=" * 55)
    print("ANSIEDADE MÉDIA POR PERFIL")
    print("=" * 55)

    print(ansiedade_media.to_string(
        float_format=lambda x: f"{x:.2f}",
        na_rep="-"
    ))
    # Comportamento do DDA
    #variaveis_dda = [
        #"aumentos_dificuldade",
        #"dificuldade_mantida",
        #"diminuicoes_dificuldade",
        #"dificuldade_media"
        #"desempenho"
    #]

    #comportamento_dda = df_grupo.pivot_table(
       #index="perfil",
        #columns="resultado",
        #values=variaveis_dda,
        #aggfunc="mean"
    #)

    #comportamento_dda = comportamento_dda.reindex(
        #index=perfis
    #)

    #comportamento_dda = comportamento_dda.reindex(
        #columns=pd.MultiIndex.from_product([
            #variaveis_dda,
            #["vitoria", "derrota"]
        #])
    #)

    #print("\n" + "=" * 55)
    #print("COMPORTAMENTO DO DDA POR PERFIL")
    #print("=" * 55)

    #print(comportamento_dda.to_string(
    #    float_format=lambda x: f"{x:.2f}",
    #    na_rep="-"
    #))

if __name__=="__main__":
    main()