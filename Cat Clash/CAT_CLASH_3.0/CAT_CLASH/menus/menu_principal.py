"""menus/menu_principal.py — Menu principal (História e Arena bem separadas)."""
from config import SUBTITULO
from menus.menu_base import MenuLista, Opcao


class MenuPrincipal(MenuLista):
    def __init__(self, jogo):
        opcoes = [
            Opcao("Modo História", lambda: jogo.mudar_estado("menu_historia")),
            Opcao("Modo Arena", lambda: jogo.mudar_estado("menu_arena")),
            Opcao("Controles", lambda: jogo.mudar_estado("tela_controles")),
            Opcao("Configurações", ativa=False, nota="em breve"),
            Opcao("Sair", jogo.sair),
        ]
        super().__init__(jogo, "CAT CLASH", opcoes, subtitulo=SUBTITULO)
