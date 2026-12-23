# config.py - valores que o jogo inteiro usa (tamanho da janela, cores, teclas...)
import os
import pygame

# pasta onde o jogo está (para achar os arquivos mesmo rodando de outro lugar)
PASTA = os.path.dirname(os.path.abspath(__file__))

TITULO = "CAT CLASH - THE CLANS WILL FIGHT"
LARGURA = 960
ALTURA = 540
FPS = 60

# física
CHAO = 465
GRAVIDADE = 0.8
FORCA_PULO = -15

# combate (os valores ainda vão ser ajustados com testes)
REDUCAO_DEFESA = 0.25    # defendendo, o dano cai para 25%
ATRITO_EMPURRAO = 0.8    # o empurrão diminui a cada quadro
ENERGIA_MAXIMA = 100
ENERGIA_AO_LEVAR_DANO = 5
NOME_MAXIMO = 12

# Os tempos são em QUADROS (o jogo roda a 60 quadros por segundo).
# Cada golpe tem 3 fases: preparacao (ainda não acerta), ativo (acerta) e recuperacao.
ATAQUES = {
    "morder": {
        "preparacao": 5, "ativo": 7, "recuperacao": 14,
        "dano": 8, "alcance": 44, "altura": 32, "y": 8,
        "empurrao": 6, "atordoamento": 17, "energia": 8,
    },
    "bater": {   # bater por cima
        "preparacao": 17, "ativo": 8, "recuperacao": 29,
        "dano": 14, "alcance": 62, "altura": 66, "y": -18,
        "empurrao": 12, "atordoamento": 27, "energia": 8,
    },
}

# cores
COR_FUNDO = (31, 42, 39)
COR_PAINEL = (45, 58, 54)
BRANCO = (245, 241, 222)
PRETO = (25, 25, 25)
CINZA = (130, 134, 128)
AMARELO = (245, 204, 75)
AZUL = (90, 165, 230)
VERMELHO = (190, 75, 75)
VERDE = (75, 175, 95)
COR_FLASH = (255, 255, 255)

# teclas de cada jogador (nenhuma se repete)
CONTROLES_P1 = {
    "esquerda": pygame.K_a,
    "direita": pygame.K_d,
    "saltar": pygame.K_w,
    "defender": pygame.K_s,
    "morder": pygame.K_f,
    "bater": pygame.K_g,
}
CONTROLES_P2 = {
    "esquerda": pygame.K_LEFT,
    "direita": pygame.K_RIGHT,
    "saltar": pygame.K_UP,
    "defender": pygame.K_DOWN,
    "morder": pygame.K_COMMA,
    "bater": pygame.K_PERIOD,
}

# arenas (por enquanto só mudam as cores do cenário)
ARENAS = [
    {"nome": "Pântano da Névoa", "descricao": "Terreno úmido sob um céu cinzento.",
     "ceu": (120, 140, 150), "chao": (60, 82, 72), "arbusto": (48, 84, 70), "astro": (205, 210, 214)},
    {"nome": "Planalto da Tempestade", "descricao": "Rochedos e planícies abertas, com o céu carregado.",
     "ceu": (88, 98, 118), "chao": (96, 92, 88), "arbusto": (74, 78, 80), "astro": (190, 196, 210)},
    {"nome": "Clareira do Sol", "descricao": "Campo aberto e iluminado, sob um céu limpo.",
     "ceu": (113, 163, 190), "chao": (92, 128, 66), "arbusto": (70, 118, 70), "astro": (240, 220, 140)},
    {"nome": "Floresta da Sombra", "descricao": "Mata densa e escura, com pouquíssima luz.",
     "ceu": (38, 48, 56), "chao": (40, 56, 46), "arbusto": (28, 44, 40), "astro": (150, 170, 160)},
]
