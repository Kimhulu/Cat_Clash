"""
sistemas/gerenciador.py — O "esqueleto" do jogo: ciclo principal e estados.

CONCEITOS PARA INICIANTES
-------------------------
* Ciclo principal (game loop): um 'while' que repete 60 vezes por segundo:
      1) ler eventos (teclas, fechar janela)
      2) atualizar a lógica
      3) desenhar a tela
* Estado: cada "tela" do jogo (menu, seleção, luta...) é um Estado. Só um
  estado fica ativo por vez. Para trocar de tela, chamamos
  jogo.mudar_estado("nome_do_estado").

Este arquivo NÃO importa menus nem modos (quem os registra é o main.py);
assim evitamos importações circulares.
"""
import pygame

from config import ALTURA, FPS, LARGURA, TITULO


class Estado:
    """Classe-base de qualquer tela. Cada tela sobrescreve o que precisar."""

    def __init__(self, jogo):
        self.jogo = jogo

    def ao_entrar(self, **dados):
        """Chamado quando a tela passa a ser a ativa."""

    def ao_sair(self):
        """Chamado quando a tela deixa de ser a ativa."""

    def tratar_evento(self, evento):
        """Recebe UM evento do pygame (tecla pressionada etc.)."""

    def atualizar(self, agora):
        """Atualiza a lógica. 'agora' = milissegundos desde o início do jogo."""

    def desenhar(self, tela):
        """Desenha a tela."""


class Jogo:
    """Cria a janela, guarda os estados e executa o ciclo principal."""

    def __init__(self):
        pygame.init()
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption(TITULO)
        self.relogio = pygame.time.Clock()
        self.rodando = True
        self._estados = {}
        self._estado_atual = None

    def registrar(self, nome, estado):
        self._estados[nome] = estado

    def mudar_estado(self, nome, **dados):
        if nome not in self._estados:
            raise KeyError(f"Estado desconhecido: '{nome}'")
        if self._estado_atual is not None:
            self._estado_atual.ao_sair()
        self._estado_atual = self._estados[nome]
        self._estado_atual.ao_entrar(**dados)

    def sair(self):
        self.rodando = False

    def executar(self):
        if self._estado_atual is None:
            raise RuntimeError("Nenhum estado inicial. Use mudar_estado() antes de executar().")
        while self.rodando:
            agora = pygame.time.get_ticks()
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.sair()
                else:
                    self._estado_atual.tratar_evento(evento)
            self._estado_atual.atualizar(agora)
            self._estado_atual.desenhar(self.tela)
            pygame.display.flip()
            self.relogio.tick(FPS)
        pygame.quit()
