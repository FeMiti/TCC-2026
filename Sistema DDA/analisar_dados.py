import pandas as pd
from pathlib import Path

ARQUIVO = Path(__file__).parent/"analise_partidas.csv"

ORDEM_PERFIS=[
    "Cauteloso",
    "Apressado",
    "Experiente",
    "Novato"
]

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

    #separar vitorias e derrotas
    vitorias=df[df["resultado"]=="vitoria"]
    derrotas=df[df["resultado"]=="derrota"]

    #vitorias e derrotas por perfil
    contagem=pd.crosstab(
        df["perfil"],
        df["resultado"]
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

    total_partidas=len(df)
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

    tempo_medio=df.pivot_table(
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
    ansiedade_media=df.pivot_table(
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

if __name__=="__main__":
    main()