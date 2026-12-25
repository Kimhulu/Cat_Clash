# arenas.py - as 4 arenas (níveis), os Bosses, o desenho no ecrã e a luta
import random
import sys
import pygame
from combate import (ALTURA, AMARELO, AZUL, BRANCO, CHAO, COR_FUNDO, COR_PAINEL,
                     ENERGIA_MAXIMA, FPS, LARGURA, PRETO, VERDE, VERMELHO,
                     separar_gatos, verificar_golpes)
from jogadores import CLAS, CONTROLES_P1, CONTROLES_P2, Gato
from progresso import registar_vitoria

# Cada arena é um nível e tem o seu Boss. "cla" é a posição do clã na lista CLAS.
# espera = quadros entre decisões (menos = ataca mais vezes)
# tempo_reacao = quadros até o Boss reagir a um golpe (menos = mais rápido)
# defesa, esquiva, contra, combo, habilidade = probabilidades de 0 a 1
ARENAS = [
    {
        "nome": "Arena da Névoa", "dificuldade": "Fácil",
        "descricao": "Terreno húmido sob um céu cinzento.",
        "ceu": (120, 140, 150), "chao": (60, 82, 72), "arbusto": (48, 84, 70), "astro": (205, 210, 214),
        "boss": {"nome": "Guardião da Névoa", "cla": 0, "vida": 80, "velocidade": 5, "forca": 0.7,
                 "espera": (35, 60), "agressividade": 0.55, "golpe_forte": 0.2, "tempo_reacao": 20,
                 "defesa": 0.1, "esquiva": 0, "contra": 0, "combo": 0, "habilidade": 0, "ultimate": False},
    },
    {
        "nome": "Arena da Tempestade", "dificuldade": "Média",
        "descricao": "Rochedos e planícies abertas, com o céu carregado.",
        "ceu": (88, 98, 118), "chao": (96, 92, 88), "arbusto": (74, 78, 80), "astro": (190, 196, 210),
        "boss": {"nome": "Fúria da Tempestade", "cla": 1, "vida": 120, "velocidade": 8, "forca": 1.0,
                 "espera": (20, 35), "agressividade": 0.7, "golpe_forte": 0.45, "tempo_reacao": 14,
                 "defesa": 0.25, "esquiva": 0, "contra": 0, "combo": 0, "habilidade": 0.5, "ultimate": False},
    },
    {
        "nome": "Arena do Sol", "dificuldade": "Difícil",
        "descricao": "Campo aberto e iluminado, sob um céu limpo.",
        "ceu": (113, 163, 190), "chao": (92, 128, 66), "arbusto": (70, 118, 70), "astro": (240, 220, 140),
        "boss": {"nome": "Rei Solar", "cla": 2, "vida": 135, "velocidade": 10, "forca": 1.05,
                 "espera": (10, 20), "agressividade": 0.8, "golpe_forte": 0.4, "tempo_reacao": 9,
                 "defesa": 0.5, "esquiva": 0.15, "contra": 0.15, "combo": 0.6, "habilidade": 0.6, "ultimate": True},
    },
    {
        "nome": "Arena da Sombra", "dificuldade": "Muito difícil",
        "descricao": "Mata densa e escura, com pouquíssima luz.",
        "ceu": (38, 48, 56), "chao": (40, 56, 46), "arbusto": (28, 44, 40), "astro": (150, 170, 160),
        "boss": {"nome": "Senhor das Sombras", "cla": 3, "vida": 145, "velocidade": 11, "forca": 1.1,
                 "espera": (7, 14), "agressividade": 0.9, "golpe_forte": 0.4, "tempo_reacao": 4,
                 "defesa": 0.5, "esquiva": 0.25, "contra": 0.4, "combo": 0.9, "habilidade": 0.6, "ultimate": True},
    },
]


# ================================================================ Boss
def criar_boss(indice):
    dados = ARENAS[indice]["boss"]
    boss = Gato(LARGURA - 226, CLAS[dados["cla"]], dados["nome"], 2, CONTROLES_P2)
    # os atributos do Boss substituem os do clã
    boss.vida_max = dados["vida"]
    boss.vida = dados["vida"]
    boss.velocidade = dados["velocidade"]
    boss.forca = dados["forca"]
    boss.boss = True
    return boss


def sentido_para(a, b):
    # 1 se b está à direita de a, -1 se está à esquerda
    if b.rect.centerx >= a.rect.centerx:
        return 1
    return -1


