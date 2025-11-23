import pygame
import heapq
import networkx as nx
from collections import deque

# --- CONFIGURAÇÃO CRÍTICA PARA SALVAR IMAGEM ---
import matplotlib
# 'Agg' é um backend não-interativo ideal para salvar arquivos (PNG, JPG, etc)
# Isso resolve o erro "UserWarning" e não precisa do Tkinter.
matplotlib.use('Agg') 
import matplotlib.pyplot as plt 

# --- CONSTANTES ---
TAMANHO_TELA = 600
TAMANHO_BLOCO = 20
VELOCIDADE_PADRAO = 20 # Um pouco mais rápido para ver o resultado logo
PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
VERDE = (0, 255, 0)
VERMELHO = (255, 0, 0)
AZUL = (0, 0, 255) 
ROXO = (128, 0, 128) 

# --- CONFIGURAÇÃO DOS OBSTÁCULOS ---
OBSTACLES = set()
grade_max = TAMANHO_TELA

# 1. Parede Vertical Central (com passagem)
for y in range(80, 520, TAMANHO_BLOCO):
    if not (280 <= y <= 320): 
        OBSTACLES.add((280, y))
        
# 2. Parede Horizontal Superior
for x in range(100, 480, TAMANHO_BLOCO):
    OBSTACLES.add((x, 100))

# 3. Obstáculos Isolados
OBSTACLES.add((140, 400))
OBSTACLES.add((160, 400))
OBSTACLES.add((140, 420))

# 4. Obstáculos na Parte Inferior Esquerda (O "L")
for x in range(20, 180, TAMANHO_BLOCO):
    OBSTACLES.add((x, 480)) # Horizontal
for y in range(420, 480, TAMANHO_BLOCO):
    OBSTACLES.add((180, y)) # Vertical

# --- INICIALIZAÇÃO PYGAME ---
pygame.init()
tela = pygame.display.set_mode((TAMANHO_TELA, TAMANHO_TELA))
pygame.display.set_caption("Snake A* - Salvando Resultado em PNG")
relogio = pygame.time.Clock()

# --- ALGORITMO A* ---

def distancia_manhattan(ponto_a, ponto_b):
    return abs(ponto_a[0] - ponto_b[0]) + abs(ponto_a[1] - ponto_b[1])

def a_star_busca(inicio, objetivo, obstaculos_fixos, grade_max):
    fronteira = [] 
    heapq.heappush(fronteira, (0 + distancia_manhattan(inicio, objetivo), inicio))
    
    g_score = {inicio: 0} 
    veio_de = {inicio: None} 

    while fronteira:
        f_score_atual, atual = heapq.heappop(fronteira)
        
        if atual == objetivo:
            caminho = []
            while atual is not None:
                caminho.append(atual)
                atual = veio_de.get(atual)
            return caminho[::-1] 

        movimentos = [(0, TAMANHO_BLOCO), (0, -TAMANHO_BLOCO), (TAMANHO_BLOCO, 0), (-TAMANHO_BLOCO, 0)]

        for dx, dy in movimentos:
            vizinho = (atual[0] + dx, atual[1] + dy)
            vizinho_x, vizinho_y = vizinho

            x_limite = 0 <= vizinho_x < grade_max
            y_limite = 0 <= vizinho_y < grade_max
            nao_e_obstaculo = vizinho not in obstaculos_fixos

            if x_limite and y_limite and nao_e_obstaculo:
                tentative_g_score = g_score[atual] + 1 
                
                if vizinho not in g_score or tentative_g_score < g_score[vizinho]:
                    veio_de[vizinho] = atual
                    g_score[vizinho] = tentative_g_score
                    h_score = distancia_manhattan(vizinho, objetivo)
                    f_score = tentative_g_score + h_score
                    heapq.heappush(fronteira, (f_score, vizinho))
    return None

# --- FUNÇÃO PARA GERAR E SALVAR O GRAFO (PNG) ---

