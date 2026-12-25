# jogadores.py - os 4 clãs, os controlos, a classe Gato e as habilidades
import pygame
from combate import (AMARELO, ATAQUES, ATRITO_EMPURRAO, BRANCO, CHAO, CINZA, COR_FLASH,
                     ENERGIA_MAXIMA, ESQUIVA, FORCA_PULO, GRAVIDADE, HABILIDADE_DO_CLA,
                     LARGURA, PRETO, VERMELHO)

# os quatro clãs
CLAS = [
    {
        "id": "nevoa",
        "nome": "Clã da Névoa",
        "descricao": "Gatos rápidos e ágeis, mestres em evitar golpes. Resistem pouco em lutas longas.",
        "cor": [
            35,
            35,
            40
        ],
        "cor_secundaria": [
            240,
            240,
            235
        ],
        "cor_olhos": [
            225,
            200,
            90
        ],
        "vida": 90,
        "velocidade": 11,
        "forca": 0.9,
        "habilidade": {
            "nome": "PASSOS FANTASMAS",
            "descricao": "Esquiva rápida que deixa um rastro de névoa. Não causa dano."
        }
    },
    {
        "id": "tempestade",
        "nome": "Clã da Tempestade",
        "descricao": "Gatos robustos e teimosos, de golpes pesados. São lentos para se mover.",
        "cor": [
            140,
            95,
            60
        ],
        "cor_secundaria": [
            240,
            235,
            225
        ],
        "cor_olhos": [
            215,
            170,
            70
        ],
        "vida": 125,
        "velocidade": 8,
        "forca": 1.25,
        "habilidade": {
            "nome": "INVESTIDA TROVEJANTE",
            "descricao": "Investida poderosa que empurra o adversário e pode interromper seu ataque."
        }
    },
    {
        "id": "sol",
        "nome": "Clã do Sol",
        "descricao": "Gatos equilibrados e versáteis, bons em se adaptar ao adversário.",
        "cor": [
            225,
            130,
            50
        ],
        "cor_secundaria": [
            245,
            240,
            230
        ],
        "cor_olhos": [
            235,
            195,
            60
        ],
        "vida": 105,
        "velocidade": 9,
        "forca": 1.0,
        "habilidade": {
            "nome": "REFLEXO SOLAR",
            "descricao": "Postura defensiva que pode contra-atacar se o adversário acertar o momento."
        }
    },
    {
        "id": "sombra",
        "nome": "Clã da Sombra",
        "descricao": "Gatos estratégicos que antecipam padrões e atacam de surpresa. Sofrem com golpes pesados.",
        "cor": [
            30,
            30,
            36
        ],
        "cor_secundaria": [
            62,
            62,
            78
        ],
        "cor_olhos": [
            90,
            200,
            110
        ],
        "vida": 95,
        "velocidade": 10,
        "forca": 1.0,
        "habilidade": {
            "nome": "EMBOSCADA",
            "descricao": "Sombra ilusória que leva o gato para perto do adversário, com preparação visível."
        }
    }
]

