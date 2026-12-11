"""
config.py — Configurações globais do CAT CLASH.

Tudo o que é "número mágico" (tamanho da janela, gravidade, dano, controles...)
fica aqui. Assim, para ajustar o jogo, você muda um único lugar.

Este arquivo só importa o pygame (para os códigos das teclas) e não importa
nenhum outro arquivo do projeto, o que evita importações circulares.
"""
from pathlib import Path

import pygame

# ---------------------------------------------------------------- Caminhos
# Path(__file__) é o caminho deste arquivo; assim o jogo encontra as pastas
# mesmo que você execute o main.py a partir de outro diretório.
PASTA_RAIZ = Path(__file__).resolve().parent
PASTA_ASSETS = PASTA_RAIZ / "assets"
PASTA_DADOS = PASTA_RAIZ / "dados"

# ----------------------------------------------------------------- Janela
TITULO = "CAT CLASH - THE CLANS WILL FIGHT"
SUBTITULO = "THE CLANS WILL FIGHT"
LARGURA, ALTURA, FPS = 960, 540, 60

# ------------------------------------------------------------------ Física
CHAO_Y = 465          # posição vertical do chão (em pixels)
GRAVIDADE = 0.8
FORCA_SALTO = -15     # negativo = para cima

# -------------------------------------------------------------------- Gato
GATO_LARGURA = 76
GATO_ALTURA = 48
POSICAO_INICIAL_P1 = 150
POSICAO_INICIAL_P2 = LARGURA - 150 - GATO_LARGURA

# ------------------------------------------------------------------ Combate
# Valores PROVISÓRIOS: o equilíbrio será testado e ajustado na Etapa 5.
TEMPO_ATAQUE = 550            # milissegundos entre dois ataques
DANO_ATAQUE = 12
ALCANCE_ATAQUE = 48           # alcance da pata, em pixels
MULTIPLICADOR_DEFESA = 0.25   # defendendo, o dano cai para 25%
DURACAO_EFEITO_ATAQUE = 150   # ms que o "golpe" aparece na tela
DURACAO_EFEITO_DANO = 150     # ms que o gato pisca ao ser atingido

# ------------------------------------------------------------------- Nomes
NOME_MAXIMO = 12

# ------------------------------------------------------------------- Cores
COR_FUNDO = (31, 42, 39)
BRANCO = (245, 241, 222)
PRETO = (25, 25, 25)
CINZA = (130, 134, 128)
AMARELO = (245, 204, 75)
AZUL = (90, 165, 230)
VERMELHO = (190, 75, 75)
VERDE = (75, 175, 95)
COR_PAINEL = (45, 58, 54)
COR_FLASH = (255, 255, 255)
COR_P1 = AMARELO
COR_P2 = AZUL

# ---------------------------------------------------------------- Controles
# Cada jogador usa teclas diferentes, sem nenhuma em comum.
# O Jogador 2 NÃO usa o teclado numérico (notebooks quase nunca têm).
CONTROLOS_P1 = {
    "esquerda": pygame.K_a,
    "direita": pygame.K_d,
    "saltar": pygame.K_w,
    "ataque": pygame.K_f,
    "defesa": pygame.K_g,
}
CONTROLOS_P2 = {
    "esquerda": pygame.K_LEFT,
    "direita": pygame.K_RIGHT,
    "saltar": pygame.K_UP,
    "ataque": pygame.K_l,
    "defesa": pygame.K_k,
}
