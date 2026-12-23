# menus/menu_principal.py - menu principal e tela de controles
import sys
import pygame
from config import AMARELO, AZUL, BRANCO, COR_FUNDO, FPS, LARGURA, CONTROLES_P1, CONTROLES_P2
from menus.interface import escrever, mostrar_menu


def menu_principal(tela):
    # devolve o nome da próxima tela
    opcoes = [
        ("Modo Arena", True),
        ("Controles", True),
        ("Configurações  (em breve)", False),
        ("Sair", True),
    ]
    escolha = mostrar_menu(tela, "CAT CLASH", "THE CLANS WILL FIGHT", opcoes)
    if escolha == 0:
        return "arena"
    if escolha == 1:
        return "controles"
    if escolha == 3:
        return "sair"
    return "menu"    # ESC no menu principal não faz nada


def nome_da_tecla(tecla):
    nome = pygame.key.name(tecla).upper()
    if nome == "LEFT":
        return "SETA ESQ."
    if nome == "RIGHT":
        return "SETA DIR."
    if nome == "UP":
        return "SETA CIMA"
    if nome == "DOWN":
        return "SETA BAIXO"
    return nome


def tela_controles(tela):
    relogio = pygame.time.Clock()
    acoes = [
        ("esquerda", "Mover para a esquerda"),
        ("direita", "Mover para a direita"),
        ("saltar", "Saltar"),
        ("defender", "Defender (segure, parado no chão)"),
        ("morder", "Morder"),
        ("bater", "Bater por cima"),
    ]
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
                    return "menu"

        tela.fill(COR_FUNDO)
        escrever(tela, "CONTROLES", LARGURA // 2, 30, 40, BRANCO, True)
        escrever(tela, "Jogador 1", 560, 110, 24, AMARELO, True, "direita")
        escrever(tela, "Jogador 2", 850, 110, 24, AZUL, True, "direita")
        for i in range(len(acoes)):
            chave, texto = acoes[i]
            y = 160 + i * 42
            escrever(tela, texto, 70, y, 22, BRANCO, False, "esquerda")
            escrever(tela, nome_da_tecla(CONTROLES_P1[chave]), 560, y, 22, BRANCO, False, "direita")
            escrever(tela, nome_da_tecla(CONTROLES_P2[chave]), 850, y, 22, BRANCO, False, "direita")
        escrever(tela, "Menus: setas ou W/S navegam | ENTER confirma | ESC volta", LARGURA // 2, 430, 18, AMARELO)
        escrever(tela, "Na luta: ESC pausa o jogo", LARGURA // 2, 458, 18, AMARELO)
        escrever(tela, "ESC ou ENTER para voltar", LARGURA // 2, 500, 16)
        pygame.display.flip()
        relogio.tick(FPS)
