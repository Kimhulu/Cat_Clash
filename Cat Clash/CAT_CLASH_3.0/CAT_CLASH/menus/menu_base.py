"""
menus/menu_base.py — Lista de opções navegável (usada por todos os menus).

Criado para evitar código duplicado: menu principal, menu da História e
menu de pausa da Arena usam exatamente a mesma lógica de navegação.
"""
from dataclasses import dataclass
from typing import Callable, Optional

import pygame

from config import AMARELO, BRANCO, CINZA, COR_FUNDO, LARGURA
from menus.interface import desenhar_texto
from sistemas.gerenciador import Estado


@dataclass
class Opcao:
    rotulo: str
    acao: Optional[Callable[[], None]] = None
    ativa: bool = True      # opções inativas aparecem em cinza e não podem ser escolhidas
    nota: str = ""          # texto extra, ex.: "em breve"


class ListaOpcoes:
    TECLAS_CIMA = (pygame.K_UP, pygame.K_w)
    TECLAS_BAIXO = (pygame.K_DOWN, pygame.K_s)
    TECLAS_CONFIRMAR = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)

    def __init__(self, opcoes):
        self.opcoes = opcoes
        self.indice = 0
        self.reiniciar()

    def reiniciar(self):
        """Volta para a primeira opção ativa."""
        self.indice = 0
        if self.opcoes and not self.opcoes[0].ativa:
            self._mover(1)

    def _mover(self, passo):
        total = len(self.opcoes)
        for _ in range(total):
            self.indice = (self.indice + passo) % total
            if self.opcoes[self.indice].ativa:
                return

    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key in self.TECLAS_CIMA:
            self._mover(-1)
        elif evento.key in self.TECLAS_BAIXO:
            self._mover(1)
        elif evento.key in self.TECLAS_CONFIRMAR:
            opcao = self.opcoes[self.indice]
            if opcao.ativa and opcao.acao:
                opcao.acao()

    def desenhar(self, tela, y_inicial, passo=56, tamanho=32):
        for i, opcao in enumerate(self.opcoes):
            if not opcao.ativa:
                cor = CINZA
            elif i == self.indice:
                cor = AMARELO
            else:
                cor = BRANCO
            texto = opcao.rotulo + (f"  ({opcao.nota})" if opcao.nota else "")
            if i == self.indice and opcao.ativa:
                texto = f"> {texto} <"
            desenhar_texto(tela, texto, LARGURA // 2, y_inicial + i * passo, tamanho, cor, True)


class MenuLista(Estado):
    """Tela de menu simples: título, subtítulo, aviso e uma ListaOpcoes."""

    def __init__(self, jogo, titulo, opcoes, subtitulo="", aviso="", ao_voltar=None):
        super().__init__(jogo)
        self.titulo = titulo
        self.subtitulo = subtitulo
        self.aviso = aviso
        self.ao_voltar = ao_voltar  # chamada quando se aperta ESC (None = ESC não faz nada)
        self.lista = ListaOpcoes(opcoes)

    def ao_entrar(self, **dados):
        self.lista.reiniciar()

    def tratar_evento(self, evento):
        if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
            if self.ao_voltar:
                self.ao_voltar()
            return
        self.lista.tratar_evento(evento)

    def desenhar(self, tela):
        tela.fill(COR_FUNDO)
        desenhar_texto(tela, self.titulo, LARGURA // 2, 70, 56, BRANCO, True)
        if self.subtitulo:
            desenhar_texto(tela, self.subtitulo, LARGURA // 2, 140, 20, AMARELO)
        if self.aviso:
            desenhar_texto(tela, self.aviso, LARGURA // 2, 175, 17, CINZA)
        self.lista.desenhar(tela, 225)
