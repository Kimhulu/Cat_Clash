# combate.py - valores do jogo e regras da luta (ataques, esquivas, combos, ultimate)

# ---------- janela e física ----------
TITULO = "CAT CLASH - THE CLANS WILL FIGHT"
NOME_MAXIMO = 12
LARGURA = 960
ALTURA = 540
FPS = 60

# física
CHAO = 465
GRAVIDADE = 0.8
FORCA_PULO = -15

# ---------- combate ----------
REDUCAO_DEFESA = 0.25    # defendendo, o dano cai para 25%
ATRITO_EMPURRAO = 0.8    # o empurrão diminui a cada quadro
ENERGIA_MAXIMA = 100
ENERGIA_AO_LEVAR_DANO = 5

# Os tempos são em QUADROS (o jogo roda a 60 quadros por segundo).
# Cada golpe tem 3 fases: preparacao (ainda não acerta), ativo (acerta) e recuperacao.
# alcance = 0 significa que o golpe não machuca ninguém (habilidades de movimento).
ATAQUES = {
    "morder": {
        "preparacao": 5, "ativo": 7, "recuperacao": 14,
        "dano": 8, "alcance": 44, "altura": 32, "y": 8,
        "empurrao": 6, "atordoamento": 42, "energia": 8,   # tempo suficiente para o combo
    },
    "bater": {   # bater por cima
        "preparacao": 17, "ativo": 8, "recuperacao": 29,
        "dano": 14, "alcance": 62, "altura": 66, "y": -18,
        "empurrao": 12, "atordoamento": 40, "energia": 8,
    },
    "ultimate": {   # agarrar e chutar (precisa da energia cheia)
        "preparacao": 24, "ativo": 4, "recuperacao": 60,
        "dano": 0, "alcance": 70, "altura": 50, "y": -2,
        "empurrao": 0, "atordoamento": 0, "energia": 0,
        "chutes": 5, "dano_chute": 6, "intervalo": 10,
    },
    # ----- habilidades dos clãs (uma por clã) -----
    "passos_fantasmas": {   # Névoa: corrida que atravessa o adversário, sem dano
        "preparacao": 0, "ativo": 14, "recuperacao": 8,
        "dano": 0, "alcance": 0, "altura": 0, "y": 0,
        "empurrao": 0, "atordoamento": 0, "energia": 0,
        "velocidade": 18, "recarga": 300,
    },
    "investida": {   # Tempestade: avisa, depois avança e empurra
        "preparacao": 30, "ativo": 18, "recuperacao": 20,
        "dano": 12, "alcance": 40, "altura": 44, "y": 4,
        "empurrao": 18, "atordoamento": 30, "energia": 8,
        "velocidade": 14, "recarga": 420,
    },
    "reflexo": {   # Sol: postura que devolve o golpe (o "dano" é o do contra-ataque)
        "preparacao": 0, "ativo": 40, "recuperacao": 25,
        "dano": 12, "alcance": 0, "altura": 0, "y": 0,
        "empurrao": 14, "atordoamento": 30, "energia": 8,
        "recarga": 360,
    },
    "emboscada": {   # Sombra: mostra uma sombra e aparece atrás do adversário
        "preparacao": 30, "ativo": 2, "recuperacao": 10,
        "dano": 0, "alcance": 0, "altura": 0, "y": 0,
        "empurrao": 0, "atordoamento": 0, "energia": 0,
        "recarga": 420,
    },
}

# qual habilidade pertence a cada clã
HABILIDADE_DO_CLA = {
    "nevoa": "passos_fantasmas",
    "tempestade": "investida",
    "sol": "reflexo",
    "sombra": "emboscada",
}

# esquiva: um impulso curto em que o gato não leva dano
ESQUIVA = {"duracao": 12, "velocidade": 14, "recarga": 72}

# combo = golpes seguidos em um gato que ainda está atordoado
COMBO_BONUS = 1.5    # o 3º golpe do combo bate 50% mais forte
COMBO_TETO = 40      # um combo nunca tira mais que isso de vida

# ---------- cores ----------
COR_FUNDO = (31, 42, 39)
COR_PAINEL = (45, 58, 54)
BRANCO = (245, 241, 222)
PRETO = (25, 25, 25)
CINZA = (130, 134, 128)
AMARELO = (245, 204, 75)
AZUL = (90, 165, 230)
VERMELHO = (190, 75, 75)
VERDE = (75, 175, 95)
COR_FLASH = (255, 255, 255)


# ---------- regras ----------
def direcao_entre(atacante, alvo):
    # 1 se o alvo está à direita do atacante, -1 se está à esquerda
    if atacante.rect.centerx <= alvo.rect.centerx:
        return 1
    return -1


def golpe_acerta(atacante, alvo):
    # o golpe só acerta na fase "ativo", e só uma vez
    if atacante.fase_do_golpe() != "ativo" or atacante.acertou:
        return False
    dados = ATAQUES[atacante.ataque]
    if dados["alcance"] == 0:
        return False             # habilidades de movimento não machucam
    if alvo.invulneravel() or alvo.vida <= 0:
        return False             # esquivando: o golpe passa direto
    if atacante.ataque == "ultimate":
        # o agarrão só pega quem está no chão (pular evita) e que não foi agarrado
        if not alvo.no_chao or alvo.estado == "agarrado":
            return False
    return atacante.area_do_golpe().colliderect(alvo.rect)


