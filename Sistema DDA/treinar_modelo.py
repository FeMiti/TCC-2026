from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    brier_score_loss
)

ARQUIVO_CSV=Path(__file__).parent/"dados_ml.csv"
ARQUIVO_MODELO=Path(__file__).parent/"modelo_dda.joblib"

COLUNAS_X=[
    "tarefas_restantes",
    "tempo_decorrido",
    "ansiedade",
    "tarefas_concluidas_intervalo",
    "tempo_intervalo",
    "ansiedade_intervalo",
    "dificuldade"
]

ALVO="resultado"

CHAVES_PARTIDA=[
    "id_partida",
    "perfil",
    "dificuldade"
]

def main():

    #carrega dados
    df=pd.read_csv(ARQUIVO_CSV)

    #verifica colunas
    colunas_necessarias=COLUNAS_X+[ALVO]+CHAVES_PARTIDA

    colunas_ausentes=[
        coluna for coluna in colunas_necessarias
        if coluna not in df.columns
    ]

    if colunas_ausentes:
        raise ValueError(f"Colunas ausentes no .csv: {colunas_ausentes}")

    #verifica valores ausentes
    if df[colunas_necessarias].isna().any().any():
        raise ValueError("Existem valores ausentes nas colunas.")

    #preparar dados
    for coluna in COLUNAS_X:
        df[coluna]=pd.to_numeric(df[coluna],errors="raise")

    df["resultado"]=(
        df["resultado"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["perfil"]=(
        df["perfil"]
        .astype("string")
        .str.strip()
    )

    classes_esperadas={"vitoria","derrota"}

    if set(df["resultado"].unique())!=classes_esperadas:
        raise ValueError("O .csv deve conter classes de vitória ou derrota.")

    #veridicar consistencias dos resultados por partida
    resultados_por_partida=(
        df.groupby(CHAVES_PARTIDA)["resultado"].nunique()
    )

    if (resultados_por_partida>1).any():
        raise ValueError("Uma partida possui dois resultados diferentes.")

    #criar tabela com uma linha por partida
    partidas=df[
        CHAVES_PARTIDA+[ALVO]
    ].drop_duplicates()

    #split controlado por partida
    partidas_treino, partidas_teste=train_test_split(
        partidas,
        test_size=0.2,
        random_state=42,
        stratify=partidas["resultado"]
    )

    print("\nDistribuição do treinamento:")
    print(
        partidas_treino.groupby(
            ["perfil", "dificuldade", "resultado"]
        ).size()
    )

    print("\nDistribuição do teste:")
    print(
        partidas_teste.groupby(
            ["perfil", "dificuldade", "resultado"]
        ).size()
    )

    #recuperar observações por partida
    df_treino=df.merge(
        partidas_treino[CHAVES_PARTIDA],
        on=CHAVES_PARTIDA,
        how="inner",
        validate="many_to_one"
    )

    df_teste=df.merge(
        partidas_teste[CHAVES_PARTIDA],
        on=CHAVES_PARTIDA,
        how="inner",
        validate="many_to_one"
    )

    #separar X e y
    X_treino=df_treino[COLUNAS_X]
    y_treino=df_treino[ALVO]

    X_teste=df_teste[COLUNAS_X]
    y_teste=df_teste[ALVO]

    #criar e treinar RF
    modelo=RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1
    )

    modelo.fit(X_treino,y_treino)

    #fazer previsoes
    previsoes=modelo.predict(X_teste)

    print("\nAcurácia: ",accuracy_score(y_teste,previsoes))

    print("\nRelatório de classificação: ")
    print(
        classification_report(
            y_teste,
            previsoes,
            labels=["vitoria","derrota"],
            target_names=["Vitória","Derrota"],
            zero_division=0
        )
    )

    print("\nMatriz de confusão: ")
    matriz=confusion_matrix(
        y_teste,
        previsoes,
        labels=["vitoria","derrota"]
    )

    print(
        pd.DataFrame(
            matriz,
            index=["Real: vitória", "Real: derrota"],
            columns=["Previsto: vitória", "Previsto: derrota"]
        )
    )

    print("\nAcurácia balanceada: ",balanced_accuracy_score(y_teste,previsoes))

    #avaliar probabilidades
    probabilidades=modelo.predict_proba(X_teste)

    indice_vitoria=list(modelo.classes_).index("vitoria")

    probabilidade_vitoria=probabilidades[:,indice_vitoria]

    brier=brier_score_loss(
        (y_teste=="vitoria").astype(int),
        probabilidade_vitoria
    )

    print("\nBrier Score: ",brier)

    #salvar modelo
    joblib.dump(modelo,ARQUIVO_MODELO)

    print("Modelo salvo com sucesso!!!")

if __name__=="__main__":
    main()