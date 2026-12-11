"""
menus/menu_arena.py — Preparação da partida do Modo Arena.

Passos (cada jogador escolhe na sua vez, no mesmo teclado):
    0  Jogador 1 escolhe o clã        3  Jogador 2 digita o nome
    1  Jogador 1 digita o nome        4  Escolha da arena
    2  Jogador 2 escolhe o clã        5  Confirmação e início

Os dois jogadores podem escolher o mesmo clã; eles se distinguem pelo nome,
pela marcação P1/P2 e pelo lado da barra de vida.
"""
import pygame

from config import AMARELO, BRANCO, CINZA, COR_FUNDO, COR_P1, COR_P2, LARGURA, VERMELHO
from menus.interface import desenhar_paragrafo, desenhar_texto
from menus.selecao_personagens import (
    CampoNome, desenhar_campo_nome, desenhar_cartoes_arenas, desenhar_cartoes_clas,
)
from sistemas.arena import carregar_arenas
from sistemas.gerenciador import Estado
from sistemas.selecao import carregar_clas

(PASSO_CLA_P1, PASSO_NOME_P1, PASSO_CLA_P2, PASSO_NOME_P2, PASSO_ARENA, PASSO_CONFIRMAR) = range(6)

_ESQUERDA = (pygame.K_LEFT, pygame.K_a)
_DIREITA = (pygame.K_RIGHT, pygame.K_d)
_CONFIRMAR = (pygame.K_RETURN, pygame.K_KP_ENTER)


