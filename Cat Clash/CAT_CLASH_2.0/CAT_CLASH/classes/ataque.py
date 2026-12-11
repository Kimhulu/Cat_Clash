"""classes/ataque.py — Área de ataque (hitbox) de um gato."""
import pygame

from config import ALCANCE_ATAQUE


def criar_hitbox(atacante):
    """Retângulo à frente do gato onde a pata pode acertar."""
    rect = atacante.rect
    if atacante.direcao > 0:
        return pygame.Rect(rect.right, rect.y + 7, ALCANCE_ATAQUE, 34)
    return pygame.Rect(rect.left - ALCANCE_ATAQUE, rect.y + 7, ALCANCE_ATAQUE, 34)
