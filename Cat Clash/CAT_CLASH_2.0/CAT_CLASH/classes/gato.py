"""
classes/gato.py — O gato: dados, física e desenho PROVISÓRIO.

O desenho aqui usa formas simples do Pygame (placeholder). Quando existir
arte definitiva, só a função desenhar_gato() precisa ser substituída.

O nome ('nome') é digitado pelo jogador e é independente do clã ('cla').
"""
import pygame

from classes.ataque import criar_hitbox
from config import (
    BRANCO, CHAO_Y, COR_FLASH, COR_P1, COR_P2, DURACAO_EFEITO_ATAQUE,
    DURACAO_EFEITO_DANO, FORCA_SALTO, GATO_ALTURA, GATO_LARGURA, GRAVIDADE, PRETO,
)
from sistemas.recursos import carregar_fonte

_NUNCA = -10**9  # "ainda não aconteceu"


def desenhar_gato(tela, rect, direcao, cla, brilho=False):
    """
    Desenha o gato (placeholder). 'direcao' é 1 (olhando para a direita) ou
    -1 (esquerda). 'brilho' pinta o gato de branco (efeito de dano).
    Também é usada pela tela de seleção, para não duplicar código.
    """
    cor = COR_FLASH if brilho else cla["cor"]
    cor_sec = COR_FLASH if brilho else cla["cor_secundaria"]

    # Cauda: sai das costas (lado oposto ao da cabeça).
    costas = rect.left if direcao > 0 else rect.right
    inicio = (costas + 8 * direcao, rect.centery)
    fim = (costas - 17 * direcao, rect.centery - 17)
    pygame.draw.line(tela, cor, inicio, fim, 7)

    # Corpo e peito.
    pygame.draw.ellipse(tela, cor, rect)
    peito = pygame.Rect(0, 0, 30, 22)
    peito.center = (rect.centerx + direcao * 14, rect.centery + 10)
    pygame.draw.ellipse(tela, cor_sec, peito)

    # Cabeça, orelhas, focinho e olho.
    cx, cy = rect.centerx + direcao * 30, rect.y + 13
    pygame.draw.circle(tela, cor, (cx, cy), 20)
    pygame.draw.polygon(tela, cor, [(cx - 12, cy - 12), (cx - 17, cy - 29), (cx - 3, cy - 18)])
    pygame.draw.polygon(tela, cor, [(cx + 8, cy - 17), (cx + 19, cy - 29), (cx + 20, cy - 8)])
    pygame.draw.circle(tela, cor_sec, (cx + direcao * 10, cy + 6), 8)
    olho = (cx + direcao * 7, cy - 3)
    pygame.draw.circle(tela, cla["cor_olhos"], olho, 4)
    pygame.draw.circle(tela, PRETO, olho, 2)


class Gato:
    def __init__(self, x, y, cla, nome, numero):
        """
        cla    = dicionário do clã (vem de dados/personagens.json)
        nome   = nome digitado pelo jogador
        numero = 1 ou 2 (identifica o jogador)
        """
        self.cla = cla
        self.nome = nome
        self.numero = numero
        self.vida_maxima = cla["vida"]
        self.vida = self.vida_maxima
        self.velocidade = cla["velocidade"]
        self.forca = cla["forca"]
        self.rect = pygame.Rect(x, y, GATO_LARGURA, GATO_ALTURA)
        self.vel_y = 0
        self.no_chao = False
        self.direcao = 1 if numero == 1 else -1
        self.defendendo = False
        self.ultimo_ataque = _NUNCA
        self.ultimo_dano = _NUNCA

    # ---------------------------------------------------------- Estado
    @property
    def vivo(self):
        return self.vida > 0

    @property
    def cor_marcador(self):
        return COR_P1 if self.numero == 1 else COR_P2

    def receber_dano(self, dano, agora):
        self.vida = max(0, self.vida - dano)
        self.ultimo_dano = agora

    def voltar_para(self, alvo):
        """Vira o gato de frente para o adversário."""
        self.direcao = 1 if alvo.rect.centerx >= self.rect.centerx else -1

    # ---------------------------------------------------------- Física
    def aplicar_gravidade(self):
        self.vel_y += GRAVIDADE
        self.rect.y += int(self.vel_y)
        if self.rect.bottom >= CHAO_Y:
            self.rect.bottom = CHAO_Y
            self.vel_y = 0
            self.no_chao = True
        else:
            self.no_chao = False

    def saltar(self):
        if self.no_chao:
            self.vel_y = FORCA_SALTO
            self.no_chao = False

    # ---------------------------------------------------------- Desenho
    def desenhar(self, tela, agora):
        piscando = agora - self.ultimo_dano < DURACAO_EFEITO_DANO
        desenhar_gato(tela, self.rect, self.direcao, self.cla, brilho=piscando)

        if agora - self.ultimo_ataque < DURACAO_EFEITO_ATAQUE:
            pygame.draw.rect(tela, BRANCO, criar_hitbox(self), 2, border_radius=8)
        if self.defendendo:
            pygame.draw.circle(tela, (100, 190, 230), self.rect.center, 43, 3)

        # Identificação: "P1 Nome" na cor do jogador (distingue gatos iguais).
        fonte = carregar_fonte(16, True)
        etiqueta = fonte.render(f"P{self.numero} {self.nome}", True, self.cor_marcador)
        tela.blit(etiqueta, (self.rect.centerx - etiqueta.get_width() // 2, self.rect.y - 46))
