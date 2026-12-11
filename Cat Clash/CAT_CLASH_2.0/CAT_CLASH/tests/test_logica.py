"""
Testes do CAT CLASH (Etapas 2, 3 e parte da 4).

Como rodar (na pasta CAT_CLASH):
    python -m unittest discover -s tests -v

Os testes usam o driver de vídeo "dummy": nenhuma janela é aberta.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame  # noqa: E402

from config import (  # noqa: E402
    ALTURA, CONTROLOS_P1, CONTROLOS_P2, LARGURA, TEMPO_ATAQUE,
)
from menus.menu_arena import MenuArena  # noqa: E402
from menus.menu_historia import MenuHistoria  # noqa: E402
from menus.menu_principal import MenuPrincipal  # noqa: E402
from menus.selecao_personagens import CampoNome  # noqa: E402
from menus.tela_controles import TelaControles  # noqa: E402
from modos.modo_arena import ModoArena  # noqa: E402
from sistemas.arena import PartidaArena, carregar_arenas  # noqa: E402
from sistemas.colisoes import manter_na_tela, resolver_colisao_jogadores  # noqa: E402
from sistemas.combate import aplicar_ataque, calcular_dano  # noqa: E402
from sistemas.recursos import DadosInvalidos, carregar_imagem  # noqa: E402
from sistemas.selecao import carregar_clas  # noqa: E402


def setUpModule():
    pygame.init()
    pygame.display.set_mode((LARGURA, ALTURA))


class JogoFalso:
    """Substitui o Jogo real: só registra para onde o jogo quis ir."""

    def __init__(self):
        self.destinos = []
        self.rodando = True

    def mudar_estado(self, nome, **dados):
        self.destinos.append((nome, dados))

    def sair(self):
        self.rodando = False


class Teclas(dict):
    def __missing__(self, chave):
        return False


def teclas(*pressionadas):
    return Teclas({k: True for k in pressionadas})


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, unicode="", mod=0)


def texto(s):
    return pygame.event.Event(pygame.TEXTINPUT, text=s)


def dados_de(clas, indice, nome):
    return {"cla": clas[indice], "nome": nome}


# ------------------------------------------------------------------ Dados
class TestDados(unittest.TestCase):
    def test_quatro_clas_corretos(self):
        clas = carregar_clas()
        self.assertEqual([c["id"] for c in clas], ["nevoa", "tempestade", "sol", "sombra"])
        self.assertEqual(
            [c["nome"] for c in clas],
            ["Clã da Névoa", "Clã da Tempestade", "Clã do Sol", "Clã da Sombra"],
        )

    def test_clas_nao_tem_nome_de_gato_fixo(self):
        for cla in carregar_clas():
            self.assertNotIn("nome_gato", cla)
            self.assertTrue(cla["nome"].startswith("Clã"))

    def test_quatro_arenas(self):
        self.assertEqual(len(carregar_arenas()), 4)

    def test_json_com_erro_de_formatacao(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "ruim.json"
            caminho.write_text("{ isto nao e json", encoding="utf-8")
            with self.assertRaises(DadosInvalidos):
                carregar_clas(caminho)

    def test_arquivo_inexistente(self):
        with self.assertRaises(DadosInvalidos):
            carregar_clas(Path("nao_existe.json"))

    def test_cla_com_campo_faltando(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "faltando.json"
            caminho.write_text(json.dumps({"clas": [{"id": "x", "nome": "Clã X"}]}), encoding="utf-8")
            with self.assertRaises(DadosInvalidos):
                carregar_clas(caminho)

    def test_imagem_inexistente_devolve_none(self):
        self.assertIsNone(carregar_imagem("personagens", "nao_existe.png"))


# --------------------------------------------------------------- Controles
class TestControles(unittest.TestCase):
    def test_jogadores_nao_compartilham_teclas(self):
        self.assertFalse(set(CONTROLOS_P1.values()) & set(CONTROLOS_P2.values()))

    def test_p2_nao_usa_teclado_numerico(self):
        self.assertNotIn(pygame.K_KP0, CONTROLOS_P2.values())


# ------------------------------------------------------------- Campo nome
class TestCampoNome(unittest.TestCase):
    def test_digitar_e_apagar(self):
        campo = CampoNome()
        campo.tratar_evento(texto("Mimi"))
        self.assertEqual(campo.nome, "Mimi")
        campo.tratar_evento(tecla(pygame.K_BACKSPACE))
        self.assertEqual(campo.nome, "Mim")

    def test_limite_de_caracteres(self):
        campo = CampoNome(maximo=5)
        campo.tratar_evento(texto("abcdefgh"))
        self.assertEqual(campo.nome, "abcde")

    def test_nome_vazio_ou_so_espacos_e_invalido(self):
        campo = CampoNome()
        self.assertFalse(campo.valido)
        campo.tratar_evento(texto("   "))
        self.assertFalse(campo.valido)

    def test_aceita_acentos(self):
        campo = CampoNome()
        campo.tratar_evento(texto("Néo"))
        self.assertEqual(campo.nome, "Néo")


# ----------------------------------------------------------------- Combate
class TestCombate(unittest.TestCase):
    def setUp(self):
        self.clas = carregar_clas()
        self.partida = PartidaArena(dados_de(self.clas, 2, "Ana"), dados_de(self.clas, 2, "Bia"))
        self.j1, self.j2 = self.partida.jogador1, self.partida.jogador2
        self.j2.rect.x = self.j1.rect.right + 5  # encostados: ao alcance

    def test_ataque_acerta_ao_alcance(self):
        self.assertTrue(aplicar_ataque(self.j1, self.j2, 1000))
        self.assertLess(self.j2.vida, self.j2.vida_maxima)

    def test_ataque_erra_fora_do_alcance(self):
        self.j2.rect.x = 800
        self.assertFalse(aplicar_ataque(self.j1, self.j2, 1000))
        self.assertEqual(self.j2.vida, self.j2.vida_maxima)

    def test_recarga_impede_ataque_em_sequencia(self):
        self.assertTrue(aplicar_ataque(self.j1, self.j2, 1000))
        vida = self.j2.vida
        self.assertFalse(aplicar_ataque(self.j1, self.j2, 1000 + TEMPO_ATAQUE - 1))
        self.assertEqual(self.j2.vida, vida)
        self.assertTrue(aplicar_ataque(self.j1, self.j2, 1000 + TEMPO_ATAQUE))

    def test_defesa_reduz_dano(self):
        dano_normal = calcular_dano(self.j1, self.j2)
        self.j2.defendendo = True
        self.assertLess(calcular_dano(self.j1, self.j2), dano_normal)
        self.assertGreaterEqual(calcular_dano(self.j1, self.j2), 1)

    def test_nao_ataca_enquanto_defende(self):
        self.j1.defendendo = True
        self.assertFalse(aplicar_ataque(self.j1, self.j2, 1000))

    def test_forca_do_cla_muda_o_dano(self):
        fraco = PartidaArena(dados_de(self.clas, 0, "A"), dados_de(self.clas, 0, "B"))   # Névoa
        forte = PartidaArena(dados_de(self.clas, 1, "C"), dados_de(self.clas, 1, "D"))   # Tempestade
        self.assertLess(
            calcular_dano(fraco.jogador1, fraco.jogador2),
            calcular_dano(forte.jogador1, forte.jogador2),
        )

    def test_dano_nunca_deixa_vida_negativa(self):
        self.j2.vida = 1
        aplicar_ataque(self.j1, self.j2, 1000)
        self.assertEqual(self.j2.vida, 0)


# ------------------------------------------------------------ Colisões
class TestColisoes(unittest.TestCase):
    def setUp(self):
        clas = carregar_clas()
        p = PartidaArena(dados_de(clas, 0, "A"), dados_de(clas, 1, "B"))
        self.a, self.b = p.jogador1, p.jogador2

    def test_gatos_sobrepostos_sao_separados(self):
        self.a.rect.x, self.b.rect.x = 300, 320
        resolver_colisao_jogadores(self.a, self.b)
        self.assertFalse(self.a.rect.colliderect(self.b.rect))

    def test_sobreposicao_impar(self):
        self.a.rect.x, self.b.rect.x = 300, 321
        resolver_colisao_jogadores(self.a, self.b)
        self.assertFalse(self.a.rect.colliderect(self.b.rect))

    def test_limite_da_tela(self):
        self.a.rect.x = -50
        manter_na_tela(self.a)
        self.assertEqual(self.a.rect.left, 0)
        self.a.rect.x = LARGURA + 50
        manter_na_tela(self.a)
        self.assertEqual(self.a.rect.right, LARGURA)


# ------------------------------------------------------------- Partida
class TestPartida(unittest.TestCase):
    def setUp(self):
        self.clas = carregar_clas()
        self.partida = PartidaArena(dados_de(self.clas, 0, "Mimi"), dados_de(self.clas, 0, "Rex"))

    def test_dois_gatos_do_mesmo_cla_se_distinguem(self):
        j1, j2 = self.partida.jogador1, self.partida.jogador2
        self.assertEqual(j1.cla["id"], j2.cla["id"])
        self.assertNotEqual((j1.numero, j1.cor_marcador), (j2.numero, j2.cor_marcador))
        self.assertEqual((j1.nome, j2.nome), ("Mimi", "Rex"))

    def test_gatos_comecam_de_frente_um_para_o_outro(self):
        self.assertEqual(self.partida.jogador1.direcao, 1)
        self.assertEqual(self.partida.jogador2.direcao, -1)

    def test_movimento_e_independente(self):
        j1, j2 = self.partida.jogador1, self.partida.jogador2
        x1, x2 = j1.rect.x, j2.rect.x
        self.partida.atualizar(teclas(CONTROLOS_P1["direita"]))
        self.assertGreater(j1.rect.x, x1)
        self.assertEqual(j2.rect.x, x2)
        self.partida.atualizar(teclas(CONTROLOS_P2["esquerda"]))
        self.assertLess(j2.rect.x, x2)

    def test_salto_e_queda(self):
        j1 = self.partida.jogador1
        self.partida.atualizar(Teclas())  # encosta no chão
        chao = j1.rect.bottom
        self.partida.atualizar(teclas(CONTROLOS_P1["saltar"]))
        self.assertLess(j1.rect.bottom, chao)
        for _ in range(120):
            self.partida.atualizar(Teclas())
        self.assertEqual(j1.rect.bottom, chao)

    def test_ataque_pela_tecla_de_cada_jogador(self):
        self.partida.jogador2.rect.x = self.partida.jogador1.rect.right + 5
        self.partida.tratar_tecla(CONTROLOS_P1["ataque"], 1000)
        self.assertLess(self.partida.jogador2.vida, self.partida.jogador2.vida_maxima)
        self.partida.tratar_tecla(CONTROLOS_P2["ataque"], 1000)
        self.assertLess(self.partida.jogador1.vida, self.partida.jogador1.vida_maxima)

    def test_vitoria_e_fim_da_partida(self):
        j1, j2 = self.partida.jogador1, self.partida.jogador2
        j2.rect.x = j1.rect.right + 5
        j2.vida = 1
        self.partida.tratar_tecla(CONTROLOS_P1["ataque"], 1000)
        self.assertTrue(self.partida.terminada)
        self.assertIs(self.partida.vencedor, j1)

    def test_depois_do_fim_nao_ha_mais_ataques(self):
        j1, j2 = self.partida.jogador1, self.partida.jogador2
        j2.rect.x = j1.rect.right + 5
        j2.vida = 1
        self.partida.tratar_tecla(CONTROLOS_P1["ataque"], 1000)
        vida_j1 = j1.vida
        self.partida.tratar_tecla(CONTROLOS_P2["ataque"], 2000)
        self.assertEqual(j1.vida, vida_j1)

    def test_derrota_do_jogador_1(self):
        j1, j2 = self.partida.jogador1, self.partida.jogador2
        j2.rect.x = j1.rect.right + 5
        j1.vida = 1
        self.partida.tratar_tecla(CONTROLOS_P2["ataque"], 1000)
        self.assertIs(self.partida.vencedor, j2)


# ------------------------------------------------------------------ Menus
class TestMenus(unittest.TestCase):
    def test_menu_principal_separa_historia_e_arena(self):
        jogo = JogoFalso()
        menu = MenuPrincipal(jogo)
        menu.tratar_evento(tecla(pygame.K_RETURN))           # 1ª opção
        self.assertEqual(jogo.destinos[-1][0], "menu_historia")
        menu.tratar_evento(tecla(pygame.K_DOWN))
        menu.tratar_evento(tecla(pygame.K_RETURN))           # 2ª opção
        self.assertEqual(jogo.destinos[-1][0], "menu_arena")

    def test_menu_principal_pula_opcao_inativa_e_sai(self):
        jogo = JogoFalso()
        menu = MenuPrincipal(jogo)
        for _ in range(3):  # História -> Arena -> Controles -> (pula Configurações) -> Sair
            menu.tratar_evento(tecla(pygame.K_DOWN))
        menu.tratar_evento(tecla(pygame.K_RETURN))
        self.assertFalse(jogo.rodando)

    def test_opcao_inativa_nao_executa(self):
        jogo = JogoFalso()
        menu = MenuHistoria(jogo)
        # Só "Voltar" está ativa e deve vir selecionada.
        menu.tratar_evento(tecla(pygame.K_RETURN))
        self.assertEqual(jogo.destinos[-1][0], "menu_principal")

    def test_esc_no_menu_principal_nao_sai(self):
        jogo = JogoFalso()
        MenuPrincipal(jogo).tratar_evento(tecla(pygame.K_ESCAPE))
        self.assertTrue(jogo.rodando)
        self.assertEqual(jogo.destinos, [])

    def test_tela_controles_volta(self):
        jogo = JogoFalso()
        TelaControles(jogo).tratar_evento(tecla(pygame.K_ESCAPE))
        self.assertEqual(jogo.destinos[-1][0], "menu_principal")


class TestMenuArena(unittest.TestCase):
    def setUp(self):
        self.jogo = JogoFalso()
        self.menu = MenuArena(self.jogo)
        self.menu.ao_entrar()

    def digitar(self, nome):
        self.menu.tratar_evento(texto(nome))
        self.menu.tratar_evento(tecla(pygame.K_RETURN))

    def test_fluxo_completo_inicia_a_partida(self):
        self.menu.tratar_evento(tecla(pygame.K_RIGHT))      # P1: Tempestade
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.digitar("Mimi")
        self.menu.tratar_evento(tecla(pygame.K_RIGHT))      # P2: de Tempestade(1)->Sol(2)
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.digitar("Rex")
        self.menu.tratar_evento(tecla(pygame.K_RIGHT))      # arena índice 1
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.menu.tratar_evento(tecla(pygame.K_RETURN))     # confirmar
        nome, dados = self.jogo.destinos[-1]
        self.assertEqual(nome, "arena")
        self.assertEqual((dados["dados_p1"]["nome"], dados["dados_p2"]["nome"]), ("Mimi", "Rex"))
        self.assertEqual(dados["dados_p1"]["cla"]["id"], "tempestade")
        self.assertEqual(dados["dados_p2"]["cla"]["id"], "sol")
        self.assertEqual(dados["arena"]["id"], "planalto_tempestade")

    def test_nome_vazio_bloqueia_avanco(self):
        self.menu.tratar_evento(tecla(pygame.K_RETURN))     # confirma clã
        self.menu.tratar_evento(tecla(pygame.K_RETURN))     # tenta confirmar nome vazio
        self.assertEqual(self.menu.passo, 1)
        self.assertTrue(self.menu.mensagem)

    def test_so_espacos_bloqueia_avanco(self):
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.menu.tratar_evento(texto("   "))
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.assertEqual(self.menu.passo, 1)

    def test_mesmo_cla_para_os_dois_e_permitido(self):
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.digitar("A")
        self.menu.tratar_evento(tecla(pygame.K_LEFT))       # P2 vai do índice 1 ao 0 = mesmo de P1
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.digitar("B")
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        _, dados = self.jogo.destinos[-1]
        self.assertEqual(dados["dados_p1"]["cla"]["id"], dados["dados_p2"]["cla"]["id"])

    def test_esc_volta_um_passo_e_depois_ao_menu(self):
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.assertEqual(self.menu.passo, 1)
        self.menu.tratar_evento(tecla(pygame.K_ESCAPE))
        self.assertEqual(self.menu.passo, 0)
        self.menu.tratar_evento(tecla(pygame.K_ESCAPE))
        self.assertEqual(self.jogo.destinos[-1][0], "menu_principal")

    def test_ao_reentrar_a_selecao_recomeca(self):
        self.menu.tratar_evento(tecla(pygame.K_RETURN))
        self.menu.tratar_evento(texto("Mimi"))
        self.menu.ao_entrar()
        self.assertEqual(self.menu.passo, 0)
        self.assertEqual(self.menu.campos[0].nome, "")


class TestModoArena(unittest.TestCase):
    def setUp(self):
        clas = carregar_clas()
        self.jogo = JogoFalso()
        self.modo = ModoArena(self.jogo)
        self.modo.ao_entrar(dados_de(clas, 0, "Mimi"), dados_de(clas, 3, "Rex"), carregar_arenas()[0])

    def test_pausa_e_despausa_com_esc(self):
        self.modo.tratar_evento(tecla(pygame.K_ESCAPE))
        self.assertTrue(self.modo.pausado)
        self.modo.tratar_evento(tecla(pygame.K_ESCAPE))
        self.assertFalse(self.modo.pausado)

    def test_pausa_congela_a_partida(self):
        self.modo.tratar_evento(tecla(pygame.K_ESCAPE))
        antes = self.modo.partida.jogador1.rect.copy()
        self.modo.atualizar(0)
        self.assertEqual(self.modo.partida.jogador1.rect, antes)

    def test_menu_de_pausa_volta_ao_menu_principal(self):
        self.modo.tratar_evento(tecla(pygame.K_ESCAPE))
        for _ in range(3):
            self.modo.tratar_evento(tecla(pygame.K_DOWN))
        self.modo.tratar_evento(tecla(pygame.K_RETURN))
        self.assertEqual(self.jogo.destinos[-1][0], "menu_principal")

    def test_reiniciar_pela_pausa_restaura_a_vida(self):
        self.modo.partida.jogador2.vida = 10
        self.modo.tratar_evento(tecla(pygame.K_ESCAPE))
        self.modo.tratar_evento(tecla(pygame.K_DOWN))        # Reiniciar partida
        self.modo.tratar_evento(tecla(pygame.K_RETURN))
        j2 = self.modo.partida.jogador2
        self.assertEqual(j2.vida, j2.vida_maxima)
        self.assertFalse(self.modo.pausado)

    def test_revanche_depois_do_fim(self):
        self.modo.partida.jogador2.vida = 0
        self.modo.partida.atualizar(Teclas())
        self.assertTrue(self.modo.partida.terminada)
        self.modo.tratar_evento(tecla(pygame.K_RETURN))
        self.assertFalse(self.modo.partida.terminada)
        self.assertEqual(self.modo.partida.jogador1.nome, "Mimi")

    def test_esc_depois_do_fim_volta_ao_menu(self):
        self.modo.partida.jogador2.vida = 0
        self.modo.partida.atualizar(Teclas())
        self.modo.tratar_evento(tecla(pygame.K_ESCAPE))
        self.assertEqual(self.jogo.destinos[-1][0], "menu_principal")


# ----------------------------------------------------------------- Desenho
class TestDesenho(unittest.TestCase):
    """Garante que nenhuma tela quebra ao desenhar (não avalia a aparência)."""

    def test_todas_as_telas_desenham(self):
        tela = pygame.Surface((LARGURA, ALTURA))
        jogo = JogoFalso()
        clas = carregar_clas()
        telas = [MenuPrincipal(jogo), MenuHistoria(jogo), TelaControles(jogo)]
        arena_menu = MenuArena(jogo)
        arena_menu.ao_entrar()
        for passo in range(6):
            arena_menu.passo = passo
            arena_menu.mensagem = "teste"
            arena_menu.desenhar(tela)
        modo = ModoArena(jogo)
        modo.ao_entrar(dados_de(clas, 0, "A"), dados_de(clas, 1, "B"), carregar_arenas()[0])
        for pausado in (False, True):
            modo.pausado = pausado
            modo.desenhar(tela)
        modo.pausado = False
        modo.partida.jogador2.vida = 0
        modo.partida.atualizar(Teclas())
        modo.desenhar(tela)
        for t in telas:
            t.desenhar(tela)


if __name__ == "__main__":
    unittest.main()
