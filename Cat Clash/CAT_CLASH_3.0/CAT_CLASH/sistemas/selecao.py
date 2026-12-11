"""
sistemas/selecao.py — Carrega e valida os dados dos quatro clãs.

Os clãs ficam em dados/personagens.json. IMPORTANTE: os clãs NÃO têm nome
de gato. O nome do gato é digitado pelo jogador e guardado separadamente.
"""
from config import PASTA_DADOS
from sistemas.recursos import DadosInvalidos, ler_json

_CAMPOS_COR = ("cor", "cor_secundaria", "cor_olhos")
_CAMPOS_TEXTO = ("id", "nome", "descricao")


def _validar_cor(valor, campo, id_cla):
    ok = (
        isinstance(valor, list)
        and len(valor) == 3
        and all(isinstance(c, int) and 0 <= c <= 255 for c in valor)
    )
    if not ok:
        raise DadosInvalidos(f"Clã '{id_cla}': o campo '{campo}' deve ser [R, G, B] com valores de 0 a 255.")
    return tuple(valor)


def _validar_cla(item):
    if not isinstance(item, dict):
        raise DadosInvalidos("Cada clã em personagens.json deve ser um objeto { ... }.")
    id_cla = item.get("id", "(sem id)")

    for campo in _CAMPOS_TEXTO:
        if not isinstance(item.get(campo), str) or not item[campo].strip():
            raise DadosInvalidos(f"Clã '{id_cla}': falta o campo de texto '{campo}'.")

    cla = {campo: item[campo] for campo in _CAMPOS_TEXTO}
    for campo in _CAMPOS_COR:
        cla[campo] = _validar_cor(item.get(campo), campo, id_cla)

    vida, velocidade, forca = item.get("vida"), item.get("velocidade"), item.get("forca")
    if not isinstance(vida, (int, float)) or vida <= 0:
        raise DadosInvalidos(f"Clã '{id_cla}': 'vida' deve ser um número maior que zero.")
    if not isinstance(velocidade, int) or velocidade <= 0:
        raise DadosInvalidos(f"Clã '{id_cla}': 'velocidade' deve ser um número inteiro maior que zero.")
    if not isinstance(forca, (int, float)) or forca <= 0:
        raise DadosInvalidos(f"Clã '{id_cla}': 'forca' deve ser um número maior que zero.")
    cla.update(vida=vida, velocidade=velocidade, forca=forca)

    habilidade = item.get("habilidade")
    if (
        not isinstance(habilidade, dict)
        or not isinstance(habilidade.get("nome"), str)
        or not isinstance(habilidade.get("descricao"), str)
    ):
        raise DadosInvalidos(f"Clã '{id_cla}': 'habilidade' precisa de 'nome' e 'descricao'.")
    cla["habilidade"] = {"nome": habilidade["nome"], "descricao": habilidade["descricao"]}
    return cla


def carregar_clas(caminho=None):
    """Devolve a lista de clãs (dicionários validados)."""
    caminho = caminho or (PASTA_DADOS / "personagens.json")
    dados = ler_json(caminho)
    lista = dados.get("clas") if isinstance(dados, dict) else None
    if not isinstance(lista, list) or not lista:
        raise DadosInvalidos("personagens.json deve conter uma lista não vazia em 'clas'.")
    return [_validar_cla(item) for item in lista]