class MenuArena(Estado):
    def __init__(self, jogo):
        super().__init__(jogo)
        self.clas = carregar_clas()
        self.arenas = carregar_arenas()
        self._reiniciar()

    # ------------------------------------------------------------ Estado
    def _reiniciar(self):
        self.passo = PASSO_CLA_P1
        self.indices_cla = [0, 1 % len(self.clas)]
        self.campos = [CampoNome(), CampoNome()]
        self.indice_arena = 0
        self.mensagem = ""

    def ao_entrar(self, **dados):
        self._reiniciar()
        pygame.key.start_text_input()

    def ao_sair(self):
        pygame.key.stop_text_input()

    # ------------------------------------------------------- Auxiliares
    def _jogador_atual(self):
        """0 = Jogador 1, 1 = Jogador 2."""
        return 0 if self.passo in (PASSO_CLA_P1, PASSO_NOME_P1) else 1

    def _cor_atual(self):
        return COR_P1 if self._jogador_atual() == 0 else COR_P2

    def _voltar(self):
        self.mensagem = ""
        if self.passo == PASSO_CLA_P1:
            self.jogo.mudar_estado("menu_principal")
        else:
            self.passo -= 1

    def _mover(self, lista_tamanho, indice, tecla):
        if tecla in _ESQUERDA:
            return (indice - 1) % lista_tamanho
        if tecla in _DIREITA:
            return (indice + 1) % lista_tamanho
        return indice

    def _iniciar_partida(self):
        dados = [
            {"cla": self.clas[self.indices_cla[i]], "nome": self.campos[i].nome}
            for i in (0, 1)
        ]
        self.jogo.mudar_estado(
            "arena", dados_p1=dados[0], dados_p2=dados[1], arena=self.arenas[self.indice_arena]
        )

    # ------------------------------------------------------------ Eventos
    def tratar_evento(self, evento):
        nome_passo = self.passo in (PASSO_NOME_P1, PASSO_NOME_P2)
        if nome_passo and evento.type == pygame.TEXTINPUT:
            self.campos[self._jogador_atual()].tratar_evento(evento)
            self.mensagem = ""
            return
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_ESCAPE:
            self._voltar()
            return

        if nome_passo:
            campo = self.campos[self._jogador_atual()]
            if evento.key == pygame.K_BACKSPACE:
                campo.tratar_evento(evento)
            elif evento.key in _CONFIRMAR:
                if campo.valido:
                    self.passo += 1
                else:
                    self.mensagem = "O nome é obrigatório: digite um nome para o seu gato."
        elif self.passo in (PASSO_CLA_P1, PASSO_CLA_P2):
            j = self._jogador_atual()
            self.indices_cla[j] = self._mover(len(self.clas), self.indices_cla[j], evento.key)
            if evento.key in _CONFIRMAR:
                self.passo += 1
        elif self.passo == PASSO_ARENA:
            self.indice_arena = self._mover(len(self.arenas), self.indice_arena, evento.key)
            if evento.key in _CONFIRMAR:
                self.passo += 1
        elif self.passo == PASSO_CONFIRMAR:
            if evento.key in _CONFIRMAR:
                self._iniciar_partida()

    # ------------------------------------------------------------- Desenho
    def _textos_do_passo(self):
        j = self._jogador_atual() + 1
        if self.passo in (PASSO_CLA_P1, PASSO_CLA_P2):
            return f"JOGADOR {j}: ESCOLHA O CLÃ", "SETAS ou A/D escolhem  |  ENTER confirma  |  ESC volta"
        if self.passo in (PASSO_NOME_P1, PASSO_NOME_P2):
            return f"JOGADOR {j}: NOME DO GATO", "Digite o nome (até 12 letras)  |  ENTER confirma  |  ESC volta"
        if self.passo == PASSO_ARENA:
            return "ESCOLHA A ARENA", "SETAS ou A/D escolhem  |  ENTER confirma  |  ESC volta"
        return "TUDO PRONTO?", "ENTER começa a luta  |  ESC volta"

    def _linha_resumo(self, j):
        return f"Jogador {j + 1}: {self.campos[j].nome} ({self.clas[self.indices_cla[j]]['nome']})"

    def desenhar(self, tela):
        agora = pygame.time.get_ticks()
        tela.fill(COR_FUNDO)
        titulo, instrucao = self._textos_do_passo()
        cor = self._cor_atual() if self.passo < PASSO_ARENA else AMARELO
        desenhar_texto(tela, titulo, LARGURA // 2, 20, 30, cor, True)
        desenhar_texto(tela, instrucao, LARGURA // 2, 60, 16, BRANCO)

        if self.passo in (PASSO_CLA_P1, PASSO_NOME_P1, PASSO_CLA_P2, PASSO_NOME_P2):
            j = self._jogador_atual()
            if self.passo >= PASSO_CLA_P2:
                desenhar_texto(tela, self._linha_resumo(0), LARGURA // 2, 82, 15, COR_P1)
            cla = self.clas[self.indices_cla[j]]
            desenhar_cartoes_clas(tela, self.clas, self.indices_cla[j], self._cor_atual())
            if self.passo in (PASSO_CLA_P1, PASSO_CLA_P2):
                desenhar_texto(tela, f"Habilidade de Arena: {cla['habilidade']['nome']}  (em desenvolvimento)", LARGURA // 2, 370, 18, AMARELO, True)
                y = desenhar_paragrafo(tela, cla["descricao"], LARGURA // 2, 398, 760, 16)
                desenhar_paragrafo(tela, cla["habilidade"]["descricao"], LARGURA // 2, y + 2, 760, 15, CINZA)
            else:
                desenhar_texto(tela, f"{cla['nome']}: dê um nome ao seu gato", LARGURA // 2, 372, 18, BRANCO)
                desenhar_campo_nome(tela, self.campos[j], 400, self._cor_atual(), agora)
                if self.mensagem:
                    desenhar_texto(tela, self.mensagem, LARGURA // 2, 458, 16, VERMELHO)
        elif self.passo == PASSO_ARENA:
            desenhar_cartoes_arenas(tela, self.arenas, self.indice_arena, AMARELO)
            desenhar_paragrafo(tela, self.arenas[self.indice_arena]["descricao"], LARGURA // 2, 330, 700, 18)
        else:
            desenhar_texto(tela, self._linha_resumo(0), LARGURA // 2, 140, 28, COR_P1, True)
            desenhar_texto(tela, "VS", LARGURA // 2, 200, 36, BRANCO, True)
            desenhar_texto(tela, self._linha_resumo(1), LARGURA // 2, 265, 28, COR_P2, True)
            desenhar_texto(tela, f"Arena: {self.arenas[self.indice_arena]['nome']}", LARGURA // 2, 350, 22, AMARELO)
