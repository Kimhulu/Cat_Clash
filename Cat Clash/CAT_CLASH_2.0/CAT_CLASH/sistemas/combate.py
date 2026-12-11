"""
sistemas/combate.py — Regras do ataque básico.

Etapa atual: um único ataque (provisório). Morder, bater por cima, ultimate,
combos e habilidades de clã entram na Etapa 5.
"""
from classes.ataque import criar_hitbox
from config import DANO_ATAQUE, MULTIPLICADOR_DEFESA, TEMPO_ATAQUE


def pode_atacar(atacante, agora):
    """Vivo, sem estar defendendo e com o tempo de recarga cumprido."""
    return (
        atacante.vivo
        and not atacante.defendendo
        and agora - atacante.ultimo_ataque >= TEMPO_ATAQUE
    )


def calcular_dano(atacante, alvo):
    dano = int(DANO_ATAQUE * atacante.forca)
    if alvo.defendendo:
        dano = max(1, int(dano * MULTIPLICADOR_DEFESA))
    return dano


def aplicar_ataque(atacante, alvo, agora):
    """Tenta atacar. Devolve True somente se o golpe acertou."""
    if not pode_atacar(atacante, agora):
        return False
    atacante.ultimo_ataque = agora  # errar também gasta a recarga
    if criar_hitbox(atacante).colliderect(alvo.rect):
        alvo.receber_dano(calcular_dano(atacante, alvo), agora)
        return True
    return False