def salvar_grafo_png(caminho, grade_max, obstaculos, inicio, objetivo):
    print("Gerando imagem do grafo... Aguarde.")
    
    # Cria o grafo grid
    G = nx.grid_2d_graph(grade_max // TAMANHO_BLOCO, grade_max // TAMANHO_BLOCO)
    
    def to_node(coord):
        return (coord[0] // TAMANHO_BLOCO, coord[1] // TAMANHO_BLOCO)

    path_nodes = [to_node(p) for p in caminho]
    obstacle_nodes = [to_node(o) for o in obstaculos]
    start_node = to_node(inicio)
    end_node = to_node(objetivo)
    
    pos = dict(zip(G.nodes(), G.nodes()))
    node_colors = ['#E0E0E0'] * len(G.nodes()) # Cinza claro
    node_size = 50
    
    # Colore Obstáculos
    for i, node in enumerate(G.nodes()):
        if node in obstacle_nodes:
            node_colors[i] = '#4B0082' # Indigo/Roxo Escuro
            
    # Arestas do Caminho
    path_edges = []
    for i in range(len(path_nodes) - 1):
        path_edges.append((path_nodes[i], path_nodes[i+1]))
        
    plt.figure(figsize=(12, 12))
    
    # 1. Desenha os nós (Fundo e Obstáculos)
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_size, alpha=0.6, label=None)
    
    # 2. Desenha o Caminho (Linha Azul)
    nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='blue', width=3, alpha=0.8)
    
    # 3. Desenha os Nós do Caminho (Pequenos pontos azuis para ver os passos)
    nx.draw_networkx_nodes(G, pos, nodelist=path_nodes, node_color='blue', node_size=20, alpha=0.5)

    # 4. Destaca Início (Verde) e Fim (Vermelho)
    nx.draw_networkx_nodes(G, pos, nodelist=[start_node], node_color='green', node_size=200, label='Início')
    nx.draw_networkx_nodes(G, pos, nodelist=[end_node], node_color='red', node_size=200, label='Objetivo')

    plt.title("Rota Calculada pelo Algoritmo A*", fontsize=20)
    plt.legend(loc='upper right')
    plt.axis('off')
    
    # --- SALVAR O ARQUIVO ---
    nome_arquivo = "snake_caminho_grafo.png"
    plt.savefig(nome_arquivo, dpi=300, bbox_inches='tight')
    plt.close() # Libera a memória
    print(f"\n✅ SUCESSO! O gráfico foi salvo como '{nome_arquivo}' na pasta do projeto.")

# --- CLASSE COBRA ---
class Cobra:
    def __init__(self, inicio):
        self.corpo = [inicio]

    def mover(self, proximo_passo):
        self.corpo.insert(0, proximo_passo)
        self.corpo.pop() 

    def desenhar(self, tela):
        # Desenha cabeça
        pygame.draw.rect(tela, AZUL, (self.corpo[0][0], self.corpo[0][1], TAMANHO_BLOCO, TAMANHO_BLOCO))

    def get_cabeca(self):
        return self.corpo[0]

# --- LOOP PRINCIPAL ---

def loop_jogo():
    INICIO = (TAMANHO_BLOCO * 2, TAMANHO_BLOCO * 2) 
    OBJETIVO = (TAMANHO_BLOCO * 27, TAMANHO_BLOCO * 27) 
    
    cobra = Cobra(INICIO)
    fim_jogo = False
    sucesso = False
    
    # 1. Calcular Caminho
    print("Calculando rota com A*...")
    caminho_completo = a_star_busca(cobra.get_cabeca(), OBJETIVO, OBSTACLES, grade_max)
    
    if not caminho_completo:
        print("❌ Impossível chegar ao destino! Caminho bloqueado.")
        pygame.quit()
        return None

    print(f"Rota encontrada! {len(caminho_completo)} passos.")
    caminho_ia = deque(caminho_completo[1:])

    # 2. Executar Simulação Visual
    while not fim_jogo:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                fim_jogo = True
                
        if caminho_ia:
            proximo = caminho_ia.popleft()
            cobra.mover(proximo)
            
            if cobra.get_cabeca() == OBJETIVO:
                print("Objetivo alcançado na simulação.")
                sucesso = True
                fim_jogo = True
        else:
            # Caminho acabou
            fim_jogo = True

        tela.fill(PRETO)
        
        # Desenha elementos
        for obs in OBSTACLES:
            pygame.draw.rect(tela, ROXO, (obs[0], obs[1], TAMANHO_BLOCO, TAMANHO_BLOCO))
        pygame.draw.rect(tela, VERMELHO, (OBJETIVO[0], OBJETIVO[1], TAMANHO_BLOCO, TAMANHO_BLOCO))
        cobra.desenhar(tela)
        
        pygame.display.update()
        relogio.tick(VELOCIDADE_PADRAO)

    pygame.quit()
    
    # Retorna dados para o gráfico apenas se houve sucesso ou caminho calculado
    if caminho_completo:
        return caminho_completo, INICIO, OBJETIVO
    return None

# --- EXECUÇÃO ---
if __name__ == "__main__":
    resultado = loop_jogo()
    
    if resultado:
        caminho, inicio, fim = resultado
        # Gera o PNG agora, sem tentar abrir janela
        salvar_grafo_png(caminho, grade_max, OBSTACLES, inicio, fim)