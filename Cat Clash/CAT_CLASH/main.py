# main.py - começa o jogo. Execute com:  python main.py
import json
import os
import sys
import pygame

from config import ALTURA, LARGURA, PASTA, TITULO
from menus.menu_principal import menu_principal, tela_controles
from menus.menu_arena import tela_selecao_arena
from modos.modo_arena import jogar_arena

pygame.init()
pygame.key.start_text_input()   # permite digitar o nome do gato
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption(TITULO)

# lê os 4 clãs do arquivo dados/personagens.json
try:
    caminho = os.path.join(PASTA, "dados", "personagens.json")
    with open(caminho, encoding="utf-8") as arquivo:
        clas = json.load(arquivo)["clas"]
except (FileNotFoundError, json.JSONDecodeError, KeyError) as erro:
    print("ERRO: não consegui ler dados/personagens.json:", erro)
    sys.exit()

# Cada tela é uma função que devolve o nome da próxima tela.
tela_atual = "menu"
partida = None
while tela_atual != "sair":
    if tela_atual == "menu":
        tela_atual = menu_principal(tela)
    elif tela_atual == "controles":
        tela_atual = tela_controles(tela)
    elif tela_atual == "arena":
        partida = tela_selecao_arena(tela, clas)
        if partida is None:
            tela_atual = "menu"
        else:
            tela_atual = "luta"
    elif tela_atual == "luta":
        tela_atual = jogar_arena(tela, partida["jogador1"], partida["jogador2"], partida["arena"])

pygame.quit()
