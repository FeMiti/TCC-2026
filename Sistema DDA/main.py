from Agentes.perfis import perfis
from Agentes.agente import Agente

agente = Agente("Agente A",perfis["Experiente"])

print(agente.nome)

print(agente.obter_tempo_medio("Lavar Louca"))

print(agente.obter_distribuicao_erros("Ordenar Livros"))

print(agente.obter_chance_relaxar(40,True))