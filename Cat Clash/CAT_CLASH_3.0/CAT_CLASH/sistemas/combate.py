"""
sistemas/combate.py — Regras de acerto, dano, empurrão, atordoamento e energia.

COMO UM GOLPE ACERTA (resumo):
 1. O golpe precisa estar na fase ATIVA e ainda não ter acertado ninguém.
 2. A hitbox precisa tocar o alvo, e o alvo precisa poder ser atingido.
 3. Dano (reduzido se o alvo defende), empurrão e energia.
 4. Atordoamento — com uma exceção: se o alvo está em PREPARAÇÃO/ATIVO de um
    golpe e o seu golpe NÃO interrompe, os dois "trocam" golpes (o alvo
    apanha, mas continua o ataque). Só "Bater por cima" interrompe.
"""
from classes.ataque import FaseAtaque, criar_hitbox
from classes.gato import EstadoGato
from config import (
    ENERGIA_AO_LEVAR_DANO, FATOR_ENERGIA_GOLPE_DEFENDIDO, FATOR_KNOCKBACK_DEFESA,
    MULTIPLICADOR_DEFESA,
)


def detectar_acerto(atacante, alvo, agora):
    """True se o golpe do atacante acerta o alvo neste instante (não altera nada)."""
    if atacante.fase_ataque(agora) != FaseAtaque.ATIVO or atacante.ataque_acertou:
        return False
    if not alvo.vulneravel(agora):
        return False
    return criar_hitbox(atacante).colliderect(alvo.rect)


def calcular_dano(ataque, atacante, alvo):
    dano = int(ataque.dano * atacante.forca)
    if alvo.defendendo:
        dano = max(1, int(dano * MULTIPLICADOR_DEFESA))
    return dano


def aplicar_acerto(atacante, alvo, agora):
    ataque = atacante.ataque_atual
    atacante.ataque_acertou = True
    defendido = alvo.defendendo
    sentido = 1 if atacante.rect.centerx <= alvo.rect.centerx else -1

    alvo.receber_dano(calcular_dano(ataque, atacante, alvo), agora)
    alvo.ganhar_energia(ENERGIA_AO_LEVAR_DANO)
    energia = ataque.energia * (FATOR_ENERGIA_GOLPE_DEFENDIDO if defendido else 1)
    atacante.ganhar_energia(energia)

    if defendido:
        alvo.empurrar(sentido * ataque.knockback * FATOR_KNOCKBACK_DEFESA)
        return
    alvo.empurrar(sentido * ataque.knockback)
    if not alvo.vivo:
        return

    alvo_em_golpe = alvo.estado == EstadoGato.ATACANDO and alvo.fase_ataque(agora) in (
        FaseAtaque.PREPARACAO, FaseAtaque.ATIVO,
    )
    if alvo_em_golpe and not ataque.interrompe:
        return  # troca de golpes: o alvo continua o ataque dele
    alvo.atordoar(agora, ataque.atordoamento)


def resolver_combate(j1, j2, agora):
    """
    Resolve os golpes dos dois gatos no mesmo instante. Os dois acertos são
    DETECTADOS antes de qualquer um ser APLICADO, para que nenhum jogador
    seja favorecido pela ordem.
    """
    acerto1 = detectar_acerto(j1, j2, agora)
    acerto2 = detectar_acerto(j2, j1, agora)
    if acerto1:
        aplicar_acerto(j1, j2, agora)
    if acerto2:
        aplicar_acerto(j2, j1, agora)
