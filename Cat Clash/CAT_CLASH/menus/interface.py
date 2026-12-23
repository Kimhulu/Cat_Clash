# menus/interface.py - funções de desenho e o menu de opções usados em várias telas
import sys
import pygame
from config import (ALTURA, AMARELO, AZUL, BRANCO, CHAO, CINZA, COR_FUNDO, ENERGIA_MAXIMA,
                    FPS, LARGURA, PRETO, VERDE, VERMELHO)

fontes = {}   # guarda as fontes já criadas (criar fonte toda hora deixa o jogo lento)


def pegar_fonte(tamanho, negrito=False):
    chave = (tamanho, negrito)
    if chave not in fontes:
        fontes[chave] = pygame.font.SysFont("arial", tamanho, bold=negrito)
    return fontes[chave]


def escrever(tela, texto, x, y, tamanho=20, cor=BRANCO, negrito=False, alinhar="centro"):
    # alinhar: "centro", "esquerda" ou "direita" (em relação ao x)
    imagem = pegar_fonte(tamanho, negrito).render(texto, True, cor)
    if alinhar == "centro":
        x = x - imagem.get_width() // 2
    elif alinhar == "direita":
        x = x - imagem.get_width()
    tela.blit(imagem, (x, y))


def escurecer(tela, transparencia=175):
    camada = pygame.Surface((LARGURA, ALTURA))
    camada.fill((0, 0, 0))
    camada.set_alpha(transparencia)
    tela.blit(camada, (0, 0))


def desenhar_cenario(tela, arena):
    tela.fill(arena["ceu"])
    pygame.draw.circle(tela, arena["astro"], (800, 90), 42)
    pygame.draw.rect(tela, arena["chao"], (0, CHAO, LARGURA, ALTURA - CHAO))
    for x in range(30, LARGURA, 145):
        pygame.draw.circle(tela, arena["arbusto"], (x, CHAO - 18), 38)
        pygame.draw.circle(tela, arena["arbusto"], (x + 35, CHAO - 8), 30)


def desenhar_barras(tela, gato1, gato2, arena):
    # barra de vida e de energia de cada jogador
    for gato, x in ((gato1, 25), (gato2, LARGURA - 325)):
        if gato.numero == 1:
            cor_nome = AMARELO
            cor_vida = VERDE
        else:
            cor_nome = AZUL
            cor_vida = VERMELHO
        pygame.draw.rect(tela, PRETO, (x, 42, 300, 22), border_radius=5)
        largura = int(300 * gato.vida / gato.vida_max)
        pygame.draw.rect(tela, cor_vida, (x, 42, largura, 22), border_radius=5)
        escrever(tela, "P" + str(gato.numero) + "  " + gato.nome, x, 18, 18, cor_nome, True, "esquerda")
        escrever(tela, str(gato.vida) + "/" + str(gato.vida_max), x + 300, 20, 16, BRANCO, False, "direita")
        escrever(tela, gato.cla["nome"], x, 67, 15, BRANCO, False, "esquerda")

        pygame.draw.rect(tela, PRETO, (x, 90, 300, 10), border_radius=4)
        if gato.energia >= ENERGIA_MAXIMA:
            cor_energia = BRANCO
        else:
            cor_energia = AMARELO
        pygame.draw.rect(tela, cor_energia, (x, 90, int(300 * gato.energia / ENERGIA_MAXIMA), 10), border_radius=4)
        escrever(tela, "ENERGIA", x + 300, 102, 12, BRANCO, False, "direita")

    escrever(tela, "ARENA", LARGURA // 2, 12, 16)
    escrever(tela, arena["nome"], LARGURA // 2, 32, 15, AMARELO)


def proxima_opcao(opcoes, indice, passo):
    # anda para cima/baixo pulando as opções que estão desativadas
    while True:
        indice = (indice + passo) % len(opcoes)
        if opcoes[indice][1]:
            return indice


def mostrar_menu(tela, titulo, subtitulo, opcoes, fundo=None, aviso=""):
    # opcoes = lista de (texto, ativa). Devolve o número da opção escolhida,
    # ou None se o jogador apertar ESC.
    relogio = pygame.time.Clock()
    indice = 0
    if not opcoes[0][1]:
        indice = proxima_opcao(opcoes, 0, 1)

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP or evento.key == pygame.K_w:
                    indice = proxima_opcao(opcoes, indice, -1)
                elif evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                    indice = proxima_opcao(opcoes, indice, 1)
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    return indice
                elif evento.key == pygame.K_ESCAPE:
                    return None

        if fundo is None:
            tela.fill(COR_FUNDO)
        else:
            tela.blit(fundo, (0, 0))
            escurecer(tela)
        escrever(tela, titulo, LARGURA // 2, 70, 56, BRANCO, True)
        escrever(tela, subtitulo, LARGURA // 2, 140, 20, AMARELO)
        escrever(tela, aviso, LARGURA // 2, 175, 17, CINZA)
        for i in range(len(opcoes)):
            texto, ativa = opcoes[i]
            if not ativa:
                cor = CINZA
            elif i == indice:
                cor = AMARELO
                texto = "> " + texto + " <"
            else:
                cor = BRANCO
            escrever(tela, texto, LARGURA // 2, 225 + i * 56, 32, cor, True)

        pygame.display.flip()
        relogio.tick(FPS)
