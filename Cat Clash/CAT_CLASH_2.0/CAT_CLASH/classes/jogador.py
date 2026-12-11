"""classes/jogador.py — Um gato controlado por teclado."""
from classes.gato import Gato


class Jogador(Gato):
    def __init__(self, x, y, cla, nome, controlos, numero):
        super().__init__(x, y, cla, nome, numero)
        self.controlos = controlos

    def atualizar(self, teclas):
        """'teclas' é o resultado de pygame.key.get_pressed()."""
        movimento = int(bool(teclas[self.controlos["direita"]])) - int(bool(teclas[self.controlos["esquerda"]]))
        self.rect.x += movimento * self.velocidade
        if teclas[self.controlos["saltar"]]:
            self.saltar()
        self.defendendo = bool(teclas[self.controlos["defesa"]])
        self.aplicar_gravidade()
