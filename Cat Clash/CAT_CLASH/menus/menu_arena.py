# menus/menu_arena.py - escolha de clã, nome e arena dos dois jogadores
import sys
import pygame
from classes.gato import desenhar_gato
from config import (AMARELO, AZUL, BRANCO, CINZA, COR_FUNDO, COR_PAINEL, FPS, LARGURA,
                    NOME_MAXIMO, PRETO, VERDE, VERMELHO, ARENAS)
from menus.interface import escrever


def barra_atributo(tela, x, y, nome, valor, maximo):
    escrever(tela, nome, x, y - 2, 14, BRANCO, False, "esquerda")
    pygame.draw.rect(tela, PRETO, (x + 62, y, 110, 10), border_radius=4)
    largura = int(110 * min(1, valor / maximo))
    pygame.draw.rect(tela, VERDE, (x + 62, y, largura, 10), border_radius=4)


def desenhar_cartoes_clas(tela, clas, escolhido, cor):
    for i in range(len(clas)):
        cla = clas[i]
        x = 30 + i * 230
        y = 108
        cartao = pygame.Rect(x, y, 210, 250)
        pygame.draw.rect(tela, COR_PAINEL, cartao, border_radius=10)
        if i == escolhido:
            pygame.draw.rect(tela, cor, cartao, 4, border_radius=10)
        desenhar_gato(tela, pygame.Rect(x + 40, y + 55, 76, 48), 1, cla)
        escrever(tela, cla["nome"], x + 105, y + 125, 18, BRANCO, True)
        barra_atributo(tela, x + 14, y + 165, "Vida", cla["vida"], 130)
        barra_atributo(tela, x + 14, y + 190, "Veloc.", cla["velocidade"], 8)
        barra_atributo(tela, x + 14, y + 215, "Força", cla["forca"], 1.3)


def sair_do_jogo():
    pygame.quit()
    sys.exit()


