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

from classes.ataque import BATER_POR_CIMA, MORDER, FaseAtaque, criar_hitbox  # noqa: E402
from classes.gato import EstadoGato  # noqa: E402
from config import (  # noqa: E402
    ALTURA, CONTROLOS_P1, CONTROLOS_P2, ENERGIA_AO_LEVAR_DANO, ENERGIA_MAXIMA,
    INVULNERABILIDADE_POS_ATORDOAMENTO, LARGURA,
)
from menus.menu_arena import MenuArena  # noqa: E402
from menus.menu_historia import MenuHistoria  # noqa: E402
from menus.menu_principal import MenuPrincipal  # noqa: E402
from menus.selecao_personagens import CampoNome  # noqa: E402
from menus.tela_controles import TelaControles  # noqa: E402
from modos.modo_arena import ModoArena  # noqa: E402
from sistemas.arena import PartidaArena, carregar_arenas  # noqa: E402
from sistemas.colisoes import manter_na_tela, resolver_colisao_jogadores  # noqa: E402
from sistemas.combate import calcular_dano  # noqa: E402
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

    def test_mesmas_acoes_para_os_dois(self):
        self.assertEqual(set(CONTROLOS_P1), set(CONTROLOS_P2))
        for acao in ("esquerda", "direita", "saltar", "defesa", "morder", "bater",
                     "habilidade", "ultimate", "esquiva"):
            self.assertIn(acao, CONTROLOS_P1)

    def test_teclas_de_um_mesmo_jogador_sao_diferentes(self):
        for controlos in (CONTROLOS_P1, CONTROLOS_P2):
            self.assertEqual(len(set(controlos.values())), len(controlos))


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
def avancar(partida, de, ate, passo=10, apertadas=None):
    """Roda a partida quadro a quadro, de 'de' até 'ate' ms (com as teclas 'apertadas', se houver)."""
    for t in range(de, ate + 1, passo):
        partida.atualizar(apertadas if apertadas is not None else Teclas(), t)


