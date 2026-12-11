"""
classes/ataque.py — Definição dos ataques e da área de ataque (hitbox).

CONCEITO: um golpe tem 3 FASES, como nos jogos de luta:
    PREPARAÇÃO  -> o gato "arma" o golpe. Ainda não acerta ninguém, mas o
                   adversário pode ver (contorno cinza) e reagir.
    ATIVO       -> a pata está golpeando: só aqui a hitbox acerta (contorno branco).
    RECUPERAÇÃO -> o gato volta à posição. Está vulnerável e não pode agir.
Um golpe forte tem preparação e recuperação longas: errar custa caro.

Todos os números abaixo são PROVISÓRIOS (tempos em milissegundos).
"""
from dataclasses import dataclass

import pygame


class FaseAtaque:
    PREPARACAO = "preparacao"
    ATIVO = "ativo"
    RECUPERACAO = "recuperacao"


@dataclass(frozen=True)
class DadosAtaque:
    nome: str
    preparacao: int       # ms
    ativo: int            # ms
    recuperacao: int      # ms
    dano: int
    alcance: int          # largura da hitbox, em pixels
    altura: int           # altura da hitbox
    deslocamento_y: int   # onde a hitbox começa, em relação ao topo do gato
    knockback: float      # velocidade inicial do empurrão
    atordoamento: int     # ms de atordoamento no alvo
    energia: int          # energia ganha por quem acerta
    interrompe: bool      # True: interrompe um golpe do alvo em preparação/ativo

    @property
    def duracao_total(self):
        return self.preparacao + self.ativo + self.recuperacao


MORDER = DadosAtaque(
    nome="Morder", preparacao=90, ativo=110, recuperacao=230,
    dano=8, alcance=44, altura=32, deslocamento_y=8,
    knockback=6, atordoamento=280, energia=8, interrompe=False,
)

BATER_POR_CIMA = DadosAtaque(
    nome="Bater por cima", preparacao=280, ativo=130, recuperacao=480,
    dano=14, alcance=62, altura=66, deslocamento_y=-18,
    knockback=12, atordoamento=450, energia=8, interrompe=True,
)

# Liga a "ação" do controle ao ataque correspondente.
ATAQUES_POR_CONTROLE = {"morder": MORDER, "bater": BATER_POR_CIMA}


def criar_hitbox(atacante):
    """Retângulo à frente do gato onde a pata acerta. None se não houver golpe."""
    ataque = atacante.ataque_atual
    if ataque is None:
        return None
    rect = atacante.rect
    y = rect.y + ataque.deslocamento_y
    if atacante.direcao > 0:
        return pygame.Rect(rect.right, y, ataque.alcance, ataque.altura)
    return pygame.Rect(rect.left - ataque.alcance, y, ataque.alcance, ataque.altura)
