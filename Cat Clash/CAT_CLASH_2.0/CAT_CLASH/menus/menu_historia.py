"""
menus/menu_historia.py — Menu do Modo História.

A campanha ainda NÃO existe (Etapas 7 e 8). Este menu mostra a estrutura
prevista, com as opções inativas, para que o jogador não entre num modo
que ainda não funciona.
"""
from menus.menu_base import MenuLista, Opcao


class MenuHistoria(MenuLista):
    def __init__(self, jogo):
        voltar = lambda: jogo.mudar_estado("menu_principal")
        opcoes = [
            Opcao("Nova campanha", ativa=False, nota="em breve"),
            Opcao("Carregar campanha", ativa=False, nota="em breve"),
            Opcao("Voltar", voltar),
        ]
        super().__init__(
            jogo, "MODO HISTÓRIA", opcoes,
            subtitulo="Campanha individual",
            aviso="Em desenvolvimento: a campanha será criada nas Etapas 7 e 8.",
            ao_voltar=voltar,
        )
