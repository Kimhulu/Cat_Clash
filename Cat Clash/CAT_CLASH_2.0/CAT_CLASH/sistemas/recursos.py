"""
sistemas/recursos.py — Carregamento seguro de recursos (fontes, imagens, JSON).

Regra deste arquivo: se um recurso não existir, o jogo NÃO deve quebrar com
um erro confuso. Ele usa uma alternativa (fonte do sistema, sem imagem) ou
mostra uma mensagem clara em português.
"""
import json

import pygame

from config import PASTA_ASSETS


class DadosInvalidos(Exception):
    """Erro de leitura/validação de um arquivo de dados (.json)."""


# ------------------------------------------------------------------- JSON
def ler_json(caminho):
    """Lê um arquivo .json e devolve seu conteúdo, com erros claros."""
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except FileNotFoundError as erro:
        raise DadosInvalidos(f"Arquivo de dados não encontrado: {caminho}") from erro
    except json.JSONDecodeError as erro:
        raise DadosInvalidos(
            f"O arquivo '{getattr(caminho, 'name', caminho)}' tem um erro de "
            f"formatação na linha {erro.lineno}: {erro.msg}"
        ) from erro


# ------------------------------------------------------------------ Fontes
_cache_fontes = {}


def carregar_fonte(tamanho, negrito=False):
    """
    Devolve uma fonte. Se existir um .ttf/.otf em assets/fontes/, usa o
    primeiro encontrado; caso contrário usa a fonte "arial" do sistema.
    As fontes ficam em cache, pois criar fontes a cada quadro seria lento.
    """
    chave = (tamanho, negrito)
    if chave in _cache_fontes:
        return _cache_fontes[chave]

    fonte = None
    pasta = PASTA_ASSETS / "fontes"
    if pasta.exists():
        arquivos = sorted(pasta.glob("*.ttf")) + sorted(pasta.glob("*.otf"))
        for arquivo in arquivos:
            try:
                fonte = pygame.font.Font(str(arquivo), tamanho)
                break
            except (pygame.error, OSError) as erro:
                print(f"[AVISO] Não foi possível carregar a fonte {arquivo.name}: {erro}")
    if fonte is None:
        fonte = pygame.font.SysFont("arial", tamanho, bold=negrito)

    _cache_fontes[chave] = fonte
    return fonte


# ------------------------------------------------------------------ Imagens
_imagens_com_aviso = set()


def caminho_asset(*partes):
    """Monta um caminho dentro de assets/, ex.: caminho_asset('arenas','a.png')."""
    return PASTA_ASSETS.joinpath(*partes)


def carregar_imagem(*partes):
    """
    Carrega uma imagem de assets/. Se não existir, devolve None (e avisa uma
    única vez no terminal), para que o chamador use um placeholder.
    """
    caminho = caminho_asset(*partes)
    try:
        return pygame.image.load(str(caminho))
    except (pygame.error, FileNotFoundError, OSError) as erro:
        if caminho not in _imagens_com_aviso:
            _imagens_com_aviso.add(caminho)
            print(f"[AVISO] Imagem não carregada ({caminho}): {erro}")
        return None
