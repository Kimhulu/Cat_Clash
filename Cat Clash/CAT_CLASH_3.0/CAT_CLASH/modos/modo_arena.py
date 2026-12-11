"""
modos/modo_arena.py — A tela da luta do Modo Arena (interface + pausa + resultado).

As REGRAS da luta estão em sistemas/arena.py; aqui só desenhamos e
repassamos teclas. Este modo não lê nem altera nenhum dado da História.
"""
import pygame

from config import BRANCO
from menus.interface import desenhar_cenario, desenhar_escurecer, desenhar_hud, desenhar_mensagem, desenhar_texto
from menus.menu_base import ListaOpcoes, Opcao
from sistemas.arena import PartidaArena
from sistemas.gerenciador import Estado


class ModoArena(Estado):
    def __init__(self, jogo):
        super().__init__(jogo)
        self.dados_p1 = self.dados_p2 = self.arena = None
        self.partida = None
        self.pausado = False
        self._inicio_pausa = 0
        self.menu_pausa = ListaOpcoes([
            Opcao("Continuar", self._continuar),
            Opcao("Reiniciar partida", self._reiniciar),
            Opcao("Escolher outros gatos", lambda: jogo.mudar_estado("menu_arena")),
            Opcao("Menu principal", lambda: jogo.mudar_estado("menu_principal")),
        ])

    def ao_entrar(self, dados_p1, dados_p2, arena):
        self.dados_p1, self.dados_p2, self.arena = dados_p1, dados_p2, arena
        self._reiniciar()

    def _reiniciar(self):
        self.partida = PartidaArena(self.dados_p1, self.dados_p2)
        self.pausado = False
        self.menu_pausa.reiniciar()

    def _pausar(self):
        self.menu_pausa.reiniciar()
        self.pausado = True
        self._inicio_pausa = pygame.time.get_ticks()

    def _continuar(self):
        """Despausa e compensa o tempo parado (para golpes em andamento não "vencerem")."""
        if self.pausado:
            self.partida.deslocar_tempo(pygame.time.get_ticks() - self._inicio_pausa)
        self.pausado = False

    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if self.partida.terminada:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._reiniciar()  # revanche, com os mesmos gatos
            elif evento.key == pygame.K_ESCAPE:
                self.jogo.mudar_estado("menu_principal")
        elif self.pausado:
            if evento.key == pygame.K_ESCAPE:
                self._continuar()
            else:
                self.menu_pausa.tratar_evento(evento)
        elif evento.key == pygame.K_ESCAPE:
            self._pausar()
        else:
            self.partida.tratar_tecla(evento.key, pygame.time.get_ticks())

    def atualizar(self, agora):
        if not self.pausado:
            self.partida.atualizar(pygame.key.get_pressed(), agora)

    def desenhar(self, tela):
        agora = pygame.time.get_ticks()
        desenhar_cenario(tela, self.arena)
        self.partida.jogador1.desenhar(tela, agora)
        self.partida.jogador2.desenhar(tela, agora)
        desenhar_hud(tela, self.partida, self.arena)

        if self.partida.terminada:
            vencedor = self.partida.vencedor
            titulo = f"{vencedor.nome} venceu!" if vencedor else "Empate!"
            desenhar_mensagem(tela, titulo, "ENTER: revanche  |  ESC: menu principal")
        elif self.pausado:
            desenhar_escurecer(tela)
            desenhar_texto(tela, "PAUSADO", 480, 130, 40, BRANCO, True)
            self.menu_pausa.desenhar(tela, 205, passo=50, tamanho=28)
