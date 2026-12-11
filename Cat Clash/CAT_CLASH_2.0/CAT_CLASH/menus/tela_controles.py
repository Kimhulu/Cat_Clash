"""menus/tela_controles.py — Mostra os controles (lidos de config.py)."""
import pygame

from config import AMARELO, BRANCO, COR_FUNDO, COR_P1, COR_P2, CONTROLOS_P1, CONTROLOS_P2, LARGURA
from menus.interface import desenhar_texto
from sistemas.gerenciador import Estado

_ACOES = (
    ("esquerda", "Mover para a esquerda"),
    ("direita", "Mover para a direita"),
    ("saltar", "Saltar"),
    ("ataque", "Atacar"),
    ("defesa", "Defender (segure)"),
)


def nome_da_tecla(tecla):
    nomes = {"left": "SETA ESQ.", "right": "SETA DIR.", "up": "SETA CIMA", "down": "SETA BAIXO"}
    nome = pygame.key.name(tecla)
    return nomes.get(nome, nome.upper())


class TelaControles(Estado):
    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
            self.jogo.mudar_estado("menu_principal")

    def desenhar(self, tela):
        tela.fill(COR_FUNDO)
        desenhar_texto(tela, "CONTROLES", LARGURA // 2, 30, 40, BRANCO, True)
        desenhar_texto(tela, "Jogador 1", 480, 110, 24, COR_P1, True, "direita")
        desenhar_texto(tela, "Jogador 2", 800, 110, 24, COR_P2, True, "direita")
        for i, (acao, rotulo) in enumerate(_ACOES):
            y = 160 + i * 42
            desenhar_texto(tela, rotulo, 90, y, 22, BRANCO, False, "esquerda")
            desenhar_texto(tela, nome_da_tecla(CONTROLOS_P1[acao]), 480, y, 22, BRANCO, False, "direita")
            desenhar_texto(tela, nome_da_tecla(CONTROLOS_P2[acao]), 800, y, 22, BRANCO, False, "direita")
        desenhar_texto(tela, "Menus: setas ou W/S navegam | ENTER confirma | ESC volta", LARGURA // 2, 410, 18, AMARELO)
        desenhar_texto(tela, "Na luta: ESC pausa o jogo", LARGURA // 2, 440, 18, AMARELO)
        desenhar_texto(tela, "ESC ou ENTER para voltar", LARGURA // 2, 495, 16)
