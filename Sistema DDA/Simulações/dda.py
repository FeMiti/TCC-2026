from pathlib import Path
import joblib
import pandas as pd
from .configuracoes import COLUNAS_X
import time

LIMIAR_SUPERIOR=0.75
LIMIAR_INFERIOR=0.50

class DDA:

    def __init__(self):

        #inicio=time.perf_counter()
        self.arquivo_modelo=Path(__file__).resolve().parent.parent / "modelo_dda9.joblib"

        self.modelo=joblib.load(self.arquivo_modelo)
        #fim=time.perf_counter()
        #print(f"Tempo de carregamento do modelo: {fim-inicio:.6} segundos\n\n")

    def avaliar(self,observacao):

        #inicio_t=time.perf_counter()

        #inicio=time.perf_counter()
        x=pd.DataFrame([observacao],columns=COLUNAS_X)
        #fim=time.perf_counter()
        #print(f"Tempo da criação do df: {fim-inicio:.6} segundos")

        for coluna in COLUNAS_X:
            x[coluna]=pd.to_numeric(x[coluna],errors="raise")

        #inicio=time.perf_counter()
        probabilidades=self.modelo.predict_proba(x)
        #fim=time.perf_counter()
        #print(f"Tempo do predict: {fim-inicio:.6}")

        indice_vitoria=list(self.modelo.classes_).index("vitoria")

        probabilidade_vitoria=probabilidades[0][indice_vitoria]

        #fim_t=time.perf_counter()
        #print(f"Tempo total da avaliacao: {fim_t-inicio_t:.6} segundos\n")

        if probabilidade_vitoria>=LIMIAR_SUPERIOR:
            return probabilidade_vitoria,1

        elif probabilidade_vitoria<=LIMIAR_INFERIOR:
            return probabilidade_vitoria,-1

        else:
            return probabilidade_vitoria,0