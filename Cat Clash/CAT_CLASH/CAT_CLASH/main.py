# main.py - começa o jogo, mostra os menus e controla a progressão.
# Para jogar:  python main.py
import pygame

import progresso
from arenas import ARENAS, escrever, lutar, mostrar_menu, sair_do_jogo
from combate import (ALTURA, AMARELO, AZUL, BRANCO, CINZA, COR_FUNDO, COR_PAINEL, FPS,
                     LARGURA, NOME_MAXIMO, PRETO, TITULO, VERDE, VERMELHO)
from jogadores import CLAS, CONTROLES_P1, CONTROLES_P2, desenhar_gato


# ================================================================ Ecrãs de escolha
def barra_atributo(tela, x, y, nome, valor, maximo):
    escrever(tela, nome, x, y - 2, 14, BRANCO, False, "esquerda")
    pygame.draw.rect(tela, PRETO, (x + 62, y, 110, 10), border_radius=4)
    largura = int(110 * min(1, valor / maximo))
    pygame.draw.rect(tela, VERDE, (x + 62, y, largura, 10), border_radius=4)


def desenhar_cartoes_clas(tela, escolhido, cor):
    for i in range(len(CLAS)):
        cla = CLAS[i]
        x = 30 + i * 230
        y = 108
        cartao = pygame.Rect(x, y, 210, 250)
        pygame.draw.rect(tela, COR_PAINEL, cartao, border_radius=10)
        if i == escolhido:
            pygame.draw.rect(tela, cor, cartao, 4, border_radius=10)
        desenhar_gato(tela, pygame.Rect(x + 40, y + 55, 76, 48), 1, cla)
        escrever(tela, cla["nome"], x + 105, y + 125, 18, BRANCO, True)
        barra_atributo(tela, x + 14, y + 165, "Vida", cla["vida"], 130)
        barra_atributo(tela, x + 14, y + 190, "Veloc.", cla["velocidade"], 12)
        barra_atributo(tela, x + 14, y + 215, "Força", cla["forca"], 1.3)


