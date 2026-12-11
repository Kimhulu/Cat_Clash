"""sistemas/colisoes.py — Limites da tela e colisão entre gatos."""
from config import CHAO_Y, LARGURA


def manter_na_tela(gato):
    gato.rect.left = max(0, gato.rect.left)
    gato.rect.right = min(LARGURA, gato.rect.right)
    if gato.rect.bottom > CHAO_Y:
        gato.rect.bottom = CHAO_Y


def resolver_colisao_jogadores(a, b):
    """Se os gatos se sobrepõem, afasta os dois igualmente (na horizontal)."""
    if not a.rect.colliderect(b.rect):
        return
    sobreposicao = min(a.rect.right, b.rect.right) - max(a.rect.left, b.rect.left)
    parte_a = sobreposicao // 2
    parte_b = sobreposicao - parte_a
    if a.rect.centerx <= b.rect.centerx:
        a.rect.x -= parte_a
        b.rect.x += parte_b
    else:
        a.rect.x += parte_a
        b.rect.x -= parte_b
