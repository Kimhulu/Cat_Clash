# modos/modo_arena.py - a luta entre os dois jogadores
import sys
import pygame
from classes.gato import Gato
from config import (ALTURA, AMARELO, AZUL, BRANCO, CONTROLES_P1, CONTROLES_P2, FPS, LARGURA)
from menus.interface import (desenhar_barras, desenhar_cenario, escrever, escurecer,
                             mostrar_menu)
from sistemas.combate import separar_gatos, verificar_golpes


def criar_gatos(dados1, dados2):
    gato1 = Gato(150, dados1["cla"], dados1["nome"], 1, CONTROLES_P1)
    gato2 = Gato(LARGURA - 150 - 76, dados2["cla"], dados2["nome"], 2, CONTROLES_P2)
    return gato1, gato2


def jogar_arena(tela, dados1, dados2, arena):
    # Devolve a próxima tela: "menu" ou "arena" (escolher outros gatos).
    relogio = pygame.time.Clock()
    gato1, gato2 = criar_gatos(dados1, dados2)
    terminou = False
    vencedor = None

    while True:
        # ---------- eventos (teclas apertadas uma vez) ----------
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if terminou:
                    if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                        gato1, gato2 = criar_gatos(dados1, dados2)   # revanche
                        terminou = False
                    elif evento.key == pygame.K_ESCAPE:
                        return "menu"
                elif evento.key == pygame.K_ESCAPE:
                    # pausa: o jogo fica parado dentro do menu, então os tempos também param
                    fundo = tela.copy()
                    opcoes = [("Continuar", True), ("Reiniciar partida", True),
                              ("Escolher outros gatos", True), ("Menu principal", True)]
                    escolha = mostrar_menu(tela, "PAUSADO", "", opcoes, fundo)
                    if escolha == 1:
                        gato1, gato2 = criar_gatos(dados1, dados2)
                    elif escolha == 2:
                        return "arena"
                    elif escolha == 3:
                        return "menu"
                else:
                    for gato in (gato1, gato2):
                        if evento.key == gato.teclas["morder"]:
                            gato.comecar_golpe("morder")
                        elif evento.key == gato.teclas["bater"]:
                            gato.comecar_golpe("bater")

        # ---------- lógica ----------
        if not terminou:
            teclas = pygame.key.get_pressed()
            gato1.atualizar(teclas)
            gato2.atualizar(teclas)
            gato1.olhar_para(gato2)
            gato2.olhar_para(gato1)
            verificar_golpes(gato1, gato2)
            separar_gatos(gato1, gato2)

            if gato1.vida <= 0 or gato2.vida <= 0:
                terminou = True
                if gato1.vida > 0:
                    vencedor = gato1
                elif gato2.vida > 0:
                    vencedor = gato2
                else:
                    vencedor = None   # empate

        # ---------- desenho ----------
        desenhar_cenario(tela, arena)
        gato1.desenhar(tela)
        gato2.desenhar(tela)
        for gato in (gato1, gato2):
            if gato.numero == 1:
                cor = AMARELO
            else:
                cor = AZUL
            escrever(tela, "P" + str(gato.numero) + " " + gato.nome, gato.rect.centerx, gato.rect.y - 54, 16, cor, True)
        desenhar_barras(tela, gato1, gato2, arena)
        escrever(tela, "ESC pausa | P1: A/D/W mover, S defender, F morder, G bater | P2: setas mover/defender, ',' morder, '.' bater",
                 LARGURA // 2, ALTURA - 24, 14)

        if terminou:
            escurecer(tela, 185)
            if vencedor is None:
                escrever(tela, "Empate!", LARGURA // 2, 200, 42, AMARELO, True)
            else:
                escrever(tela, vencedor.nome + " venceu!", LARGURA // 2, 200, 42, AMARELO, True)
            escrever(tela, "ENTER: revanche  |  ESC: menu principal", LARGURA // 2, 270, 22, BRANCO)

        pygame.display.flip()
        relogio.tick(FPS)
