# sistemas/combate.py - regras de acerto, dano e colisão entre os gatos
from config import ATAQUES, ENERGIA_AO_LEVAR_DANO, REDUCAO_DEFESA


def golpe_acerta(atacante, alvo):
    # o golpe só acerta na fase "ativo", e só uma vez
    if atacante.fase_do_golpe() != "ativo" or atacante.acertou:
        return False
    return atacante.area_do_golpe().colliderect(alvo.rect)


def aplicar_golpe(atacante, alvo):
    dados = ATAQUES[atacante.ataque]
    atacante.acertou = True

    # dano (o clã mais forte bate mais forte; defender reduz o dano)
    dano = int(dados["dano"] * atacante.forca)
    defendendo = alvo.estado == "defendendo"
    if defendendo:
        dano = max(1, int(dano * REDUCAO_DEFESA))
    alvo.vida = max(0, alvo.vida - dano)
    alvo.piscar = 9

    # energia: quem acerta ganha, quem apanha também ganha um pouco
    if defendendo:
        atacante.ganhar_energia(dados["energia"] // 2)
    else:
        atacante.ganhar_energia(dados["energia"])
    alvo.ganhar_energia(ENERGIA_AO_LEVAR_DANO)

    # empurrão para longe do atacante
    if atacante.rect.centerx <= alvo.rect.centerx:
        sentido = 1
    else:
        sentido = -1
    if defendendo:
        alvo.empurrao = sentido * dados["empurrao"] / 2
    else:
        alvo.empurrao = sentido * dados["empurrao"]
        if alvo.vida > 0:
            alvo.atordoar(dados["atordoamento"])   # interrompe o que o alvo fazia


def verificar_golpes(gato1, gato2):
    # Primeiro vemos se cada golpe acerta, e só depois aplicamos.
    # Assim nenhum jogador tem vantagem por ser o primeiro da lista.
    acertou1 = golpe_acerta(gato1, gato2)
    acertou2 = golpe_acerta(gato2, gato1)
    if acertou1:
        aplicar_golpe(gato1, gato2)
    if acertou2:
        aplicar_golpe(gato2, gato1)


def separar_gatos(gato1, gato2):
    # se os dois gatos estiverem um dentro do outro, afasta os dois igualmente
    if not gato1.rect.colliderect(gato2.rect):
        return
    sobreposicao = min(gato1.rect.right, gato2.rect.right) - max(gato1.rect.left, gato2.rect.left)
    metade1 = sobreposicao // 2
    metade2 = sobreposicao - metade1
    if gato1.rect.centerx <= gato2.rect.centerx:
        gato1.rect.x -= metade1
        gato2.rect.x += metade2
    else:
        gato1.rect.x += metade1
        gato2.rect.x -= metade2
    gato1.manter_na_tela()
    gato2.manter_na_tela()