# teclas de cada jogador (nenhuma se repete)
CONTROLES_P1 = {
    "esquerda": pygame.K_a,
    "direita": pygame.K_d,
    "saltar": pygame.K_w,
    "defender": pygame.K_s,
    "morder": pygame.K_f,
    "bater": pygame.K_g,
    "habilidade": pygame.K_h,
    "ultimate": pygame.K_r,
    "esquiva": pygame.K_q,
}
CONTROLES_P2 = {
    "esquerda": pygame.K_LEFT,
    "direita": pygame.K_RIGHT,
    "saltar": pygame.K_UP,
    "defender": pygame.K_DOWN,
    "morder": pygame.K_COMMA,
    "bater": pygame.K_PERIOD,
    "habilidade": pygame.K_SLASH,
    "ultimate": pygame.K_RSHIFT,
    "esquiva": pygame.K_RALT,     # Alt Gr
}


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

        # estado: "livre", "atacando", "defendendo", "atordoado", "esquivando" ou "agarrado"
        self.estado = "livre"
        self.ataque = None        # "morder" ou "bater" enquanto estiver atacando
        self.tempo_golpe = 0      # quadros desde que o golpe começou
        self.tempo_atordoado = 0  # quadros que faltam para o atordoamento acabar
        self.acertou = False      # o golpe atual já acertou alguém?
        self.piscar = 0           # quadros piscando em branco depois de levar dano

        self.cooldown_esquiva = 0      # quadros até poder esquivar de novo
        self.cooldown_habilidade = 0   # quadros até poder usar a habilidade do clã de novo
        self.tempo_esquiva = 0
        self.dir_esquiva = 1
        self.tempo_agarrado = 0   # quadros que faltam para o gato agarrado se soltar
        self.agarrou = False      # (ultimate) já agarrou o adversário?
        self.combo = 0            # quantos golpes seguidos este gato levou, atordoado
        self.combo_dano = 0       # vida que o combo já tirou
        self.destino_x = 0        # (Emboscada) onde o gato vai aparecer
        self.trilha = []          # (Passos Fantasmas) posições do rastro de névoa

        # usados só pelos Bosses (ver arenas.py)
        self.ia_espera = 0
        self.ia_acao = "parado"
        self.ia_reagiu = False   # o Boss já reagiu ao golpe atual do adversário?
        self.ia_contra = False   # o Boss já tentou contra-atacar este golpe?
        self.ia_combo = 0        # último golpe do combo que o Boss já avaliou
        self.boss = False        # é um Boss? (só muda o que aparece no ecrã)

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
        # só dá para atacar quando está livre. Devolve True se o golpe começou.
        if self.estado != "livre":
            return False
        if nome_do_ataque == "ultimate":
            if self.energia < ENERGIA_MAXIMA:
                return False
            self.energia = 0     # usar o ultimate gasta toda a energia
        self.estado = "atacando"
        self.ataque = nome_do_ataque
        self.tempo_golpe = 0
        self.acertou = False
        self.agarrou = False
        return True

    def esquivar(self, direcao):
        # direcao: 1 = para a direita, -1 = para a esquerda
        if self.estado != "livre" or self.cooldown_esquiva > 0:
            return False
        self.estado = "esquivando"
        self.tempo_esquiva = ESQUIVA["duracao"]
        self.dir_esquiva = direcao
        self.cooldown_esquiva = ESQUIVA["recarga"]
        return True

    def invulneravel(self):
        # durante a esquiva (e na corrida dos Passos Fantasmas) nenhum golpe acerta
        if self.estado == "esquivando":
            return True
        if self.estado == "atacando" and self.ataque == "passos_fantasmas" and self.fase_do_golpe() == "ativo":
            return True
        return False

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
        self.agarrou = False
        self.trilha = []
        self.tempo_atordoado = quadros

    def ganhar_energia(self, valor):
        self.energia = min(ENERGIA_MAXIMA, self.energia + valor)

    def olhar_para(self, outro):
        # vira de frente para o adversário (menos no meio de um golpe)
        if self.estado in ("atacando", "atordoado", "esquivando", "agarrado"):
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
        # 1) o tempo passa: recargas diminuem e golpes/atordoamentos podem acabar
        if self.cooldown_esquiva > 0:
            self.cooldown_esquiva -= 1
        if self.cooldown_habilidade > 0:
            self.cooldown_habilidade -= 1
        if self.piscar > 0:
            self.piscar -= 1

        if self.estado == "atacando":
            self.tempo_golpe += 1
            dados = ATAQUES[self.ataque]
            if self.tempo_golpe >= dados["preparacao"] + dados["ativo"] + dados["recuperacao"]:
                self.estado = "livre"
                self.ataque = None
                self.agarrou = False
                self.trilha = []
        elif self.estado == "atordoado":
            self.tempo_atordoado -= 1
            if self.tempo_atordoado <= 0:
                self.estado = "livre"
                self.combo = 0
                self.combo_dano = 0
        elif self.estado == "esquivando":
            self.rect.x += self.dir_esquiva * ESQUIVA["velocidade"]
            self.tempo_esquiva -= 1
            if self.tempo_esquiva <= 0:
                self.estado = "livre"
        elif self.estado == "agarrado":
            self.tempo_agarrado -= 1
            if self.tempo_agarrado <= 0:
                self.estado = "livre"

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

    # ---------- habilidades dos clãs ----------
    #   Névoa -> Passos Fantasmas          Tempestade -> Investida Trovejante
    #   Sol -> Reflexo Solar (regra em combate.py)     Sombra -> Emboscada
    def calcular_destino(self, outro):
        # posição "atrás" do adversário; se não couber no ecrã, aparece à frente
        if outro.rect.centerx >= self.rect.centerx:
            x = outro.rect.right + 5
            if x + 76 > LARGURA:
                x = outro.rect.left - 5 - 76
        else:
            x = outro.rect.left - 5 - 76
            if x < 0:
                x = outro.rect.right + 5
        return x

    def comecar_habilidade(self, outro):
        # Devolve True se a habilidade começou (precisa estar livre e sem recarga).
        if self.estado != "livre" or self.cooldown_habilidade > 0:
            return False
        nome = HABILIDADE_DO_CLA[self.cla["id"]]
        self.comecar_golpe(nome)
        self.cooldown_habilidade = ATAQUES[nome]["recarga"]
        if nome == "emboscada":
            self.destino_x = self.calcular_destino(outro)
        if nome == "passos_fantasmas":
            self.trilha = []
        return True


    def atualizar_habilidade(self, outro):
        # chamada a cada quadro: faz o movimento próprio de cada habilidade
        if self.estado != "atacando":
            return
        dados = ATAQUES[self.ataque]
        fase = self.fase_do_golpe()

        if self.ataque == "passos_fantasmas" and fase == "ativo":
            self.trilha.append(self.rect.center)
            self.trilha = self.trilha[-7:]
            self.rect.x += self.olhando * dados["velocidade"]
        elif self.ataque == "investida" and fase == "ativo" and not self.acertou:
            self.rect.x += self.olhando * dados["velocidade"]
        elif self.ataque == "emboscada" and self.tempo_golpe == dados["preparacao"]:
            self.rect.x = self.destino_x            # aparece no lugar da sombra
            if outro.rect.centerx >= self.rect.centerx:
                self.olhando = 1
            else:
                self.olhando = -1
        self.manter_na_tela()

    def desenhar(self, tela):
        # rastro de névoa dos Passos Fantasmas (desenhado atrás do gato)
        for i in range(len(self.trilha)):
            pygame.draw.circle(tela, (190, 200, 212), self.trilha[i], 6 + i * 2)

        # sombra da Emboscada: mostra onde o gato vai aparecer
        if self.estado == "atacando" and self.ataque == "emboscada" and self.fase_do_golpe() == "preparacao":
            pygame.draw.ellipse(tela, (12, 12, 18), (self.destino_x, CHAO - 18, 76, 22))

        desenhar_gato(tela, self.rect, self.olhando, self.cla, self.piscar > 0)

        # contorno do golpe: cinza na preparação (vermelho no ultimate), branco quando está acertando
        fase = self.fase_do_golpe()
        if fase is not None and ATAQUES[self.ataque]["alcance"] > 0:
            if fase == "preparacao":
                if self.ataque == "ultimate":
                    pygame.draw.rect(tela, VERMELHO, self.area_do_golpe(), 3, border_radius=8)
                else:
                    pygame.draw.rect(tela, CINZA, self.area_do_golpe(), 1, border_radius=8)
            elif fase == "ativo":
                pygame.draw.rect(tela, BRANCO, self.area_do_golpe(), 3, border_radius=8)

        if self.estado == "atacando" and self.ataque == "reflexo" and fase == "ativo":
            pygame.draw.circle(tela, AMARELO, self.rect.center, 52, 4)   # postura do Reflexo Solar
        if self.estado == "defendendo":
            pygame.draw.circle(tela, (100, 190, 230), self.rect.center, 43, 3)
        if self.estado == "esquivando":
            for i in range(3):   # riscos de velocidade atrás do gato
                x = self.rect.centerx - self.dir_esquiva * (30 + i * 14)
                pygame.draw.line(tela, BRANCO, (x, self.rect.y + 10 + i * 14), (x - self.dir_esquiva * 22, self.rect.y + 10 + i * 14), 3)
        if self.estado == "atordoado":
            for i in range(3):
                pygame.draw.circle(tela, AMARELO, (self.rect.centerx + (i - 1) * 16, self.rect.y - 32), 4)
