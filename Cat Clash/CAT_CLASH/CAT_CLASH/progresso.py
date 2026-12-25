# progresso.py - guarda e lê a maior arena desbloqueada (só do modo contra o computador)
import os

# o ficheiro fica na mesma pasta do jogo
FICHEIRO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progresso.txt")


def guardar_progresso(nivel):
    with open(FICHEIRO, "w") as ficheiro:
        ficheiro.write(str(nivel))


def carregar_progresso():
    # devolve um número de 1 a 4
    if not os.path.exists(FICHEIRO):
        guardar_progresso(1)          # primeira vez: cria o ficheiro
    with open(FICHEIRO, "r") as ficheiro:
        texto = ficheiro.read().strip()
    if texto in ("1", "2", "3", "4"):
        return int(texto)
    return 1                          # ficheiro estragado: começa do início


def recomecar_progresso():
    guardar_progresso(1)


def registar_vitoria(nivel_vencido):
    # vencer o Boss do nível N desbloqueia o nível N + 1 (no máximo 4).
    # Devolve True se desbloqueou uma arena nova.
    novo = min(4, nivel_vencido + 1)
    if novo > carregar_progresso():
        guardar_progresso(novo)
        return True
    return False