def aplicar_golpe(atacante, alvo, nome_do_golpe):
    # o nome do golpe vem de fora porque, num acerto ao mesmo tempo, o atacante
    # pode já ter sido atordoado (e ficado sem atacante.ataque)
    dados = ATAQUES[nome_do_golpe]
    atacante.acertou = True

    # o ultimate agarra (a defesa não protege)
    if nome_do_golpe == "ultimate":
        alvo.estado = "agarrado"
        alvo.trilha = []
        alvo.ataque = None
        alvo.empurrao = 0
        alvo.tempo_agarrado = 60
        atacante.agarrou = True
        return

    # Reflexo Solar: o golpe é anulado e quem atacou leva o contra-ataque
    if alvo.estado == "atacando" and alvo.ataque == "reflexo" and alvo.fase_do_golpe() == "ativo":
        contra = ATAQUES["reflexo"]
        agressor_dano = int(contra["dano"] * alvo.forca)
        atacante.vida = max(0, atacante.vida - agressor_dano)
        atacante.piscar = 9
        atacante.empurrao = direcao_entre(alvo, atacante) * contra["empurrao"]
        if atacante.vida > 0:
            atacante.atordoar(contra["atordoamento"])
        alvo.ganhar_energia(contra["energia"])
        return

    # dano (o clã mais forte bate mais forte; defender reduz o dano)
    dano = int(dados["dano"] * atacante.forca)
    defendendo = alvo.estado == "defendendo"
    combo = 0
    if defendendo:
        dano = max(1, int(dano * REDUCAO_DEFESA))
    else:
        # combo: golpes em quem ainda está atordoado
        if alvo.estado == "atordoado":
            combo = alvo.combo + 1
        else:
            combo = 1
            alvo.combo_dano = 0
        if combo == 3:
            dano = int(dano * COMBO_BONUS)             # o 3º golpe é o finalizador
        dano = min(dano, max(0, COMBO_TETO - alvo.combo_dano))   # teto de vida por combo
        alvo.combo = combo
        alvo.combo_dano += dano

    alvo.vida = max(0, alvo.vida - dano)
    alvo.piscar = 9

    # energia: quem acerta ganha, quem apanha também ganha um pouco
    if defendendo:
        atacante.ganhar_energia(dados["energia"] // 2)
    else:
        atacante.ganhar_energia(dados["energia"])
    alvo.ganhar_energia(ENERGIA_AO_LEVAR_DANO)

    # empurrão para longe do atacante e atordoamento
    sentido = direcao_entre(atacante, alvo)
    if defendendo:
        alvo.empurrao = sentido * dados["empurrao"] / 2
    elif combo <= 3:       # depois do 3º golpe o combo acaba: o gato não é mais atordoado
        alvo.empurrao = sentido * dados["empurrao"]
        if alvo.vida > 0:
            alvo.atordoar(dados["atordoamento"])


def chutes_do_ultimate(atacante, alvo):
    # depois de agarrar, o atacante dá uma sequência de chutes
    if atacante.ataque != "ultimate" or not atacante.agarrou:
        return
    dados = ATAQUES["ultimate"]
    t = atacante.tempo_golpe - dados["preparacao"] - dados["ativo"]
    if t <= 0 or t % dados["intervalo"] != 0:
        return
    alvo.vida = max(0, alvo.vida - int(dados["dano_chute"] * atacante.forca))
    alvo.piscar = 9
    if t >= dados["intervalo"] * dados["chutes"] or alvo.vida <= 0:
        # último chute: joga o adversário para longe e o solta
        alvo.atordoar(30)
        alvo.empurrao = direcao_entre(atacante, alvo) * 20
        atacante.agarrou = False


def verificar_golpes(gato1, gato2):
    # Primeiro vemos se cada golpe acerta, e só depois aplicamos.
    # Assim nenhum jogador tem vantagem por ser o primeiro da lista.
    acertou1 = golpe_acerta(gato1, gato2)
    acertou2 = golpe_acerta(gato2, gato1)
    golpe1 = gato1.ataque
    golpe2 = gato2.ataque

    # se acertam ao mesmo tempo e um deles é o ultimate, o ultimate tem prioridade
    if acertou1 and acertou2 and (golpe1 == "ultimate" or golpe2 == "ultimate"):
        if golpe1 == "ultimate" and golpe2 == "ultimate":
            gato1.acertou = True      # dois ultimates chocam e anulam-se
            gato2.acertou = True
            acertou1 = False
            acertou2 = False
        elif golpe1 == "ultimate":
            acertou2 = False
        else:
            acertou1 = False

    if acertou1:
        aplicar_golpe(gato1, gato2, golpe1)
    if acertou2:
        aplicar_golpe(gato2, gato1, golpe2)
    chutes_do_ultimate(gato1, gato2)
    chutes_do_ultimate(gato2, gato1)


def separar_gatos(gato1, gato2):
    # se os dois gatos estiverem um dentro do outro, afasta os dois igualmente
    if gato1.invulneravel() or gato2.invulneravel():
        return                  # quem está esquivando atravessa o outro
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
