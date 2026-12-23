# testes.py - testes simples da lógica do jogo
# Como rodar (na pasta do jogo):  python testes.py
import json
import os
from collections import defaultdict

os.environ["SDL_VIDEODRIVER"] = "dummy"   # roda sem abrir janela
import pygame
pygame.init()
pygame.display.set_mode((960, 540))

from classes.gato import Gato
from config import CONTROLES_P1, CONTROLES_P2, ATAQUES, ENERGIA_MAXIMA, PASTA
from sistemas.combate import verificar_golpes, separar_gatos

with open(os.path.join(PASTA, "dados", "personagens.json"), encoding="utf-8") as arquivo:
    CLAS = json.load(arquivo)["clas"]


def criar_dois_gatos(cla1=2, cla2=2):
    # dois gatos colados um no outro (ao alcance do golpe)
    g1 = Gato(150, CLAS[cla1], "Ana", 1, CONTROLES_P1)
    g2 = Gato(300, CLAS[cla2], "Bia", 2, CONTROLES_P2)
    g2.rect.x = g1.rect.right + 5
    return g1, g2


def passar_quadros(g1, g2, quantidade, teclas=None):
    if teclas is None:
        teclas = defaultdict(bool)   # nenhuma tecla apertada
    for i in range(quantidade):
        g1.atualizar(teclas)
        g2.atualizar(teclas)
        g1.olhar_para(g2)
        g2.olhar_para(g1)
        verificar_golpes(g1, g2)


def teste_quatro_clas():
    nomes = [cla["nome"] for cla in CLAS]
    assert nomes == ["Clã da Névoa", "Clã da Tempestade", "Clã do Sol", "Clã da Sombra"]


def teste_teclas_nao_se_repetem():
    todas = list(CONTROLES_P1.values()) + list(CONTROLES_P2.values())
    assert len(todas) == len(set(todas))
    assert pygame.K_KP0 not in CONTROLES_P2.values()


def teste_gato_comeca_com_vida_cheia():
    g1, g2 = criar_dois_gatos()
    assert g1.vida == g1.vida_max and g1.energia == 0
    assert g1.estado == "livre"


def teste_golpe_so_acerta_depois_da_preparacao():
    g1, g2 = criar_dois_gatos()
    g1.comecar_golpe("morder")
    passar_quadros(g1, g2, ATAQUES["morder"]["preparacao"] - 1)
    assert g2.vida == g2.vida_max          # ainda preparando
    passar_quadros(g1, g2, 3)
    assert g2.vida < g2.vida_max           # agora acertou


def teste_golpe_acerta_uma_vez_so():
    g1, g2 = criar_dois_gatos()
    g1.comecar_golpe("morder")
    passar_quadros(g1, g2, 60)
    assert g2.vida == g2.vida_max - int(ATAQUES["morder"]["dano"] * g1.forca)


def teste_golpe_fora_do_alcance_nao_acerta():
    g1, g2 = criar_dois_gatos()
    g2.rect.x = 800
    g1.comecar_golpe("morder")
    passar_quadros(g1, g2, 60)
    assert g2.vida == g2.vida_max


def teste_nao_ataca_no_meio_de_um_golpe():
    g1, g2 = criar_dois_gatos()
    g1.comecar_golpe("bater")
    g1.comecar_golpe("morder")             # deve ser ignorado
    assert g1.ataque == "bater"


def teste_bater_e_mais_forte_e_mais_lento_que_morder():
    morder, bater = ATAQUES["morder"], ATAQUES["bater"]
    assert bater["dano"] > morder["dano"]
    tempo_morder = morder["preparacao"] + morder["ativo"] + morder["recuperacao"]
    tempo_bater = bater["preparacao"] + bater["ativo"] + bater["recuperacao"]
    assert tempo_bater > tempo_morder


def teste_golpe_atordoa_e_empurra():
    g1, g2 = criar_dois_gatos()
    x_antes = g2.rect.x
    g1.comecar_golpe("bater")
    passar_quadros(g1, g2, ATAQUES["bater"]["preparacao"] + 3)
    assert g2.estado == "atordoado"
    passar_quadros(g1, g2, 5)
    assert g2.rect.x > x_antes             # foi empurrado para longe de g1
    passar_quadros(g1, g2, 80)
    assert g2.estado == "livre"            # o atordoamento acabou


def teste_defender_reduz_o_dano_e_nao_atordoa():
    g1, g2 = criar_dois_gatos()
    teclas = defaultdict(bool)
    teclas[CONTROLES_P2["defender"]] = True
    g1.comecar_golpe("morder")
    passar_quadros(g1, g2, 40, teclas)
    dano = g2.vida_max - g2.vida
    assert 0 < dano < int(ATAQUES["morder"]["dano"] * g1.forca)
    assert g2.estado == "defendendo"


def teste_nao_defende_no_ar():
    g1, g2 = criar_dois_gatos()
    teclas = defaultdict(bool)
    teclas[CONTROLES_P1["saltar"]] = True
    passar_quadros(g1, g2, 1, teclas)      # pulou
    teclas[CONTROLES_P1["defender"]] = True
    passar_quadros(g1, g2, 1, teclas)
    assert g1.estado != "defendendo"


def teste_nao_anda_durante_o_golpe():
    g1, g2 = criar_dois_gatos()
    g1.comecar_golpe("morder")
    x = g1.rect.x
    teclas = defaultdict(bool)
    teclas[CONTROLES_P1["direita"]] = True
    g1.atualizar(teclas)
    assert g1.rect.x == x


def teste_energia_sobe_ao_acertar_e_ao_apanhar():
    g1, g2 = criar_dois_gatos()
    g1.comecar_golpe("morder")
    passar_quadros(g1, g2, 40)
    assert g1.energia == ATAQUES["morder"]["energia"]
    assert g2.energia > 0
    g1.ganhar_energia(1000)
    assert g1.energia == ENERGIA_MAXIMA    # não passa do limite


def teste_vida_nunca_fica_negativa():
    g1, g2 = criar_dois_gatos()
    g2.vida = 1
    g1.comecar_golpe("bater")
    passar_quadros(g1, g2, 40)
    assert g2.vida == 0


def teste_gatos_sobrepostos_sao_separados():
    g1, g2 = criar_dois_gatos()
    g1.rect.x, g2.rect.x = 300, 320
    separar_gatos(g1, g2)
    assert not g1.rect.colliderect(g2.rect)


def teste_gato_nao_sai_da_tela():
    g1, g2 = criar_dois_gatos()
    g1.rect.x = -50
    g1.manter_na_tela()
    assert g1.rect.left == 0


def teste_dois_gatos_do_mesmo_cla_se_distinguem():
    g1, g2 = criar_dois_gatos(0, 0)
    assert g1.cla["id"] == g2.cla["id"]
    assert g1.numero != g2.numero and g1.nome != g2.nome


# roda todos os testes que começam com "teste_"
if __name__ == "__main__":
    acertos = 0
    falhas = 0
    for nome, funcao in list(globals().items()):
        if nome.startswith("teste_"):
            try:
                funcao()
                print("OK     ", nome)
                acertos += 1
            except AssertionError:
                print("FALHOU ", nome)
                falhas += 1
    print()
    print(acertos, "testes passaram,", falhas, "falharam.")
