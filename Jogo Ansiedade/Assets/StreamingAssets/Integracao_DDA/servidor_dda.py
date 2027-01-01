import json
import sys
from pathlib import Path

import joblib
import pandas as pd

#carregar modelo ao iniciar
caminho_modelo=Path(__file__).resolve().parent/"modelo_dda9.joblib"
modelo=joblib.load(caminho_modelo)

caracteristicas = [
    "tarefas_restantes",
    "tempo_decorrido",
    "ansiedade",
    "tarefas_concluidas_intervalo",
    "tempo_intervalo",
    "ansiedade_intervalo",
    "dificuldade"
]

print("Servidor DDA iniciado.", file=sys.stderr)
print(json.dumps({"status": "ready"}), flush=True)

#continua aguardando
for linha in sys.stdin:

    try:
        #converte json em dicionario
        dados=json.loads(linha)

        #organiza em df
        entrada=pd.DataFrame(
            [[dados[nome] for nome in caracteristicas]],
            columns=caracteristicas
        )

        #executa predicao
        probabilidade=modelo.predict_proba(entrada)[0]

        resultado={
            str(classe): float(probabilidade)
            for classe, probabilidade in zip(
                modelo.classes_,
                probabilidade
            )
        }

        #devolve resultado
        resposta={
            "probabilidade_derrota": resultado["derrota"],
            "probabilidade_vitoria": resultado["vitoria"],
            "erro": ""
        }

    except Exception as erro:
        resposta={
            "erro": str(erro)
        }

    #envia resposta json
    print(json.dumps(resposta),flush=True)