"""
menus/interface.py — Funções de desenho reutilizadas por várias telas.

Aqui só se DESENHA. Nenhuma regra do jogo mora neste arquivo.
"""
import pygame

from config import (
    ALTURA, AMARELO, BRANCO, CHAO_Y, COR_P1, COR_P2, ENERGIA_MAXIMA, LARGURA, PRETO, VERDE,
    VERMELHO,
)
from sistemas.recursos import carregar_fonte


def desenhar_texto(tela, texto, x, y, tamanho=20, cor=BRANCO, negrito=False, alinhamento="centro"):
    """Desenha texto. alinhamento: 'centro', 'esquerda' ou 'direita' (em relação a x)."""
    imagem = carregar_fonte(tamanho, negrito).render(texto, True, cor)
    if alinhamento == "centro":
        x -= imagem.get_width() // 2
    elif alinhamento == "direita":
        x -= imagem.get_width()
    tela.blit(imagem, (x, y))
    return imagem.get_height()


def quebrar_texto(texto, fonte, largura_maxima):
    """Divide um texto em linhas que cabem em 'largura_maxima' pixels."""
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = f"{atual} {palavra}".strip()
        if not atual or fonte.size(teste)[0] <= largura_maxima:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def desenhar_paragrafo(tela, texto, x, y, largura_maxima, tamanho=16, cor=BRANCO, espaco=4):
    """Desenha um texto com quebra de linha, centralizado em x. Devolve o y final."""
    fonte = carregar_fonte(tamanho)
    for linha in quebrar_texto(texto, fonte, largura_maxima):
        altura = desenhar_texto(tela, linha, x, y, tamanho, cor)
        y += altura + espaco
    return y


def desenhar_escurecer(tela, opacidade=175):
    """Cobre a tela com uma camada preta translúcida (pausa, mensagens)."""
    camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    camada.fill((0, 0, 0, opacidade))
    tela.blit(camada, (0, 0))


def desenhar_mensagem(tela, titulo, subtitulo):
    desenhar_escurecer(tela, 185)
    desenhar_texto(tela, titulo, LARGURA // 2, 200, 42, AMARELO, True)
    desenhar_texto(tela, subtitulo, LARGURA // 2, 270, 22)


# ----------------------------------------------------------------- Arena
def desenhar_cenario(tela, arena):
    """Cenário PROVISÓRIO (formas simples), com as cores da arena escolhida."""
    tela.fill(arena["ceu"])
    pygame.draw.circle(tela, arena["astro"], (800, 90), 42)
    pygame.draw.rect(tela, arena["chao"], (0, CHAO_Y, LARGURA, ALTURA - CHAO_Y))
    for x in range(30, LARGURA, 145):
        pygame.draw.circle(tela, arena["arbusto"], (x, CHAO_Y - 18), 38)
        pygame.draw.circle(tela, arena["arbusto"], (x + 35, CHAO_Y - 8), 30)


def desenhar_barra(tela, x, y, gato, cor_barra, cor_titulo):
    pygame.draw.rect(tela, PRETO, (x, y, 300, 22), border_radius=5)
    largura = int(300 * max(0, gato.vida) / gato.vida_maxima)
    pygame.draw.rect(tela, cor_barra, (x, y, largura, 22), border_radius=5)
    desenhar_texto(tela, f"P{gato.numero}  {gato.nome}", x, y - 24, 18, cor_titulo, True, "esquerda")
    desenhar_texto(tela, f"{int(gato.vida)}/{int(gato.vida_maxima)}", x + 300, y - 22, 16, BRANCO, False, "direita")
    desenhar_texto(tela, gato.cla["nome"], x, y + 25, 15, BRANCO, False, "esquerda")
    # Barra de energia (carrega ao acertar e ao apanhar; servirá ao ultimate).
    pygame.draw.rect(tela, PRETO, (x, y + 48, 300, 10), border_radius=4)
    cheia = gato.energia >= ENERGIA_MAXIMA
    largura_energia = int(300 * gato.energia / ENERGIA_MAXIMA)
    pygame.draw.rect(tela, BRANCO if cheia else AMARELO, (x, y + 48, largura_energia, 10), border_radius=4)
    desenhar_texto(tela, "ENERGIA", x + 300, y + 60, 12, BRANCO, False, "direita")


def desenhar_hud(tela, partida, arena):
    desenhar_barra(tela, 25, 42, partida.jogador1, VERDE, COR_P1)
    desenhar_barra(tela, LARGURA - 325, 42, partida.jogador2, VERMELHO, COR_P2)
    desenhar_texto(tela, "ARENA", LARGURA // 2, 12, 16)
    desenhar_texto(tela, arena["nome"], LARGURA // 2, 32, 15, AMARELO)
    ajuda = "ESC pausa | P1: A/D/W mover, S defender, F morder, G bater | P2: setas mover/defender, ',' morder, '.' bater"
    desenhar_texto(tela, ajuda, LARGURA // 2, ALTURA - 24, 14)
