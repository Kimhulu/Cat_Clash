"""
classes/gato.py — O gato: dados, estado de combate, física e desenho PROVISÓRIO.

CONCEITO — MÁQUINA DE ESTADOS: em cada instante o gato está em UM estado,
e cada estado define o que ele pode fazer:

    LIVRE       anda, salta, defende, começa um ataque
    ATACANDO    preso ao golpe (preparação -> ativo -> recuperação)
    DEFENDENDO  parado no chão, recebe pouco dano
    ATORDOADO   levou um golpe e não pode agir por um instante
    VITORIA / DERROTA   fim da partida

O nome ('nome') é digitado pelo jogador e é independente do clã ('cla').
O desenho aqui usa formas simples (placeholder), substituível pela arte final.
"""
import pygame

from classes.ataque import FaseAtaque, criar_hitbox
from config import (
    ATRITO_KNOCKBACK, BRANCO, CHAO_Y, CINZA, COR_FLASH, COR_P1, COR_P2, AMARELO,
    DURACAO_EFEITO_DANO, ENERGIA_MAXIMA, FORCA_SALTO, GATO_ALTURA, GATO_LARGURA,
    GRAVIDADE, INVULNERABILIDADE_POS_ATORDOAMENTO, PRETO,
)
from sistemas.recursos import carregar_fonte

_NUNCA = -10**9  # "ainda não aconteceu"


class EstadoGato:
    LIVRE = "livre"
    ATACANDO = "atacando"
    DEFENDENDO = "defendendo"
    ATORDOADO = "atordoado"
    VITORIA = "vitoria"
    DERROTA = "derrota"


def desenhar_gato(tela, rect, direcao, cla, brilho=False):
    """
    Desenha o gato (placeholder). 'direcao' é 1 (olhando para a direita) ou
    -1 (esquerda). 'brilho' pinta o gato de branco (efeito de dano).
    Também é usada pela tela de seleção, para não duplicar código.
    """
    cor = COR_FLASH if brilho else cla["cor"]
    cor_sec = COR_FLASH if brilho else cla["cor_secundaria"]

    # Cauda: sai das costas (lado oposto ao da cabeça).
    costas = rect.left if direcao > 0 else rect.right
    inicio = (costas + 8 * direcao, rect.centery)
    fim = (costas - 17 * direcao, rect.centery - 17)
    pygame.draw.line(tela, cor, inicio, fim, 7)

    # Corpo e peito.
    pygame.draw.ellipse(tela, cor, rect)
    peito = pygame.Rect(0, 0, 30, 22)
    peito.center = (rect.centerx + direcao * 14, rect.centery + 10)
    pygame.draw.ellipse(tela, cor_sec, peito)

    # Cabeça, orelhas, focinho e olho.
    cx, cy = rect.centerx + direcao * 30, rect.y + 13
    pygame.draw.circle(tela, cor, (cx, cy), 20)
    pygame.draw.polygon(tela, cor, [(cx - 12, cy - 12), (cx - 17, cy - 29), (cx - 3, cy - 18)])
    pygame.draw.polygon(tela, cor, [(cx + 8, cy - 17), (cx + 19, cy - 29), (cx + 20, cy - 8)])
    pygame.draw.circle(tela, cor_sec, (cx + direcao * 10, cy + 6), 8)
    olho = (cx + direcao * 7, cy - 3)
    pygame.draw.circle(tela, cla["cor_olhos"], olho, 4)
    pygame.draw.circle(tela, PRETO, olho, 2)


