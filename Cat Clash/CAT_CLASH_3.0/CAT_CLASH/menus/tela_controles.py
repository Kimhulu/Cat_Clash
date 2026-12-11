"""menus/tela_controles.py — Mostra os controles (lidos de config.py)."""
import pygame

from config import AMARELO, BRANCO, CINZA, COR_FUNDO, COR_P1, COR_P2, CONTROLOS_P1, CONTROLOS_P2, LARGURA
from menus.interface import desenhar_texto
from sistemas.gerenciador import Estado

_ACOES = (
    ("esquerda", "Mover para a esquerda"),
    ("direita", "Mover para a direita"),
    ("saltar", "Saltar"),
    ("defesa", "Defender (segure, parado no chão)"),
    ("morder", "Morder"),
    ("bater", "Bater por cima"),
    ("habilidade", "Habilidade do clã"),
    ("ultimate", "Ultimate (agarrar e chutar)"),
    ("esquiva", "Esquiva"),
)

# Ações com tecla definida, mas ainda não implementadas (saem desta lista ao serem criadas).
ACOES_EM_BREVE = {"habilidade", "ultimate", "esquiva"}

_NOMES_ESPECIAIS = {
    "left": "SETA ESQ.", "right": "SETA DIR.", "up": "SETA CIMA", "down": "SETA BAIXO",
    "right shift": "SHIFT DIR.", "right ctrl": "CTRL DIR.",
}


def nome_da_tecla(tecla):
    nome = pygame.key.name(tecla)
    return _NOMES_ESPECIAIS.get(nome, nome.upper())


class TelaControles(Estado):
    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
            self.jogo.mudar_estado("menu_principal")

    def desenhar(self, tela):
        tela.fill(COR_FUNDO)
        desenhar_texto(tela, "CONTROLES", LARGURA // 2, 18, 38, BRANCO, True)
        desenhar_texto(tela, "Jogador 1", 590, 72, 22, COR_P1, True, "direita")
        desenhar_texto(tela, "Jogador 2", 850, 72, 22, COR_P2, True, "direita")
        for i, (acao, rotulo) in enumerate(_ACOES):
            y = 112 + i * 34
            em_breve = acao in ACOES_EM_BREVE
            cor = CINZA if em_breve else BRANCO
            texto = rotulo + ("  (em breve)" if em_breve else "")
            desenhar_texto(tela, texto, 70, y, 20, cor, False, "esquerda")
            desenhar_texto(tela, nome_da_tecla(CONTROLOS_P1[acao]), 590, y, 20, cor, False, "direita")
            desenhar_texto(tela, nome_da_tecla(CONTROLOS_P2[acao]), 850, y, 20, cor, False, "direita")
        desenhar_texto(tela, "Menus: setas ou W/S navegam | ENTER confirma | ESC volta", LARGURA // 2, 430, 17, AMARELO)
        desenhar_texto(tela, "Na luta: ESC pausa o jogo", LARGURA // 2, 456, 17, AMARELO)
        desenhar_texto(tela, "ESC ou ENTER para voltar", LARGURA // 2, 500, 15)