def escolher_cla(tela, numero, dados, resumo):
    # devolve "avancar" ou "voltar"
    titulo = "JOGADOR " + str(numero) + ": ESCOLHE O CLÃ"
    relogio = pygame.time.Clock()
    if numero == 1:
        cor = AMARELO
    else:
        cor = AZUL
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                    dados["cla"] = (dados["cla"] - 1) % len(CLAS)
                elif evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                    dados["cla"] = (dados["cla"] + 1) % len(CLAS)
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    return "avancar"
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"

        tela.fill(COR_FUNDO)
        escrever(tela, titulo, LARGURA // 2, 20, 30, cor, True)
        escrever(tela, "SETAS ou A/D escolhem  |  ENTER confirma  |  ESC volta", LARGURA // 2, 60, 16)
        escrever(tela, resumo, LARGURA // 2, 82, 15, AMARELO)
        desenhar_cartoes_clas(tela, dados["cla"], cor)
        cla = CLAS[dados["cla"]]
        escrever(tela, "Habilidade do clã: " + cla["habilidade"]["nome"], LARGURA // 2, 370, 18, AMARELO, True)
        escrever(tela, cla["descricao"], LARGURA // 2, 400, 16)
        escrever(tela, cla["habilidade"]["descricao"], LARGURA // 2, 426, 15, CINZA)
        pygame.display.flip()
        relogio.tick(FPS)


def digitar_nome(tela, numero, dados, resumo):
    # o jogador escreve o nome do gato (obrigatório). Devolve "avancar" ou "voltar"
    relogio = pygame.time.Clock()
    if numero == 1:
        cor = AMARELO
    else:
        cor = AZUL
    mensagem = ""
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.TEXTINPUT:
                # TEXTINPUT é o texto escrito (funciona bem com acentos)
                for letra in evento.text:
                    nome_vazio = dados["nome"] == ""
                    if len(dados["nome"]) < NOME_MAXIMO and letra.isprintable() and not (nome_vazio and letra == " "):
                        dados["nome"] = dados["nome"] + letra
                mensagem = ""
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_BACKSPACE:
                    dados["nome"] = dados["nome"][:-1]
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    if dados["nome"].strip() == "":
                        mensagem = "O nome é obrigatório: escreve um nome para o teu gato."
                    else:
                        dados["nome"] = dados["nome"].strip()
                        return "avancar"
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"

        tela.fill(COR_FUNDO)
        escrever(tela, "JOGADOR " + str(numero) + ": NOME DO GATO", LARGURA // 2, 20, 30, cor, True)
        escrever(tela, "Escreve o nome (até 12 letras)  |  ENTER confirma  |  ESC volta", LARGURA // 2, 60, 16)
        escrever(tela, resumo, LARGURA // 2, 82, 15, AMARELO)
        desenhar_cartoes_clas(tela, dados["cla"], cor)

        caixa = pygame.Rect(290, 400, 380, 46)
        pygame.draw.rect(tela, PRETO, caixa, border_radius=8)
        pygame.draw.rect(tela, cor, caixa, 3, border_radius=8)
        if dados["nome"] == "":
            escrever(tela, "Escreve o nome do gato", 480, 411, 20, CINZA)
        else:
            escrever(tela, dados["nome"], 480, 408, 26, BRANCO, True)
        escrever(tela, CLAS[dados["cla"]]["nome"] + ": dá um nome ao teu gato", LARGURA // 2, 372, 18)
        escrever(tela, mensagem, LARGURA // 2, 458, 16, VERMELHO)
        pygame.display.flip()
        relogio.tick(FPS)


def escolher_arena(tela, estado, desbloqueadas, contra_boss):
    # estado["arena"] é o número da arena (0 a 3). Devolve "avancar" ou "voltar".
    relogio = pygame.time.Clock()
    mensagem = ""
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_LEFT or evento.key == pygame.K_a:
                    estado["arena"] = (estado["arena"] - 1) % len(ARENAS)
                    mensagem = ""
                elif evento.key == pygame.K_RIGHT or evento.key == pygame.K_d:
                    estado["arena"] = (estado["arena"] + 1) % len(ARENAS)
                    mensagem = ""
                elif evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    if estado["arena"] < desbloqueadas:
                        return "avancar"
                    mensagem = "Arena bloqueada: vence primeiro o Boss anterior."
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"

        tela.fill(COR_FUNDO)
        escrever(tela, "ESCOLHE A ARENA", LARGURA // 2, 20, 30, AMARELO, True)
        escrever(tela, "SETAS ou A/D escolhem  |  ENTER confirma  |  ESC volta", LARGURA // 2, 60, 16)
        for i in range(len(ARENAS)):
            arena = ARENAS[i]
            x = 30 + i * 230
            y = 120
            pygame.draw.rect(tela, arena["ceu"], (x, y, 210, 105))
            pygame.draw.rect(tela, arena["chao"], (x, y + 105, 210, 45))
            pygame.draw.circle(tela, arena["astro"], (x + 160, y + 30), 16)
            pygame.draw.circle(tela, arena["arbusto"], (x + 50, y + 105), 24)
            pygame.draw.circle(tela, arena["arbusto"], (x + 120, y + 110), 20)
            if i >= desbloqueadas:
                sombra = pygame.Surface((210, 150))
                sombra.set_alpha(200)
                tela.blit(sombra, (x, y))
                escrever(tela, "BLOQUEADA", x + 105, y + 62, 24, CINZA, True)
            if i == estado["arena"]:
                pygame.draw.rect(tela, AMARELO, (x, y, 210, 150), 4)
            escrever(tela, arena["nome"], x + 105, y + 160, 17, BRANCO, True)
            if contra_boss:
                escrever(tela, "Nível " + str(i + 1) + " - " + arena["dificuldade"], x + 105, y + 186, 15, AMARELO)
                escrever(tela, arena["boss"]["nome"], x + 105, y + 208, 15, BRANCO)
        escrever(tela, ARENAS[estado["arena"]]["descricao"], LARGURA // 2, 370, 18)
        escrever(tela, mensagem, LARGURA // 2, 420, 18, VERMELHO)
        pygame.display.flip()
        relogio.tick(FPS)


def confirmar(tela, texto1, texto2, nome_arena):
    relogio = pygame.time.Clock()
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                    return "avancar"
                elif evento.key == pygame.K_ESCAPE:
                    return "voltar"
        tela.fill(COR_FUNDO)
        escrever(tela, "TUDO PRONTO?", LARGURA // 2, 20, 30, AMARELO, True)
        escrever(tela, "ENTER começa a luta  |  ESC volta", LARGURA // 2, 60, 16)
        escrever(tela, texto1, LARGURA // 2, 140, 28, AMARELO, True)
        escrever(tela, "VS", LARGURA // 2, 200, 36, BRANCO, True)
        escrever(tela, texto2, LARGURA // 2, 265, 28, AZUL, True)
        escrever(tela, nome_arena, LARGURA // 2, 350, 22, AMARELO)
        pygame.display.flip()
        relogio.tick(FPS)


def texto_jogador(numero, dados):
    return "Jogador " + str(numero) + ": " + dados["nome"] + " (" + CLAS[dados["cla"]]["nome"] + ")"


def dados_para_luta(dados):
    return {"cla": CLAS[dados["cla"]], "nome": dados["nome"]}


# ================================================================ Modos de jogo
def continuar_ou_recomecar(tela):
    # Se já houver progresso guardado, pergunta. Devolve False se o jogador voltar.
    nivel = progresso.carregar_progresso()
    if nivel == 1:
        return True               # ainda não há nada para continuar
    while True:
        escolha = mostrar_menu(tela, "PROGRESSO GUARDADO", "Já desbloqueaste até à " + ARENAS[nivel - 1]["nome"],
                               ["Continuar", "Recomeçar", "Voltar"])
        if escolha == 0:
            return True
        if escolha == 1:
            certeza = mostrar_menu(tela, "RECOMEÇAR?", "Só a Arena da Névoa vai ficar desbloqueada",
                                   ["Não", "Sim, recomeçar"])
            if certeza == 1:
                progresso.recomecar_progresso()
                return True
        else:
            return False


def jogar_contra_computador(tela):
    if not continuar_ou_recomecar(tela):
        return
    j1 = {"cla": 0, "nome": ""}
    estado = {"arena": progresso.carregar_progresso() - 1}   # começa na arena mais avançada
    passo = 0     # 0 = clã, 1 = nome, 2 = arena, 3 = confirmar, 4 = luta
    while passo >= 0:
        if passo == 0:
            resultado = escolher_cla(tela, 1, j1, "")
        elif passo == 1:
            resultado = digitar_nome(tela, 1, j1, "")
        elif passo == 2:
            resultado = escolher_arena(tela, estado, progresso.carregar_progresso(), True)
        elif passo == 3:
            arena = ARENAS[estado["arena"]]
            resultado = confirmar(tela, texto_jogador(1, j1), "Boss: " + arena["boss"]["nome"], arena["nome"])
        else:
            acao = lutar(tela, dados_para_luta(j1), None, estado["arena"], True)
            if acao == "menu":
                return
            if acao == "proxima":
                estado["arena"] += 1      # luta logo contra o Boss seguinte
            elif acao == "arenas":
                passo = 2
            else:                         # "personagens"
                passo = 0
            continue

        if resultado == "avancar":
            passo += 1
        else:
            passo -= 1


def jogar_contra_jogador(tela):
    # aqui todas as arenas estão abertas e o progresso não é usado
    j1 = {"cla": 0, "nome": ""}
    j2 = {"cla": 1, "nome": ""}
    estado = {"arena": 0}
    passo = 0
    while passo >= 0:
        if passo == 0:
            resultado = escolher_cla(tela, 1, j1, "")
        elif passo == 1:
            resultado = digitar_nome(tela, 1, j1, "")
        elif passo == 2:
            resultado = escolher_cla(tela, 2, j2, texto_jogador(1, j1))
        elif passo == 3:
            resultado = digitar_nome(tela, 2, j2, texto_jogador(1, j1))
        elif passo == 4:
            resultado = escolher_arena(tela, estado, len(ARENAS), False)
        elif passo == 5:
            resultado = confirmar(tela, texto_jogador(1, j1), texto_jogador(2, j2), ARENAS[estado["arena"]]["nome"])
        else:
            acao = lutar(tela, dados_para_luta(j1), dados_para_luta(j2), estado["arena"], False)
            if acao == "menu":
                return
            passo = 0                     # escolher outros gatos
            continue

        if resultado == "avancar":
            passo += 1
        else:
            passo -= 1


# ================================================================ Controlos
def nome_da_tecla(tecla):
    nome = pygame.key.name(tecla).upper()
    if nome == "LEFT":
        return "SETA ESQ."
    if nome == "RIGHT":
        return "SETA DIR."
    if nome == "UP":
        return "SETA CIMA"
    if nome == "DOWN":
        return "SETA BAIXO"
    if nome == "RIGHT SHIFT":
        return "SHIFT DIR."
    if nome == "RIGHT CTRL":
        return "CTRL DIR."
    return nome


def tela_controlos(tela):
    relogio = pygame.time.Clock()
    acoes = [
        ("esquerda", "Mover para a esquerda"),
        ("direita", "Mover para a direita"),
        ("saltar", "Saltar"),
        ("defender", "Defender (manter, parado no chão)"),
        ("morder", "Morder"),
        ("bater", "Bater por cima"),
        ("habilidade", "Habilidade do clã"),
        ("ultimate", "Ultimate (energia cheia)"),
        ("esquiva", "Esquiva"),
    ]
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                sair_do_jogo()
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
                    return "menu"

        tela.fill(COR_FUNDO)
        escrever(tela, "CONTROLOS", LARGURA // 2, 25, 40, BRANCO, True)
        escrever(tela, "Jogador 1", 560, 105, 24, AMARELO, True, "direita")
        escrever(tela, "Jogador 2", 850, 105, 24, AZUL, True, "direita")
        for i in range(len(acoes)):
            chave, texto = acoes[i]
            y = 150 + i * 32
            escrever(tela, texto, 70, y, 22, BRANCO, False, "esquerda")
            escrever(tela, nome_da_tecla(CONTROLES_P1[chave]), 560, y, 22, BRANCO, False, "direita")
            escrever(tela, nome_da_tecla(CONTROLES_P2[chave]), 850, y, 22, BRANCO, False, "direita")
        escrever(tela, "Menus: setas ou W/S navegam | ENTER confirma | ESC volta", LARGURA // 2, 450, 18, AMARELO)
        escrever(tela, "Na luta: ESC pausa o jogo  |  Nos menus também podes usar o rato", LARGURA // 2, 474, 18, AMARELO)
        escrever(tela, "ESC ou ENTER para voltar", LARGURA // 2, 508, 16)
        pygame.display.flip()
        relogio.tick(FPS)


# ================================================================ Início
def main():
    pygame.init()
    pygame.key.start_text_input()      # permite escrever o nome do gato
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption(TITULO)
    progresso.carregar_progresso()     # cria o progresso.txt na primeira vez

    while True:
        escolha = mostrar_menu(tela, "CAT CLASH", "THE CLANS WILL FIGHT",
                               ["Jogador vs Computador", "Jogador vs Jogador", "Controlos", "Sair"])
        if escolha == 0:
            jogar_contra_computador(tela)
        elif escolha == 1:
            jogar_contra_jogador(tela)
        elif escolha == 2:
            tela_controlos(tela)
        elif escolha == 3:
            break
    pygame.quit()


if __name__ == "__main__":
    main()