class Gato:
    def __init__(self, x, y, cla, nome, numero):
        """
        cla    = dicionário do clã (vem de dados/personagens.json)
        nome   = nome digitado pelo jogador
        numero = 1 ou 2 (identifica o jogador)
        """
        self.cla = cla
        self.nome = nome
        self.numero = numero
        self.vida_maxima = cla["vida"]
        self.vida = self.vida_maxima
        self.velocidade = cla["velocidade"]
        self.forca = cla["forca"]
        self.energia = 0
        self.rect = pygame.Rect(x, y, GATO_LARGURA, GATO_ALTURA)
        self.vel_y = 0
        self.vel_x = 0  # empurrão (knockback)
        self.no_chao = False
        self.direcao = 1 if numero == 1 else -1

        self.estado = EstadoGato.LIVRE
        self.ataque_atual = None
        self.inicio_ataque = _NUNCA
        self.ataque_acertou = False
        self.fim_atordoamento = _NUNCA
        self.invulneravel_ate = _NUNCA
        self.ultimo_dano = _NUNCA

    # ------------------------------------------------------------ Consultas
    @property
    def vivo(self):
        return self.vida > 0

    @property
    def defendendo(self):
        return self.estado == EstadoGato.DEFENDENDO

    @property
    def cor_marcador(self):
        return COR_P1 if self.numero == 1 else COR_P2

    def fase_ataque(self, agora):
        """Fase do golpe em andamento (ou None se não estiver atacando)."""
        if self.estado != EstadoGato.ATACANDO or self.ataque_atual is None:
            return None
        decorrido = agora - self.inicio_ataque
        if decorrido < self.ataque_atual.preparacao:
            return FaseAtaque.PREPARACAO
        if decorrido < self.ataque_atual.preparacao + self.ataque_atual.ativo:
            return FaseAtaque.ATIVO
        return FaseAtaque.RECUPERACAO

    def vulneravel(self, agora):
        """Atordoado pode ser atingido de novo (combos); depois do atordoamento há uma folga."""
        if not self.vivo:
            return False
        return self.estado == EstadoGato.ATORDOADO or agora >= self.invulneravel_ate

    # --------------------------------------------------------------- Ações
    def iniciar_ataque(self, ataque, agora):
        """Só é possível atacar estando LIVRE. Devolve True se o golpe começou."""
        if not self.vivo or self.estado != EstadoGato.LIVRE:
            return False
        self.estado = EstadoGato.ATACANDO
        self.ataque_atual = ataque
        self.inicio_ataque = agora
        self.ataque_acertou = False
        return True

    def atualizar_estado(self, agora):
        """Encerra golpes e atordoamentos cujo tempo acabou."""
        if self.estado == EstadoGato.ATACANDO:
            if agora - self.inicio_ataque >= self.ataque_atual.duracao_total:
                self.estado = EstadoGato.LIVRE
                self.ataque_atual = None
        elif self.estado == EstadoGato.ATORDOADO and agora >= self.fim_atordoamento:
            self.estado = EstadoGato.LIVRE

    def atordoar(self, agora, duracao):
        """Interrompe o que o gato fazia e o deixa sem agir por 'duracao' ms."""
        self.estado = EstadoGato.ATORDOADO
        self.ataque_atual = None
        self.fim_atordoamento = agora + duracao
        self.invulneravel_ate = max(
            self.invulneravel_ate, self.fim_atordoamento + INVULNERABILIDADE_POS_ATORDOAMENTO
        )

    def receber_dano(self, dano, agora):
        self.vida = max(0, self.vida - dano)
        self.ultimo_dano = agora

    def ganhar_energia(self, valor):
        self.energia = max(0, min(ENERGIA_MAXIMA, self.energia + valor))

    def empurrar(self, velocidade):
        self.vel_x = velocidade

    def voltar_para(self, alvo):
        """Vira o gato de frente para o adversário (não vira no meio de um golpe)."""
        if self.estado in (EstadoGato.ATACANDO, EstadoGato.ATORDOADO):
            return
        self.direcao = 1 if alvo.rect.centerx >= self.rect.centerx else -1

    def deslocar_tempo(self, delta):
        """Usado ao despausar: empurra os cronômetros para a frente pelo tempo pausado."""
        self.inicio_ataque += delta
        self.fim_atordoamento += delta
        self.invulneravel_ate += delta
        self.ultimo_dano += delta

    # ---------------------------------------------------------- Física
    def aplicar_gravidade(self):
        self.vel_y += GRAVIDADE
        self.rect.y += int(self.vel_y)
        if self.rect.bottom >= CHAO_Y:
            self.rect.bottom = CHAO_Y
            self.vel_y = 0
            self.no_chao = True
        else:
            self.no_chao = False

    def aplicar_knockback(self):
        self.rect.x += int(self.vel_x)
        self.vel_x *= ATRITO_KNOCKBACK
        if abs(self.vel_x) < 0.5:
            self.vel_x = 0

    def atualizar_fisica(self):
        self.aplicar_knockback()
        self.aplicar_gravidade()

    def saltar(self):
        if self.no_chao:
            self.vel_y = FORCA_SALTO
            self.no_chao = False

    # ---------------------------------------------------------- Desenho
    def desenhar(self, tela, agora):
        piscando_dano = agora - self.ultimo_dano < DURACAO_EFEITO_DANO
        sumido = (
            self.vivo
            and self.estado != EstadoGato.ATORDOADO
            and agora < self.invulneravel_ate
            and (agora // 70) % 2 == 0
            and not piscando_dano
        )
        if not sumido:
            desenhar_gato(tela, self.rect, self.direcao, self.cla, brilho=piscando_dano)

        # Golpe: contorno cinza na preparação (avisa o adversário), branco quando ativo.
        fase = self.fase_ataque(agora)
        if fase in (FaseAtaque.PREPARACAO, FaseAtaque.ATIVO):
            hitbox = criar_hitbox(self)
            if fase == FaseAtaque.PREPARACAO:
                pygame.draw.rect(tela, CINZA, hitbox, 1, border_radius=8)
            else:
                pygame.draw.rect(tela, BRANCO, hitbox, 3, border_radius=8)

        if self.defendendo:
            pygame.draw.circle(tela, (100, 190, 230), self.rect.center, 43, 3)
        if self.estado == EstadoGato.ATORDOADO:
            for i in range(3):
                deslocamento = abs((agora // 120 + i) % 4 - 2) * 2
                pygame.draw.circle(tela, AMARELO, (self.rect.centerx + (i - 1) * 16, self.rect.y - 32 + deslocamento), 4)

        # Identificação: "P1 Nome" na cor do jogador (distingue gatos iguais).
        fonte = carregar_fonte(16, True)
        etiqueta = fonte.render(f"P{self.numero} {self.nome}", True, self.cor_marcador)
        tela.blit(etiqueta, (self.rect.centerx - etiqueta.get_width() // 2, self.rect.y - 54))