def reagir_ao_golpe(boss, jogador, dados, distancia):
    # o Boss olha uma única vez para cada golpe do jogador, depois do tempo de reação
    if jogador.estado != "atacando":
        boss.ia_reagiu = False
        boss.ia_contra = False
        return
    if boss.estado != "livre" and boss.estado != "defendendo":
        return
    if distancia > 130:
        return

    # contra-ataque: o jogador falhou e está a recuperar
    if jogador.fase_do_golpe() == "recuperacao":
        if not boss.ia_contra and distancia <= 45:
            boss.ia_contra = True
            if random.random() < dados["contra"]:
                boss.estado = "livre"
                boss.comecar_golpe("morder")
        return

    if boss.ia_reagiu or jogador.tempo_golpe < dados["tempo_reacao"]:
        return
    boss.ia_reagiu = True

    if jogador.ataque == "ultimate":
        # o agarrão só se evita a saltar ou a esquivar
        if random.random() < dados["esquiva"] + dados["defesa"]:
            boss.estado = "livre"
            if dados["esquiva"] == 0 or not boss.esquivar(-sentido_para(boss, jogador)):
                boss.ia_acao = "pular"
                boss.ia_espera = 20
    elif boss.cla["id"] == "sol" and boss.cooldown_habilidade == 0 and random.random() < dados["habilidade"]:
        boss.estado = "livre"
        boss.comecar_habilidade(jogador)        # Reflexo Solar
    elif random.random() < dados["esquiva"] and boss.cooldown_esquiva == 0:
        boss.estado = "livre"
        boss.esquivar(-sentido_para(boss, jogador))
    elif random.random() < dados["defesa"]:
        boss.ia_acao = "defender"
        boss.ia_espera = 20


def continuar_combo(boss, jogador, dados, distancia):
    if jogador.estado != "atordoado":
        boss.ia_combo = 0
        return
    if boss.estado != "livre" or distancia > 50 or boss.ia_combo == jogador.combo:
        return
    boss.ia_combo = jogador.combo
    if random.random() < dados["combo"]:
        if jogador.combo < 2:
            boss.comecar_golpe("morder")
        else:
            boss.comecar_golpe("bater")


def escolher_acao(boss, jogador, dados, distancia):
    boss.ia_acao = "parado"
    if dados["ultimate"] and boss.energia >= ENERGIA_MAXIMA and distancia < 50:
        boss.comecar_golpe("ultimate")
        return
    if boss.cooldown_habilidade == 0 and random.random() < dados["habilidade"]:
        if boss.cla["id"] == "tempestade" and 80 < distancia < 350:
            boss.comecar_habilidade(jogador)    # Investida Trovejante
            return
        if boss.cla["id"] == "sombra" and distancia > 100:
            boss.comecar_habilidade(jogador)    # Emboscada
            return
    if distancia > 45:                          # longe: aproxima-se
        boss.ia_acao = "aproximar"
    elif random.random() < dados["agressividade"]:   # perto: ataca
        if random.random() < dados["golpe_forte"]:
            boss.comecar_golpe("bater")
        else:
            boss.comecar_golpe("morder")
    else:
        boss.ia_acao = "recuar"


def pensar_boss(boss, jogador, dados):
    # Chamada a cada quadro. Devolve as "teclas" que o Boss está a carregar.
    teclas = {}
    for tecla in boss.teclas.values():
        teclas[tecla] = False

    distancia = abs(boss.rect.centerx - jogador.rect.centerx) - 76   # espaço entre os dois
    reagir_ao_golpe(boss, jogador, dados, distancia)
    continuar_combo(boss, jogador, dados, distancia)

    boss.ia_espera -= 1
    if boss.ia_espera <= 0 and (boss.estado == "livre" or boss.estado == "defendendo"):
        boss.ia_espera = random.randint(dados["espera"][0], dados["espera"][1])
        boss.estado = "livre"
        escolher_acao(boss, jogador, dados, distancia)

    sentido = sentido_para(boss, jogador)
    if boss.ia_acao == "aproximar" or boss.ia_acao == "recuar":
        if boss.ia_acao == "recuar":
            sentido = -sentido
        if sentido == 1:
            teclas[boss.teclas["direita"]] = True
        else:
            teclas[boss.teclas["esquerda"]] = True
    elif boss.ia_acao == "defender":
        teclas[boss.teclas["defender"]] = True
    elif boss.ia_acao == "pular":
        teclas[boss.teclas["saltar"]] = True
    return teclas


