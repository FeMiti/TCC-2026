from pathlib import Path
import pandas as pd
import joblib

from Simulações.configuracoes import COLUNAS_X, ALVO, CHAVES_PARTIDA

import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    brier_score_loss,
    log_loss,
    roc_auc_score,
    average_precision_score
)

from sklearn.calibration import calibration_curve

ARQUIVO_CSV=Path(__file__).parent/"dados_ml_dda9_5-50-75.csv"
ARQUIVO_MODELO=Path(__file__).parent/"modelo_dda9_5-50-75_aoquadrado.joblib"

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
        max_depth=18,
        min_samples_leaf=2,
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

    logloss=log_loss(
        (y_teste=="vitoria").astype(int),
        probabilidades,
        labels=[0,1]
    )

    print("\nLog loss: ",logloss)

    rocauc=roc_auc_score(
        (y_teste=="vitoria").astype(int),
        probabilidade_vitoria
    )

    print("\nROC-AUC: ",rocauc)

    avrprec=average_precision_score(
        (y_teste=="vitoria").astype(int),
        probabilidade_vitoria
    )

    print("\nPrecisão Média: ",avrprec)

    fracao_vitorias, prob_media=calibration_curve(
        (y_teste=="vitoria").astype(int),
        probabilidade_vitoria,
        n_bins=10,
        strategy="quantile"
    )

    #gráfico
    plt.figure(figsize=(8, 6))

    # Curva do nosso modelo
    plt.plot(
        prob_media,
        fracao_vitorias,
        marker="o",
        label="Random Forest"
    )

    # Linha de calibração perfeita
    plt.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        label="Calibração perfeita"
    )

    plt.xlabel("Probabilidade média prevista de vitória")
    plt.ylabel("Fração de vitórias observadas")

    plt.title("Curva de calibração")

    plt.xlim(0, 1)
    plt.ylim(0, 1)

    plt.grid(True)
    plt.legend()

    plt.tight_layout()
    plt.show()

    while True:
        salvar=input("Salvar modelo? 0 - Não / 1 - Sim: ")

        if salvar=='0':
            print("Okay.")
            break

        elif salvar=='1':
            #salvar modelo
            joblib.dump(modelo,ARQUIVO_MODELO)
            print("Modelo salvo com sucesso!!!")
            break

        else:
            print("Não responde a pergunta.")

if __name__=="__main__":
    main()