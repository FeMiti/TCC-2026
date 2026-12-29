from pathlib import Path
import joblib
import pandas as pd
from .configuracoes import COLUNAS_X
import time

LIMIAR_SUPERIOR=0.75
LIMIAR_INFERIOR=0.50

META=0.65

class DDA:

    def __init__(self):

        #inicio=time.perf_counter()
        self.arquivo_modelo=Path(__file__).resolve().parent.parent / "modelo_dda9.joblib"

        self.modelo=joblib.load(self.arquivo_modelo)
        #fim=time.perf_counter()
        #print(f"Tempo de carregamento do modelo: {fim-inicio:.6} segundos\n\n")

    def avaliar_1(self,observacao):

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

    def avaliar_2(self, observacao):

        observacao_facil=observacao.copy()
        observacao_facil["dificuldade"]=0

        observacao_medio=observacao.copy()
        observacao_medio["dificuldade"]=1

        observacao_dificil=observacao.copy()
        observacao_dificil["dificuldade"]=2

        # Criamos as três observações
        x = pd.DataFrame(
            [observacao_facil, observacao_medio, observacao_dificil],
            columns=COLUNAS_X
        )

        # Fazemos uma única predição
        probabilidades = self.modelo.predict_proba(x)

        # Identificamos a coluna correspondente à vitória
        indice_vitoria = list(self.modelo.classes_).index("vitoria")

        indice_vitoria=list(self.modelo.classes_).index("vitoria")

        probabilidade_vitoria_f=probabilidades[0][indice_vitoria]
        probabilidade_vitoria_m=probabilidades[1][indice_vitoria]
        probabilidade_vitoria_d=probabilidades[2][indice_vitoria]

        diferencas=[abs(probabilidade_vitoria_f-META),abs(probabilidade_vitoria_m-META),abs(probabilidade_vitoria_d-META)]

        dificuldade_alvo=diferencas.index(min(diferencas))

        return dificuldade_alvo

    def avaliar_3(self, observacao):

        observacao_facil=observacao.copy()
        observacao_facil["dificuldade"]=0
        
        observacao_medio=observacao.copy()
        observacao_medio["dificuldade"]=1
        
        observacao_dificil=observacao.copy()
        observacao_dificil["dificuldade"]=2
        
                # Criamos as três observações
        x = pd.DataFrame(
            [observacao_facil, observacao_medio, observacao_dificil],
            columns=COLUNAS_X
        )
        
        # Fazemos uma única predição
        probabilidades = self.modelo.predict_proba(x)
        
        # Identificamos a coluna correspondente à vitória
        indice_vitoria = list(self.modelo.classes_).index("vitoria")
        
        indice_vitoria=list(self.modelo.classes_).index("vitoria")
        
        probabilidade_vitoria_f=probabilidades[0][indice_vitoria]
        probabilidade_vitoria_m=probabilidades[1][indice_vitoria]
        probabilidade_vitoria_d=probabilidades[2][indice_vitoria]

        soma=probabilidade_vitoria_f*0+probabilidade_vitoria_m*1+probabilidade_vitoria_d*2
        media=soma/(probabilidade_vitoria_f+probabilidade_vitoria_m+probabilidade_vitoria_d)

        return round(media)

    def avaliar_c(self, observacao, dificuldade):

        observacao_facil=observacao.copy()
        observacao_facil["dificuldade"]=0
        
        observacao_medio=observacao.copy()
        observacao_medio["dificuldade"]=1
        
        observacao_dificil=observacao.copy()
        observacao_dificil["dificuldade"]=2
        
                # Criamos as três observações
        x = pd.DataFrame(
            [observacao_facil, observacao_medio, observacao_dificil],
            columns=COLUNAS_X
        )
        
        # Fazemos uma única predição
        probabilidades = self.modelo.predict_proba(x)
        
        # Identificamos a coluna correspondente à vitória
        indice_vitoria = list(self.modelo.classes_).index("vitoria")
        
        indice_vitoria=list(self.modelo.classes_).index("vitoria")
        
        probabilidade_vitoria_f=probabilidades[0][indice_vitoria]
        probabilidade_vitoria_m=probabilidades[1][indice_vitoria]
        probabilidade_vitoria_d=probabilidades[2][indice_vitoria]

        probabilidade_vitoria=probabilidades[dificuldade][indice_vitoria]

        if probabilidade_vitoria>=LIMIAR_SUPERIOR:
            decisao=1

        elif probabilidade_vitoria<=LIMIAR_INFERIOR:
            decisao=-1

        else:
            decisao=0

        r1=min(2,max(0,dificuldade+decisao))

        diferencas=[abs(probabilidade_vitoria_f-META),abs(probabilidade_vitoria_m-META),abs(probabilidade_vitoria_d-META)]

        r2=diferencas.index(min(diferencas))        

        soma=probabilidade_vitoria_f*0+probabilidade_vitoria_m*1+probabilidade_vitoria_d*2
        media=soma/(probabilidade_vitoria_f+probabilidade_vitoria_m+probabilidade_vitoria_d)

        r3=round(media)

        r=(r1+r2+r3)/3

        return round(r)