# ================================================================ Desenho e menus
fontes = {}   # guarda as fontes já criadas


def escrever(tela, texto, x, y, tamanho=20, cor=BRANCO, negrito=False, alinhar="centro"):
    # alinhar: "centro", "esquerda" ou "direita" (em relação ao x)
    chave = (tamanho, negrito)
    if chave not in fontes:
        fontes[chave] = pygame.font.SysFont("arial", tamanho, bold=negrito)
    imagem = fontes[chave].render(texto, True, cor)
    if alinhar == "centro":
        x = x - imagem.get_width() // 2
    elif alinhar == "direita":
        x = x - imagem.get_width()
    tela.blit(imagem, (x, y))


def sair_do_jogo():
    pygame.quit()
    sys.exit()


def escurecer(tela, transparencia=175):
    camada = pygame.Surface((LARGURA, ALTURA))
    camada.fill((0, 0, 0))
    camada.set_alpha(transparencia)
    tela.blit(camada, (0, 0))


def mostrar_menu(tela, titulo, subtitulo, opcoes, fundo=None):
    # Menu com botões centrados. Devolve o número da opção, ou None com ESC.
    # Funciona com o teclado (setas/W/S + ENTER) e com o rato.
    relogio = pygame.time.Clock()
    indice = 0
    altura_total = len(opcoes) * 70 - 14
    botoes = []
    for i in range(len(opcoes)):
        botoes.append(pygame.Rect(LARGURA // 2 - 190, ALTURA // 2 - altura_total // 2 + i * 70, 380, 56))

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP or evento.key == pygame.K_w:
                    indice = (indice - 1) % len(opcoes)
                elif evento.key == pygame.K_DOWN or evento.key == pygame.K_s:
                    indice = (indice + 1) % len(opcoes)
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    return indice
                elif evento.key == pygame.K_ESCAPE:
                    return None
            if evento.type == pygame.MOUSEMOTION or evento.type == pygame.MOUSEBUTTONDOWN:
                for i in range(len(botoes)):
                    if botoes[i].collidepoint(evento.pos):
                        indice = i
                        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                            return i

        if fundo is None:
            tela.fill(COR_FUNDO)
        else:
            tela.blit(fundo, (0, 0))
            escurecer(tela)
        escrever(tela, titulo, LARGURA // 2, 25, 52, BRANCO, True)
        escrever(tela, subtitulo, LARGURA // 2, 95, 20, AMARELO)
        for i in range(len(opcoes)):
            pygame.draw.rect(tela, COR_PAINEL, botoes[i], border_radius=12)
            cor = BRANCO
            if i == indice:
                cor = AMARELO
                pygame.draw.rect(tela, AMARELO, botoes[i], 3, border_radius=12)
            escrever(tela, opcoes[i], LARGURA // 2, botoes[i].y + 13, 26, cor, True)
        pygame.display.flip()
        relogio.tick(FPS)


def desenhar_cenario(tela, arena):
    tela.fill(arena["ceu"])
    pygame.draw.circle(tela, arena["astro"], (800, 90), 42)
    pygame.draw.rect(tela, arena["chao"], (0, CHAO, LARGURA, ALTURA - CHAO))
    for x in range(30, LARGURA, 145):
        pygame.draw.circle(tela, arena["arbusto"], (x, CHAO - 18), 38)
        pygame.draw.circle(tela, arena["arbusto"], (x + 35, CHAO - 8), 30)


def texto_recarga(quadros):
    if quadros <= 0:
        return "pronta"
    return str(round(quadros / 60, 1)) + "s"


def desenhar_barras(tela, gato1, gato2):
    # barras de vida e de energia e recargas de cada gato
    for gato, x in ((gato1, 25), (gato2, LARGURA - 325)):
        if gato.numero == 1:
            cor_nome, cor_vida = AMARELO, VERDE
        else:
            cor_nome, cor_vida = AZUL, VERMELHO
        rotulo = "P" + str(gato.numero)
        if gato.boss:
            rotulo = "BOSS"
        pygame.draw.rect(tela, PRETO, (x, 42, 300, 22), border_radius=5)
        pygame.draw.rect(tela, cor_vida, (x, 42, int(300 * gato.vida / gato.vida_max), 22), border_radius=5)
        escrever(tela, rotulo + "  " + gato.nome, x, 18, 18, cor_nome, True, "esquerda")
        escrever(tela, str(gato.vida) + "/" + str(gato.vida_max), x + 300, 20, 16, BRANCO, False, "direita")
        escrever(tela, gato.cla["nome"], x, 67, 15, BRANCO, False, "esquerda")

        pygame.draw.rect(tela, PRETO, (x, 90, 300, 10), border_radius=4)
        cor_energia = AMARELO
        texto_energia = "ENERGIA"
        if gato.energia >= ENERGIA_MAXIMA:
            cor_energia = BRANCO
            texto_energia = "ULTIMATE PRONTO!"
        pygame.draw.rect(tela, cor_energia, (x, 90, int(300 * gato.energia / ENERGIA_MAXIMA), 10), border_radius=4)
        escrever(tela, texto_energia, x + 300, 102, 12, BRANCO, False, "direita")
        escrever(tela, "Esquiva: " + texto_recarga(gato.cooldown_esquiva) + "   Habilidade: "
                 + texto_recarga(gato.cooldown_habilidade), x, 102, 12, BRANCO, False, "esquerda")


def desenhar_coroa(tela, x, y):
    # enfeite do Boss: é só desenho, não muda a hitbox
    pygame.draw.polygon(tela, AMARELO, [(x - 12, y + 10), (x - 12, y - 4), (x - 6, y + 3),
                                        (x, y - 8), (x + 6, y + 3), (x + 12, y - 4), (x + 12, y + 10)])


# ================================================================ Luta
def criar_gatos(dados1, dados2, indice, contra_boss):
    gato1 = Gato(150, dados1["cla"], dados1["nome"], 1, CONTROLES_P1)
    if contra_boss:
        gato2 = criar_boss(indice)
    else:
        gato2 = Gato(LARGURA - 226, dados2["cla"], dados2["nome"], 2, CONTROLES_P2)
    return gato1, gato2


def apertou_tecla(tecla, gato, outro):
    # ações que acontecem uma vez a cada toque na tecla
    if tecla == pygame.K_MODE:      # alguns computadores enviam o Alt Gr assim
        tecla = pygame.K_RALT
    if tecla == gato.teclas["morder"]:
        gato.comecar_golpe("morder")
    elif tecla == gato.teclas["bater"]:
        gato.comecar_golpe("bater")
    elif tecla == gato.teclas["ultimate"]:
        gato.comecar_golpe("ultimate")
    elif tecla == gato.teclas["habilidade"]:
        gato.comecar_habilidade(outro)
    elif tecla == gato.teclas["esquiva"]:
        segurando = pygame.key.get_pressed()
        if segurando[gato.teclas["esquerda"]]:
            direcao = -1
        elif segurando[gato.teclas["direita"]]:
            direcao = 1
        else:
            direcao = -gato.olhando      # sem direção: esquiva para trás
        gato.esquivar(direcao)


def lutar(tela, dados1, dados2, indice, contra_boss):
    # indice = arena (0 a 3). Devolve o que o jogador quer fazer a seguir:
    # "menu", "personagens", "arenas" ou "proxima".
    relogio = pygame.time.Clock()
    arena = ARENAS[indice]
    gato1, gato2 = criar_gatos(dados1, dados2, indice, contra_boss)
    terminou = False
    vencedor = None
    desbloqueou = False

    while True:
        # ---------- eventos (teclas carregadas uma vez) ----------
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type != pygame.KEYDOWN:
                continue
            enter = evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER
            if terminou:
                venceu_boss = contra_boss and vencedor == gato1
                repetir = (enter and not venceu_boss) or (venceu_boss and evento.key == pygame.K_r)
                if repetir:
                    gato1, gato2 = criar_gatos(dados1, dados2, indice, contra_boss)
                    terminou = False
                elif enter and venceu_boss:
                    if indice < len(ARENAS) - 1:
                        return "proxima"
                    return "arenas"
                elif evento.key == pygame.K_ESCAPE:
                    if contra_boss:
                        return "arenas"
                    return "menu"
            elif evento.key == pygame.K_ESCAPE:
                # pausa: o jogo fica parado dentro do menu, por isso os tempos também param
                opcoes = ["Continuar", "Reiniciar luta", "Escolher outros gatos", "Menu principal"]
                escolha = mostrar_menu(tela, "PAUSA", "", opcoes, tela.copy())
                if escolha == 1:
                    gato1, gato2 = criar_gatos(dados1, dados2, indice, contra_boss)
                elif escolha == 2:
                    return "personagens"
                elif escolha == 3:
                    return "menu"
            else:
                apertou_tecla(evento.key, gato1, gato2)
                if not contra_boss:
                    apertou_tecla(evento.key, gato2, gato1)

        # ---------- lógica ----------
        if not terminou:
            teclas = pygame.key.get_pressed()
            gato1.atualizar(teclas)
            if contra_boss:
                gato2.atualizar(pensar_boss(gato2, gato1, arena["boss"]))
            else:
                gato2.atualizar(teclas)
            gato1.atualizar_habilidade(gato2)
            gato2.atualizar_habilidade(gato1)
            gato1.olhar_para(gato2)
            gato2.olhar_para(gato1)
            verificar_golpes(gato1, gato2)
            separar_gatos(gato1, gato2)

            if gato1.vida <= 0 or gato2.vida <= 0:
                terminou = True
                vencedor = None               # empate
                if gato1.vida > 0:
                    vencedor = gato1
                elif gato2.vida > 0:
                    vencedor = gato2
                # o progresso só muda quando se vence um Boss
                desbloqueou = False
                if contra_boss and vencedor == gato1:
                    desbloqueou = registar_vitoria(indice + 1)

        # ---------- desenho ----------
        desenhar_cenario(tela, arena)
        gato1.desenhar(tela)
        gato2.desenhar(tela)
        for gato in (gato1, gato2):
            cor = AMARELO
            if gato.numero == 2:
                cor = AZUL
            nome = "P" + str(gato.numero) + " " + gato.nome
            if gato.boss:
                nome = gato.nome
                desenhar_coroa(tela, gato.rect.centerx, gato.rect.y - 66)
            escrever(tela, nome, gato.rect.centerx, gato.rect.y - 54, 16, cor, True)
            if gato.combo >= 2 and gato.estado == "atordoado":
                escrever(tela, "COMBO x" + str(gato.combo), gato.rect.centerx, gato.rect.y - 100, 22, AMARELO, True)
        desenhar_barras(tela, gato1, gato2)
        if contra_boss:
            escrever(tela, "Nível " + str(indice + 1) + " - " + arena["dificuldade"], LARGURA // 2, 12, 16)
        else:
            escrever(tela, "Jogador vs Jogador", LARGURA // 2, 12, 16)
        escrever(tela, arena["nome"], LARGURA // 2, 32, 15, AMARELO)

        escrever(tela, "P1: A/D/W mover | S defender | F morder | G bater | Q esquiva | H habilidade | R ultimate",
                 LARGURA // 2, ALTURA - 42, 14)
        if contra_boss:
            ajuda2 = "ESC pausa"
        else:
            ajuda2 = "P2: setas mover/defender | , morder | . bater | Alt Gr esquiva | / habilidade | Shift dir. ultimate | ESC pausa"
        escrever(tela, ajuda2, LARGURA // 2, ALTURA - 22, 14)

        if terminou:
            escurecer(tela, 185)
            titulo = "Empate!"
            if vencedor is not None:
                titulo = vencedor.nome + " venceu!"
            escrever(tela, titulo, LARGURA // 2, 180, 42, AMARELO, True)
            if contra_boss and vencedor == gato1:
                if indice == len(ARENAS) - 1:
                    escrever(tela, "Venceste todos os Bosses! Todas as arenas estão desbloqueadas.", LARGURA // 2, 250, 22)
                    escrever(tela, "ENTER: escolher arena  |  R: repetir", LARGURA // 2, 300, 22)
                else:
                    if desbloqueou:
                        escrever(tela, ARENAS[indice + 1]["nome"] + " desbloqueada!", LARGURA // 2, 250, 24, VERDE, True)
                    escrever(tela, "ENTER: próximo Boss  |  R: repetir  |  ESC: arenas", LARGURA // 2, 300, 22)
            elif contra_boss:
                escrever(tela, "ENTER: tentar de novo  |  ESC: arenas", LARGURA // 2, 270, 22)
            else:
                escrever(tela, "ENTER: desforra  |  ESC: menu principal", LARGURA // 2, 270, 22)

        pygame.display.flip()
        relogio.tick(FPS)
