"""
main.py — Ponto de entrada do CAT CLASH.

Execute com:   python main.py

Este arquivo só monta as peças: cria o Jogo, registra cada tela (estado) e
começa no menu principal. As regras e os desenhos ficam nos outros arquivos.
"""
import sys

from menus.menu_arena import MenuArena
from menus.menu_historia import MenuHistoria
from menus.menu_principal import MenuPrincipal
from menus.tela_controles import TelaControles
from modos.modo_arena import ModoArena
from sistemas.gerenciador import Jogo
from sistemas.recursos import DadosInvalidos


def main():
    jogo = Jogo()
    try:
        jogo.registrar("menu_principal", MenuPrincipal(jogo))
        jogo.registrar("menu_historia", MenuHistoria(jogo))
        jogo.registrar("menu_arena", MenuArena(jogo))
        jogo.registrar("tela_controles", TelaControles(jogo))
        jogo.registrar("arena", ModoArena(jogo))
    except DadosInvalidos as erro:
        print(f"\n[ERRO] Não foi possível iniciar o jogo:\n  {erro}\n")
        sys.exit(1)

    jogo.mudar_estado("menu_principal")
    jogo.executar()


if __name__ == "__main__":
    main()
