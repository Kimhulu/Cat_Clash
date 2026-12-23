# classes/gato.py - o gato (os dois jogadores usam esta mesma classe)
import pygame
from config import (ATAQUES, ATRITO_EMPURRAO, CHAO, CINZA, COR_FLASH, BRANCO, AMARELO,
                    ENERGIA_MAXIMA, FORCA_PULO, GRAVIDADE, LARGURA, PRETO)


def desenhar_gato(tela, rect, olhando, cla, branco=False):
    # Desenha o gato com formas simples (arte provisória).
    # olhando: 1 = olha para a direita, -1 = olha para a esquerda
    cor = COR_FLASH if branco else cla["cor"]
    cor2 = COR_FLASH if branco else cla["cor_secundaria"]

    # cauda (fica do lado oposto ao da cabeça)
    if olhando == 1:
        costas = rect.left
    else:
        costas = rect.right
    pygame.draw.line(tela, cor, (costas + 8 * olhando, rect.centery),
                     (costas - 17 * olhando, rect.centery - 17), 7)

    # corpo e peito
    pygame.draw.ellipse(tela, cor, rect)
    peito = pygame.Rect(0, 0, 30, 22)
    peito.center = (rect.centerx + olhando * 14, rect.centery + 10)
    pygame.draw.ellipse(tela, cor2, peito)

    # cabeça, orelhas, focinho e olho
    cx = rect.centerx + olhando * 30
    cy = rect.y + 13
    pygame.draw.circle(tela, cor, (cx, cy), 20)
    pygame.draw.polygon(tela, cor, [(cx - 12, cy - 12), (cx - 17, cy - 29), (cx - 3, cy - 18)])
    pygame.draw.polygon(tela, cor, [(cx + 8, cy - 17), (cx + 19, cy - 29), (cx + 20, cy - 8)])
    pygame.draw.circle(tela, cor2, (cx + olhando * 10, cy + 6), 8)
    pygame.draw.circle(tela, cla["cor_olhos"], (cx + olhando * 7, cy - 3), 4)
    pygame.draw.circle(tela, PRETO, (cx + olhando * 7, cy - 3), 2)


class Gato:
    def __init__(self, x, cla, nome, numero, teclas):
        self.cla = cla          # dicionário do clã (vem do personagens.json)
        self.nome = nome        # nome que o jogador digitou
        self.numero = numero    # 1 ou 2
        self.teclas = teclas    # teclas deste jogador

        self.vida_max = cla["vida"]
        self.vida = self.vida_max
        self.velocidade = cla["velocidade"]
        self.forca = cla["forca"]
        self.energia = 0

        self.rect = pygame.Rect(x, CHAO - 48, 76, 48)
        self.vel_y = 0
        self.empurrao = 0
        self.no_chao = True
        if numero == 1:
            self.olhando = 1
        else:
            self.olhando = -1

        # estado: "livre", "atacando", "defendendo" ou "atordoado"
        self.estado = "livre"
        self.ataque = None        # "morder" ou "bater" enquanto estiver atacando
        self.tempo_golpe = 0      # quadros desde que o golpe começou
        self.tempo_atordoado = 0  # quadros que faltam para o atordoamento acabar
        self.acertou = False      # o golpe atual já acertou alguém?
        self.piscar = 0           # quadros piscando em branco depois de levar dano

    def fase_do_golpe(self):
        # devolve "preparacao", "ativo", "recuperacao" ou None (se não está atacando)
        if self.estado != "atacando":
            return None
        dados = ATAQUES[self.ataque]
        if self.tempo_golpe < dados["preparacao"]:
            return "preparacao"
        if self.tempo_golpe < dados["preparacao"] + dados["ativo"]:
            return "ativo"
        return "recuperacao"

    def comecar_golpe(self, nome_do_ataque):
        # só dá para atacar quando está livre
        if self.estado == "livre":
            self.estado = "atacando"
            self.ataque = nome_do_ataque
            self.tempo_golpe = 0
            self.acertou = False

    def area_do_golpe(self):
        # retângulo onde a pata acerta (fica na frente do gato)
        if self.estado != "atacando":
            return None
        dados = ATAQUES[self.ataque]
        y = self.rect.y + dados["y"]
        if self.olhando == 1:
            return pygame.Rect(self.rect.right, y, dados["alcance"], dados["altura"])
        return pygame.Rect(self.rect.left - dados["alcance"], y, dados["alcance"], dados["altura"])

    def atordoar(self, quadros):
        self.estado = "atordoado"
        self.ataque = None
        self.tempo_atordoado = quadros

    def ganhar_energia(self, valor):
        self.energia = min(ENERGIA_MAXIMA, self.energia + valor)

    def olhar_para(self, outro):
        # vira de frente para o adversário (menos no meio de um golpe)
        if self.estado == "atacando" or self.estado == "atordoado":
            return
        if outro.rect.centerx >= self.rect.centerx:
            self.olhando = 1
        else:
            self.olhando = -1

    def manter_na_tela(self):
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > LARGURA:
            self.rect.right = LARGURA

    def atualizar(self, teclas):
        # 1) o tempo passa: golpe ou atordoamento podem acabar
        if self.estado == "atacando":
            self.tempo_golpe += 1
            dados = ATAQUES[self.ataque]
            if self.tempo_golpe >= dados["preparacao"] + dados["ativo"] + dados["recuperacao"]:
                self.estado = "livre"
                self.ataque = None
        elif self.estado == "atordoado":
            self.tempo_atordoado -= 1
            if self.tempo_atordoado <= 0:
                self.estado = "livre"
        if self.piscar > 0:
            self.piscar -= 1

        # 2) defender (só vale parado e no chão)
        if self.estado == "livre" or self.estado == "defendendo":
            if teclas[self.teclas["defender"]] and self.no_chao:
                self.estado = "defendendo"
            else:
                self.estado = "livre"

        # 3) andar e pular (só quando está livre)
        if self.estado == "livre":
            if teclas[self.teclas["esquerda"]]:
                self.rect.x -= self.velocidade
            if teclas[self.teclas["direita"]]:
                self.rect.x += self.velocidade
            if teclas[self.teclas["saltar"]] and self.no_chao:
                self.vel_y = FORCA_PULO
                self.no_chao = False

        # 4) empurrão (vem de um golpe que o gato levou)
        self.rect.x += int(self.empurrao)
        self.empurrao = self.empurrao * ATRITO_EMPURRAO
        if abs(self.empurrao) < 0.5:
            self.empurrao = 0

        # 5) gravidade
        self.vel_y += GRAVIDADE
        self.rect.y += int(self.vel_y)
        if self.rect.bottom >= CHAO:
            self.rect.bottom = CHAO
            self.vel_y = 0
            self.no_chao = True
        else:
            self.no_chao = False

        self.manter_na_tela()

    def desenhar(self, tela):
        desenhar_gato(tela, self.rect, self.olhando, self.cla, self.piscar > 0)

        # contorno do golpe: cinza na preparação, branco quando está acertando
        fase = self.fase_do_golpe()
        if fase == "preparacao":
            pygame.draw.rect(tela, CINZA, self.area_do_golpe(), 1, border_radius=8)
        elif fase == "ativo":
            pygame.draw.rect(tela, BRANCO, self.area_do_golpe(), 3, border_radius=8)

        if self.estado == "defendendo":
            pygame.draw.circle(tela, (100, 190, 230), self.rect.center, 43, 3)
        if self.estado == "atordoado":
            for i in range(3):
                pygame.draw.circle(tela, AMARELO, (self.rect.centerx + (i - 1) * 16, self.rect.y - 32), 4)
