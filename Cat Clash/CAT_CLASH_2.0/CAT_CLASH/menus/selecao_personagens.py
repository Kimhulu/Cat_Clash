"""
menus/selecao_personagens.py — Peças reutilizáveis da seleção de gatos:
campo de nome (lógica) e desenho dos cartões de clã e de arena.
"""
import pygame

from classes.gato import desenhar_gato
from config import AMARELO, BRANCO, CINZA, COR_PAINEL, NOME_MAXIMO, PRETO, VERDE
from menus.interface import desenhar_texto

LARGURA_CARTAO = 210
ALTURA_CARTAO_CLA = 250
ESPACO = 20


class CampoNome:
    """Caixa de texto para o nome do gato (lógica, sem desenho)."""

    def __init__(self, maximo=NOME_MAXIMO):
        self.maximo = maximo
        self.texto = ""

    def tratar_evento(self, evento):
        if evento.type == pygame.TEXTINPUT:
            for caractere in evento.text:
                if len(self.texto) >= self.maximo or not caractere.isprintable():
                    continue
                if caractere == " " and not self.texto:
                    continue  # não começa com espaço
                self.texto += caractere
        elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_BACKSPACE:
            self.texto = self.texto[:-1]

    @property
    def nome(self):
        return self.texto.strip()

    @property
    def valido(self):
        """O nome é obrigatório: vazio (ou só espaços) não vale."""
        return bool(self.nome)


def _x_cartao(i, total, largura=LARGURA_CARTAO):
    total_largura = total * largura + (total - 1) * ESPACO
    return (960 - total_largura) // 2 + i * (largura + ESPACO)


def _desenhar_barra_atributo(tela, x, y, rotulo, valor, maximo, cor=VERDE):
    desenhar_texto(tela, rotulo, x, y - 2, 14, BRANCO, False, "esquerda")
    pygame.draw.rect(tela, PRETO, (x + 62, y, 110, 10), border_radius=4)
    pygame.draw.rect(tela, cor, (x + 62, y, int(110 * min(1.0, valor / maximo)), 10), border_radius=4)


def desenhar_cartoes_clas(tela, clas, indice, cor_destaque, y=108):
    """Desenha os cartões dos clãs; o escolhido recebe uma borda colorida."""
    for i, cla in enumerate(clas):
        x = _x_cartao(i, len(clas))
        cartao = pygame.Rect(x, y, LARGURA_CARTAO, ALTURA_CARTAO_CLA)
        pygame.draw.rect(tela, COR_PAINEL, cartao, border_radius=10)
        if i == indice:
            pygame.draw.rect(tela, cor_destaque, cartao, 4, border_radius=10)

        gato = pygame.Rect(x + 40, y + 55, 76, 48)
        desenhar_gato(tela, gato, 1, cla)
        desenhar_texto(tela, cla["nome"], x + LARGURA_CARTAO // 2, y + 125, 18, BRANCO, True)
        _desenhar_barra_atributo(tela, x + 14, y + 165, "Vida", cla["vida"], 130)
        _desenhar_barra_atributo(tela, x + 14, y + 190, "Veloc.", cla["velocidade"], 8)
        _desenhar_barra_atributo(tela, x + 14, y + 215, "Força", cla["forca"], 1.3)


def desenhar_cartoes_arenas(tela, arenas, indice, cor_destaque, y=120):
    for i, arena in enumerate(arenas):
        x = _x_cartao(i, len(arenas))
        cartao = pygame.Rect(x, y, LARGURA_CARTAO, 150)
        pygame.draw.rect(tela, arena["ceu"], (x, y, LARGURA_CARTAO, 105), border_top_left_radius=10, border_top_right_radius=10)
        pygame.draw.rect(tela, arena["chao"], (x, y + 105, LARGURA_CARTAO, 45), border_bottom_left_radius=10, border_bottom_right_radius=10)
        pygame.draw.circle(tela, arena["astro"], (x + 160, y + 30), 16)
        pygame.draw.circle(tela, arena["arbusto"], (x + 50, y + 105), 24)
        pygame.draw.circle(tela, arena["arbusto"], (x + 120, y + 110), 20)
        if i == indice:
            pygame.draw.rect(tela, cor_destaque, cartao, 4, border_radius=10)
        desenhar_texto(tela, arena["nome"], x + LARGURA_CARTAO // 2, y + 160, 17, BRANCO, True)


def desenhar_campo_nome(tela, campo, y, cor, agora):
    caixa = pygame.Rect(0, 0, 380, 46)
    caixa.centerx = 480
    caixa.y = y
    pygame.draw.rect(tela, PRETO, caixa, border_radius=8)
    pygame.draw.rect(tela, cor, caixa, 3, border_radius=8)
    cursor = "|" if (agora // 500) % 2 == 0 else ""
    if campo.texto:
        desenhar_texto(tela, campo.texto + cursor, caixa.centerx, y + 8, 26, BRANCO, True)
    else:
        desenhar_texto(tela, "Digite o nome do gato" + cursor, caixa.centerx, y + 11, 20, CINZA)
