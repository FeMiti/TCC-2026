import random

class Agente:

    def __init__(self, nome, perfil):
        self.nome=nome
        self.perfil=perfil

    def obter_parametros_minigame(self, nome_minigame):
        return self.perfil[nome_minigame]

    def obter_tempo_medio(self, nome_minigame):
        parametros=self.obter_parametros_minigame(nome_minigame)
        return parametros["tempo_medio"]

    def obter_distribuicao_erros(self, nome_minigame):
        parametros=self.obter_parametros_minigame(nome_minigame)
        return parametros["erros"]

    def obter_chance_relaxar_base(self, ansiedade):

        intervalos=self.perfil["Chance de Relaxar"]

        for(minimo,maximo), chance in intervalos.items():

            if minimo <= ansiedade <= maximo:
                return chance

        raise ValueError("Ansiedade fora dos intervalos definidos.")

    def obter_modificador_relaxamento(self, minigame_dificil):

        modificadores=self.perfil.get("Modificadores",{})

        if(minigame_dificil):
            return modificadores.get("minigame_dificil",0.0)

        return 0.0

    def obter_chance_relaxar(self, ansiedade, minigame_dificil):

        chance_base=self.obter_chance_relaxar_base(ansiedade)

        modificador=self.obter_modificador_relaxamento(minigame_dificil)

        chance_final=chance_base+modificador

        return min(1.0,max(0.0,chance_final))

    def obter_tempo_deslocamento(self,mesmo_minigame,mesmo_comodo):

        variacao=random.choice([-0.5,0,0.5])

        if mesmo_minigame:
            tempo_movimento=self.perfil["Tempo Movimento"]["mesma_task"]

        elif mesmo_comodo:
            tempo_movimento=self.perfil["Tempo Movimento"]["mesmo_comodo"]

        else:
            tempo_movimento=self.perfil["Tempo Movimento"]["comodos_diferente"]

        return tempo_movimento+variacao

    def obter_tempo_conclusao(self, minigame):

        variacao=random.choice([-0.5,0,0.5])

        tempo_conclusao=self.perfil[minigame]["tempo_medio"]

        return tempo_conclusao+variacao