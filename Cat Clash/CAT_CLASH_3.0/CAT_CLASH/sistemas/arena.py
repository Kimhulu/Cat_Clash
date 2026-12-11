"""
sistemas/arena.py — Lógica do Modo Arena (sem desenhar nada).

Separar a LÓGICA (aqui) da INTERFACE (modos/modo_arena.py) facilita os testes:
podemos simular uma luta inteira sem abrir janela.

Este arquivo não lê nem grava nenhum dado da campanha (Modo História).
"""
from classes.ataque import ATAQUES_POR_CONTROLE
from classes.gato import EstadoGato
from classes.jogador import Jogador
from config import (
    CHAO_Y, CONTROLOS_P1, CONTROLOS_P2, GATO_ALTURA, PASTA_DADOS,
    POSICAO_INICIAL_P1, POSICAO_INICIAL_P2,
)
from sistemas.colisoes import manter_na_tela, resolver_colisao_jogadores
from sistemas.combate import resolver_combate
from sistemas.recursos import DadosInvalidos, ler_json


def _cor(valor, campo, id_arena):
    ok = (
        isinstance(valor, list) and len(valor) == 3
        and all(isinstance(c, int) and 0 <= c <= 255 for c in valor)
    )
    if not ok:
        raise DadosInvalidos(f"Arena '{id_arena}': o campo '{campo}' deve ser [R, G, B].")
    return tuple(valor)


def carregar_arenas(caminho=None):
    """Lê dados/arenas.json e devolve a lista de arenas validadas."""
    caminho = caminho or (PASTA_DADOS / "arenas.json")
    dados = ler_json(caminho)
    lista = dados.get("arenas") if isinstance(dados, dict) else None
    if not isinstance(lista, list) or not lista:
        raise DadosInvalidos("arenas.json deve conter uma lista não vazia em 'arenas'.")
    arenas = []
    for item in lista:
        if not isinstance(item, dict):
            raise DadosInvalidos("Cada arena em arenas.json deve ser um objeto { ... }.")
        id_arena = item.get("id", "(sem id)")
        for campo in ("id", "nome", "descricao"):
            if not isinstance(item.get(campo), str) or not item[campo].strip():
                raise DadosInvalidos(f"Arena '{id_arena}': falta o campo de texto '{campo}'.")
        arena = {campo: item[campo] for campo in ("id", "nome", "descricao")}
        for campo in ("ceu", "chao", "arbusto", "astro"):
            arena[campo] = _cor(item.get(campo), campo, id_arena)
        arenas.append(arena)
    return arenas


class PartidaArena:
    """Uma luta entre dois jogadores locais."""

    def __init__(self, dados_p1, dados_p2):
        """Cada 'dados' é {"cla": <dict do clã>, "nome": <texto digitado>}."""
        y = CHAO_Y - GATO_ALTURA
        self.jogador1 = Jogador(POSICAO_INICIAL_P1, y, dados_p1["cla"], dados_p1["nome"], CONTROLOS_P1, 1)
        self.jogador2 = Jogador(POSICAO_INICIAL_P2, y, dados_p2["cla"], dados_p2["nome"], CONTROLOS_P2, 2)
        self.terminada = False
        self.vencedor = None  # None com terminada=True significa empate

    def tratar_tecla(self, tecla, agora):
        """Chamado quando uma tecla é PRESSIONADA (um golpe por toque)."""
        if self.terminada:
            return
        for jogador in (self.jogador1, self.jogador2):
            for acao, ataque in ATAQUES_POR_CONTROLE.items():
                if tecla == jogador.controlos[acao]:
                    jogador.iniciar_ataque(ataque, agora)

    def atualizar(self, teclas, agora):
        """Chamado a cada quadro, com pygame.key.get_pressed() e o tempo em ms."""
        if self.terminada:
            return
        j1, j2 = self.jogador1, self.jogador2
        j1.atualizar(teclas, agora)
        j2.atualizar(teclas, agora)
        j1.voltar_para(j2)
        j2.voltar_para(j1)
        resolver_combate(j1, j2, agora)
        # Resolve, limita à tela e resolve de novo (caso um gato esteja na parede).
        resolver_colisao_jogadores(j1, j2)
        manter_na_tela(j1)
        manter_na_tela(j2)
        resolver_colisao_jogadores(j1, j2)
        manter_na_tela(j1)
        manter_na_tela(j2)
        self._verificar_fim()

    def deslocar_tempo(self, delta):
        """Compensa o tempo em que o jogo ficou pausado."""
        self.jogador1.deslocar_tempo(delta)
        self.jogador2.deslocar_tempo(delta)

    def _verificar_fim(self):
        j1, j2 = self.jogador1, self.jogador2
        if j1.vida > 0 and j2.vida > 0:
            return
        self.terminada = True
        for jogador in (j1, j2):
            jogador.ataque_atual = None
            jogador.estado = EstadoGato.VITORIA if jogador.vivo else EstadoGato.DERROTA
        if j1.vida > 0:
            self.vencedor = j1
        elif j2.vida > 0:
            self.vencedor = j2
        else:
            self.vencedor = None