def escolher_cla(tela, clas, numero, dados, resumo):
    # devolve "avancar" ou "voltar"
    relogio = pygame.time.Clock()
    if numero == 1:
        cor = AMARELO
    else:
        cor = AZUL
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                    dados["cla"] = (dados["cla"] - 1) % len(clas)
                elif evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                    dados["cla"] = (dados["cla"] + 1) % len(clas)
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    return "avancar"
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"

        tela.fill(COR_FUNDO)
        escrever(tela, "JOGADOR " + str(numero) + ": ESCOLHA O CLÃ", LARGURA // 2, 20, 30, cor, True)
        escrever(tela, "SETAS ou A/D escolhem  |  ENTER confirma  |  ESC volta", LARGURA // 2, 60, 16)
        escrever(tela, resumo, LARGURA // 2, 82, 15, AMARELO)
        desenhar_cartoes_clas(tela, clas, dados["cla"], cor)
        cla = clas[dados["cla"]]
        escrever(tela, "Habilidade de Arena: " + cla["habilidade"]["nome"] + "  (em desenvolvimento)",
                 LARGURA // 2, 370, 18, AMARELO, True)
        escrever(tela, cla["descricao"], LARGURA // 2, 400, 16)
        escrever(tela, cla["habilidade"]["descricao"], LARGURA // 2, 426, 15, CINZA)
        pygame.display.flip()
        relogio.tick(FPS)


def digitar_nome(tela, clas, numero, dados, resumo):
    # o jogador digita o nome do gato (obrigatório). Devolve "avancar" ou "voltar"
    relogio = pygame.time.Clock()
    if numero == 1:
        cor = AMARELO
    else:
        cor = AZUL
    mensagem = ""
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.TEXTINPUT:
                # TEXTINPUT é o texto digitado (funciona bem com acentos)
                for letra in evento.text:
                    nome_vazio = dados["nome"] == ""
                    if len(dados["nome"]) < NOME_MAXIMO and letra.isprintable() and not (nome_vazio and letra == " "):
                        dados["nome"] = dados["nome"] + letra
                mensagem = ""
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_BACKSPACE:
                    dados["nome"] = dados["nome"][:-1]
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    if dados["nome"].strip() == "":
                        mensagem = "O nome é obrigatório: digite um nome para o seu gato."
                    else:
                        dados["nome"] = dados["nome"].strip()
                        return "avancar"
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"

        tela.fill(COR_FUNDO)
        escrever(tela, "JOGADOR " + str(numero) + ": NOME DO GATO", LARGURA // 2, 20, 30, cor, True)
        escrever(tela, "Digite o nome (até 12 letras)  |  ENTER confirma  |  ESC volta", LARGURA // 2, 60, 16)
        escrever(tela, resumo, LARGURA // 2, 82, 15, AMARELO)
        desenhar_cartoes_clas(tela, clas, dados["cla"], cor)

        caixa = pygame.Rect(290, 400, 380, 46)
        pygame.draw.rect(tela, PRETO, caixa, border_radius=8)
        pygame.draw.rect(tela, cor, caixa, 3, border_radius=8)
        if dados["nome"] == "":
            escrever(tela, "Digite o nome do gato", 480, 411, 20, CINZA)
        else:
            escrever(tela, dados["nome"], 480, 408, 26, BRANCO, True)
        escrever(tela, clas[dados["cla"]]["nome"] + ": dê um nome ao seu gato", LARGURA // 2, 372, 18)
        escrever(tela, mensagem, LARGURA // 2, 458, 16, VERMELHO)
        pygame.display.flip()
        relogio.tick(FPS)


def escolher_arena(tela, estado):
    # estado["arena"] guarda o número da arena escolhida
    relogio = pygame.time.Clock()
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                    estado["arena"] = (estado["arena"] - 1) % len(ARENAS)
                elif evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                    estado["arena"] = (estado["arena"] + 1) % len(ARENAS)
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    return "avancar"
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"

        tela.fill(COR_FUNDO)
        escrever(tela, "ESCOLHA A ARENA", LARGURA // 2, 20, 30, AMARELO, True)
        escrever(tela, "SETAS ou A/D escolhem  |  ENTER confirma  |  ESC volta", LARGURA // 2, 60, 16)
        for i in range(len(ARENAS)):
            arena = ARENAS[i]
            x = 30 + i * 230
            y = 120
            pygame.draw.rect(tela, arena["ceu"], (x, y, 210, 105))
            pygame.draw.rect(tela, arena["chao"], (x, y + 105, 210, 45))
            pygame.draw.circle(tela, arena["astro"], (x + 160, y + 30), 16)
            pygame.draw.circle(tela, arena["arbusto"], (x + 50, y + 105), 24)
            pygame.draw.circle(tela, arena["arbusto"], (x + 120, y + 110), 20)
            if i == estado["arena"]:
                pygame.draw.rect(tela, AMARELO, (x, y, 210, 150), 4)
            escrever(tela, arena["nome"], x + 105, y + 160, 17, BRANCO, True)
        escrever(tela, ARENAS[estado["arena"]]["descricao"], LARGURA // 2, 330, 18)
        pygame.display.flip()
        relogio.tick(FPS)


def confirmar(tela, clas, j1, j2, estado):
    relogio = pygame.time.Clock()
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    return "avancar"
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"

        tela.fill(COR_FUNDO)
        escrever(tela, "TUDO PRONTO?", LARGURA // 2, 20, 30, AMARELO, True)
        escrever(tela, "ENTER começa a luta  |  ESC volta", LARGURA // 2, 60, 16)
        escrever(tela, "Jogador 1: " + j1["nome"] + " (" + clas[j1["cla"]]["nome"] + ")", LARGURA // 2, 140, 28, AMARELO, True)
        escrever(tela, "VS", LARGURA // 2, 200, 36, BRANCO, True)
        escrever(tela, "Jogador 2: " + j2["nome"] + " (" + clas[j2["cla"]]["nome"] + ")", LARGURA // 2, 265, 28, AZUL, True)
        escrever(tela, "Arena: " + ARENAS[estado["arena"]]["nome"], LARGURA // 2, 350, 22, AMARELO)
        pygame.display.flip()
        relogio.tick(FPS)


def tela_selecao_arena(tela, clas):
    # Passa pelos passos de um em um. ESC volta um passo.
    # Devolve os dados da partida, ou None se o jogador voltou ao menu principal.
    j1 = {"cla": 0, "nome": ""}
    j2 = {"cla": 1, "nome": ""}
    estado = {"arena": 0}
    passo = 0
    while passo < 6:
        if passo == 0:
            resultado = escolher_cla(tela, clas, 1, j1, "")
        elif passo == 1:
            resultado = digitar_nome(tela, clas, 1, j1, "")
        elif passo == 2:
            resultado = escolher_cla(tela, clas, 2, j2, "Jogador 1: " + j1["nome"] + " (" + clas[j1["cla"]]["nome"] + ")")
        elif passo == 3:
            resultado = digitar_nome(tela, clas, 2, j2, "Jogador 1: " + j1["nome"] + " (" + clas[j1["cla"]]["nome"] + ")")
        elif passo == 4:
            resultado = escolher_arena(tela, estado)
        else:
            resultado = confirmar(tela, clas, j1, j2, estado)

        if resultado == "avancar":
            passo += 1
        else:
            passo -= 1
        if passo < 0:
            return None

    return {
        "jogador1": {"cla": clas[j1["cla"]], "nome": j1["nome"]},
        "jogador2": {"cla": clas[j2["cla"]], "nome": j2["nome"]},
        "arena": ARENAS[estado["arena"]],
    }