class TestCombate(unittest.TestCase):
    def setUp(self):
        self.clas = carregar_clas()
        self.partida = PartidaArena(dados_de(self.clas, 2, "Ana"), dados_de(self.clas, 2, "Bia"))  # Sol x Sol
        self.j1, self.j2 = self.partida.jogador1, self.partida.jogador2
        self.j2.rect.x = self.j1.rect.right + 5  # encostados: ao alcance
        self.partida.atualizar(Teclas(), 0)      # encosta os gatos no chão

    def test_golpe_so_acerta_depois_da_preparacao(self):
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.preparacao - 10)
        self.assertEqual(self.j2.vida, self.j2.vida_maxima)
        avancar(self.partida, 1000 + MORDER.preparacao, 1000 + MORDER.preparacao + 30)
        self.assertLess(self.j2.vida, self.j2.vida_maxima)

    def test_um_golpe_acerta_uma_unica_vez(self):
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.duracao_total + 100)
        self.assertEqual(self.j2.vida_maxima - self.j2.vida, calcular_dano(MORDER, self.j1, self.j2))

    def test_golpe_erra_fora_do_alcance(self):
        self.j2.rect.x = 800
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.duracao_total + 50)
        self.assertEqual(self.j2.vida, self.j2.vida_maxima)

    def test_fases_do_golpe(self):
        self.j1.iniciar_ataque(BATER_POR_CIMA, 1000)
        p, a = BATER_POR_CIMA.preparacao, BATER_POR_CIMA.ativo
        self.assertEqual(self.j1.fase_ataque(1000), FaseAtaque.PREPARACAO)
        self.assertEqual(self.j1.fase_ataque(1000 + p), FaseAtaque.ATIVO)
        self.assertEqual(self.j1.fase_ataque(1000 + p + a), FaseAtaque.RECUPERACAO)
        self.assertIsNotNone(criar_hitbox(self.j1))

    def test_recuperacao_impede_novo_golpe(self):
        self.assertTrue(self.j1.iniciar_ataque(MORDER, 1000))
        self.assertFalse(self.j1.iniciar_ataque(MORDER, 1100))
        self.j1.atualizar_estado(1000 + MORDER.duracao_total)
        self.assertEqual(self.j1.estado, EstadoGato.LIVRE)
        self.assertTrue(self.j1.iniciar_ataque(MORDER, 1000 + MORDER.duracao_total))

    def test_bater_por_cima_e_mais_forte_e_mais_lento_que_morder(self):
        self.assertGreater(BATER_POR_CIMA.dano, MORDER.dano)
        self.assertGreater(BATER_POR_CIMA.duracao_total, MORDER.duracao_total)
        self.assertGreater(BATER_POR_CIMA.alcance, MORDER.alcance)

    def test_nao_ataca_defendendo_nem_atordoado(self):
        self.j1.estado = EstadoGato.DEFENDENDO
        self.assertFalse(self.j1.iniciar_ataque(MORDER, 1000))
        self.j1.estado = EstadoGato.ATORDOADO
        self.assertFalse(self.j1.iniciar_ataque(MORDER, 1000))

    def test_defesa_reduz_dano_e_nao_atordoa(self):
        dano_normal = calcular_dano(MORDER, self.j1, self.j2)
        self.j2.estado = EstadoGato.DEFENDENDO
        self.assertLess(calcular_dano(MORDER, self.j1, self.j2), dano_normal)
        self.assertGreaterEqual(calcular_dano(MORDER, self.j1, self.j2), 1)
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.duracao_total, passo=5,
                apertadas=teclas(CONTROLOS_P2["defesa"]))
        self.assertLess(self.j2.vida, self.j2.vida_maxima)
        self.assertEqual(self.j2.estado, EstadoGato.DEFENDENDO)  # defender não atordoa

    def test_forca_do_cla_muda_o_dano(self):
        fraco = PartidaArena(dados_de(self.clas, 0, "A"), dados_de(self.clas, 0, "B"))   # Névoa
        forte = PartidaArena(dados_de(self.clas, 1, "C"), dados_de(self.clas, 1, "D"))   # Tempestade
        self.assertLess(
            calcular_dano(MORDER, fraco.jogador1, fraco.jogador2),
            calcular_dano(MORDER, forte.jogador1, forte.jogador2),
        )

    def test_knockback_empurra_para_longe_do_atacante(self):
        x_antes = self.j2.rect.x
        self.j1.iniciar_ataque(BATER_POR_CIMA, 1000)
        avancar(self.partida, 1000, 1000 + BATER_POR_CIMA.preparacao + 30, passo=5)
        self.assertGreater(self.j2.rect.x, x_antes)

    def test_knockback_para_a_esquerda_quando_atacante_esta_a_direita(self):
        self.j1.rect.x, self.j2.rect.x = 500, 500 - 76 - 5
        self.partida.atualizar(Teclas(), 1)
        x_antes = self.j2.rect.x
        self.j1.iniciar_ataque(BATER_POR_CIMA, 1000)
        avancar(self.partida, 1000, 1000 + BATER_POR_CIMA.preparacao + 30, passo=5)
        self.assertLess(self.j2.rect.x, x_antes)

    def test_acerto_atordoa_e_depois_libera(self):
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.preparacao + 20, passo=5)
        self.assertEqual(self.j2.estado, EstadoGato.ATORDOADO)
        fim = self.j2.fim_atordoamento
        self.j2.atualizar_estado(fim)
        self.assertEqual(self.j2.estado, EstadoGato.LIVRE)

    def test_invulnerabilidade_depois_do_atordoamento(self):
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.preparacao + 20, passo=5)
        fim = self.j2.fim_atordoamento
        self.assertTrue(self.j2.vulneravel(fim - 1))                 # atordoado: pode levar combo
        self.j2.atualizar_estado(fim)
        self.assertFalse(self.j2.vulneravel(fim + INVULNERABILIDADE_POS_ATORDOAMENTO - 1))
        self.assertTrue(self.j2.vulneravel(fim + INVULNERABILIDADE_POS_ATORDOAMENTO))

    def test_bater_por_cima_interrompe_golpe_em_preparacao(self):
        self.j2.iniciar_ataque(BATER_POR_CIMA, 1100)   # preparação até 1380
        self.j1.iniciar_ataque(BATER_POR_CIMA, 1000)   # fica ativo a partir de 1280
        avancar(self.partida, 1000, 1330, passo=5)
        self.assertEqual(self.j2.estado, EstadoGato.ATORDOADO)
        self.assertIsNone(self.j2.ataque_atual)
        avancar(self.partida, 1335, 1600, passo=5)
        self.assertEqual(self.j1.vida, self.j1.vida_maxima)   # o golpe do j2 foi cancelado

    def test_morder_nao_interrompe_golpe_em_preparacao(self):
        self.j2.iniciar_ataque(BATER_POR_CIMA, 1000)   # preparação até 1280
        self.j1.iniciar_ataque(MORDER, 1000)           # ativo entre 1090 e 1200
        avancar(self.partida, 1000, 1250, passo=5)
        self.assertLess(self.j2.vida, self.j2.vida_maxima)           # apanhou...
        self.assertEqual(self.j2.estado, EstadoGato.ATACANDO)        # ...mas continua o golpe
        self.assertIs(self.j2.ataque_atual, BATER_POR_CIMA)

    def test_golpes_simultaneos_acertam_os_dois(self):
        self.j1.iniciar_ataque(MORDER, 1000)
        self.j2.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.duracao_total, passo=5)
        self.assertLess(self.j1.vida, self.j1.vida_maxima)
        self.assertLess(self.j2.vida, self.j2.vida_maxima)

    def test_energia_de_quem_acerta_e_de_quem_apanha(self):
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.duracao_total, passo=5)
        self.assertEqual(self.j1.energia, MORDER.energia)
        self.assertEqual(self.j2.energia, ENERGIA_AO_LEVAR_DANO)

    def test_golpe_defendido_rende_menos_energia(self):
        self.j1.iniciar_ataque(MORDER, 1000)
        avancar(self.partida, 1000, 1000 + MORDER.duracao_total, passo=5,
                apertadas=teclas(CONTROLOS_P2["defesa"]))
        self.assertLess(self.j1.energia, MORDER.energia)
        self.assertGreater(self.j1.energia, 0)

    def test_energia_tem_limite(self):
        self.j1.ganhar_energia(500)
        self.assertEqual(self.j1.energia, ENERGIA_MAXIMA)
        self.j1.ganhar_energia(-500)
        self.assertEqual(self.j1.energia, 0)

    def test_dano_nunca_deixa_vida_negativa(self):
        self.j2.vida = 1
        self.j1.iniciar_ataque(BATER_POR_CIMA, 1000)
        avancar(self.partida, 1000, 1000 + BATER_POR_CIMA.preparacao + 30, passo=5)
        self.assertEqual(self.j2.vida, 0)

    def test_deslocar_tempo_preserva_as_fases_apos_pausa(self):
        self.j1.iniciar_ataque(BATER_POR_CIMA, 1000)
        self.j1.deslocar_tempo(500)   # ficou 500 ms pausado
        self.assertEqual(self.j1.fase_ataque(1500), FaseAtaque.PREPARACAO)
        self.assertEqual(self.j1.fase_ataque(1500 + BATER_POR_CIMA.preparacao + 5), FaseAtaque.ATIVO)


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
        self.j1, self.j2 = self.partida.jogador1, self.partida.jogador2

    def test_dois_gatos_do_mesmo_cla_se_distinguem(self):
        self.assertEqual(self.j1.cla["id"], self.j2.cla["id"])
        self.assertNotEqual((self.j1.numero, self.j1.cor_marcador), (self.j2.numero, self.j2.cor_marcador))
        self.assertEqual((self.j1.nome, self.j2.nome), ("Mimi", "Rex"))

    def test_gatos_comecam_de_frente_um_para_o_outro(self):
        self.assertEqual(self.j1.direcao, 1)
        self.assertEqual(self.j2.direcao, -1)

    def test_movimento_e_independente(self):
        x1, x2 = self.j1.rect.x, self.j2.rect.x
        self.partida.atualizar(teclas(CONTROLOS_P1["direita"]), 0)
        self.assertGreater(self.j1.rect.x, x1)
        self.assertEqual(self.j2.rect.x, x2)
        self.partida.atualizar(teclas(CONTROLOS_P2["esquerda"]), 16)
        self.assertLess(self.j2.rect.x, x2)

    def test_salto_e_queda(self):
        self.partida.atualizar(Teclas(), 0)
        chao = self.j1.rect.bottom
        self.partida.atualizar(teclas(CONTROLOS_P1["saltar"]), 16)
        self.assertLess(self.j1.rect.bottom, chao)
        for i in range(120):
            self.partida.atualizar(Teclas(), 32 + i * 16)
        self.assertEqual(self.j1.rect.bottom, chao)

    def test_nao_anda_durante_o_golpe(self):
        self.partida.atualizar(Teclas(), 0)
        self.partida.tratar_tecla(CONTROLOS_P1["morder"], 100)
        x = self.j1.rect.x
        self.partida.atualizar(teclas(CONTROLOS_P1["direita"]), 110)
        self.assertEqual(self.j1.rect.x, x)

    def test_defesa_exige_estar_no_chao(self):
        self.partida.atualizar(Teclas(), 0)
        self.partida.atualizar(teclas(CONTROLOS_P1["saltar"]), 16)
        self.assertFalse(self.j1.no_chao)
        self.partida.atualizar(teclas(CONTROLOS_P1["defesa"]), 32)   # ainda no ar
        self.assertFalse(self.j1.defendendo)

    def test_defesa_no_chao_e_fica_parado(self):
        self.partida.atualizar(Teclas(), 0)
        x = self.j1.rect.x
        self.partida.atualizar(teclas(CONTROLOS_P1["defesa"], CONTROLOS_P1["direita"]), 16)
        self.assertTrue(self.j1.defendendo)
        self.assertEqual(self.j1.rect.x, x)
        self.partida.atualizar(Teclas(), 32)
        self.assertFalse(self.j1.defendendo)

    def test_gato_nao_vira_no_meio_do_golpe(self):
        self.partida.atualizar(Teclas(), 0)
        self.partida.tratar_tecla(CONTROLOS_P1["morder"], 100)
        self.j2.rect.x = 10        # adversário passa para trás do j1
        self.j1.rect.x = 300
        self.partida.atualizar(Teclas(), 110)
        self.assertEqual(self.j1.direcao, 1)

    def test_teclas_iniciam_o_golpe_certo_de_cada_jogador(self):
        self.partida.tratar_tecla(CONTROLOS_P1["morder"], 1000)
        self.partida.tratar_tecla(CONTROLOS_P2["bater"], 1000)
        self.assertIs(self.j1.ataque_atual, MORDER)
        self.assertIs(self.j2.ataque_atual, BATER_POR_CIMA)

    def test_tecla_de_um_jogador_nao_afeta_o_outro(self):
        self.partida.tratar_tecla(CONTROLOS_P1["morder"], 1000)
        self.assertIsNone(self.j2.ataque_atual)

    def test_luta_completa_ate_a_vitoria(self):
        self.j2.rect.x = self.j1.rect.right + 5
        self.j2.vida = 1
        self.partida.atualizar(Teclas(), 0)
        self.partida.tratar_tecla(CONTROLOS_P1["morder"], 1000)
        avancar(self.partida, 1000, 1300, passo=5)
        self.assertTrue(self.partida.terminada)
        self.assertIs(self.partida.vencedor, self.j1)
        self.assertEqual(self.j1.estado, EstadoGato.VITORIA)
        self.assertEqual(self.j2.estado, EstadoGato.DERROTA)

    def test_depois_do_fim_nao_ha_mais_golpes(self):
        self.j2.rect.x = self.j1.rect.right + 5
        self.j2.vida = 1
        self.partida.atualizar(Teclas(), 0)
        self.partida.tratar_tecla(CONTROLOS_P1["morder"], 1000)
        avancar(self.partida, 1000, 1300, passo=5)
        self.partida.tratar_tecla(CONTROLOS_P2["morder"], 2000)
        self.assertIsNone(self.j2.ataque_atual)

    def test_derrota_do_jogador_1(self):
        self.j2.rect.x = self.j1.rect.right + 5
        self.j1.vida = 1
        self.partida.atualizar(Teclas(), 0)
        self.partida.tratar_tecla(CONTROLOS_P2["morder"], 1000)
        avancar(self.partida, 1000, 1300, passo=5)
        self.assertIs(self.partida.vencedor, self.j2)

    def test_empate_quando_os_dois_caem_juntos(self):
        self.j2.rect.x = self.j1.rect.right + 5
        self.j1.vida = self.j2.vida = 1
        self.partida.atualizar(Teclas(), 0)
        self.partida.tratar_tecla(CONTROLOS_P1["morder"], 1000)
        self.partida.tratar_tecla(CONTROLOS_P2["morder"], 1000)
        avancar(self.partida, 1000, 1300, passo=5)
        self.assertTrue(self.partida.terminada)
        self.assertIsNone(self.partida.vencedor)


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
        self.modo.partida.atualizar(Teclas(), 0)
        self.assertTrue(self.modo.partida.terminada)
        self.modo.tratar_evento(tecla(pygame.K_RETURN))
        self.assertFalse(self.modo.partida.terminada)
        self.assertEqual(self.modo.partida.jogador1.nome, "Mimi")

    def test_esc_depois_do_fim_volta_ao_menu(self):
        self.modo.partida.jogador2.vida = 0
        self.modo.partida.atualizar(Teclas(), 0)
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
        j1, j2 = modo.partida.jogador1, modo.partida.jogador2
        for agora in (0, 100, 300, 700, 1500):          # fases do golpe, atordoamento, piscar
            j1.estado = EstadoGato.LIVRE
            j1.iniciar_ataque(BATER_POR_CIMA, 0)
            j2.atordoar(0, 400)
            j1.desenhar(tela, agora)
            j2.desenhar(tela, agora)
        j2.estado = EstadoGato.DEFENDENDO
        j2.desenhar(tela, 50)
        j1.ganhar_energia(500)
        modo.desenhar(tela)
        modo.partida.jogador2.vida = 0
        modo.partida.atualizar(Teclas(), 0)
        modo.desenhar(tela)
        for t in telas:
            t.desenhar(tela)


if __name__ == "__main__":
    unittest.main()
