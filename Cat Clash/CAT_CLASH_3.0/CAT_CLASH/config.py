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
# Os ataques (tempos, dano, alcance...) estão em classes/ataque.py.
# Valores PROVISÓRIOS: o equilíbrio será testado e ajustado depois.
MULTIPLICADOR_DEFESA = 0.25          # defendendo, o dano cai para 25%
FATOR_KNOCKBACK_DEFESA = 0.5         # defendendo, o empurrão cai pela metade
ATRITO_KNOCKBACK = 0.8               # o empurrão perde 20% da velocidade por quadro
INVULNERABILIDADE_POS_ATORDOAMENTO = 250   # ms sem poder ser atingido após o atordoamento
DURACAO_EFEITO_DANO = 150            # ms que o gato pisca em branco ao ser atingido

# ------------------------------------------------------------------ Energia
ENERGIA_MAXIMA = 100
ENERGIA_AO_LEVAR_DANO = 5            # quem leva dano ganha energia (dá chance a quem perde)
FATOR_ENERGIA_GOLPE_DEFENDIDO = 0.5  # golpe defendido rende metade da energia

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
# "habilidade", "ultimate" e "esquiva" já têm teclas definidas, mas só passam
# a funcionar nas sub-etapas 5B, 5D e 5E.
CONTROLOS_P1 = {
    "esquerda": pygame.K_a,
    "direita": pygame.K_d,
    "saltar": pygame.K_w,
    "defesa": pygame.K_s,
    "morder": pygame.K_f,
    "bater": pygame.K_g,
    "habilidade": pygame.K_h,
    "ultimate": pygame.K_r,
    "esquiva": pygame.K_q,
}
CONTROLOS_P2 = {
    "esquerda": pygame.K_LEFT,
    "direita": pygame.K_RIGHT,
    "saltar": pygame.K_UP,
    "defesa": pygame.K_DOWN,
    "morder": pygame.K_COMMA,
    "bater": pygame.K_PERIOD,
    "habilidade": pygame.K_SLASH,
    "ultimate": pygame.K_RSHIFT,
    "esquiva": pygame.K_RCTRL,
}
