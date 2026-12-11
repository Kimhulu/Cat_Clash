"""classes/jogador.py — Um gato controlado por teclado."""
from classes.gato import EstadoGato, Gato


class Jogador(Gato):
    def __init__(self, x, y, cla, nome, controlos, numero):
        super().__init__(x, y, cla, nome, numero)
        self.controlos = controlos

    def atualizar(self, teclas, agora):
        """
        'teclas' = pygame.key.get_pressed(); 'agora' = milissegundos.
        Regras: só anda e salta quando LIVRE. A defesa exige estar parado no chão.
        """
        self.atualizar_estado(agora)

        if self.estado in (EstadoGato.LIVRE, EstadoGato.DEFENDENDO):
            quer_defender = bool(teclas[self.controlos["defesa"]]) and self.no_chao
            self.estado = EstadoGato.DEFENDENDO if quer_defender else EstadoGato.LIVRE

        if self.estado == EstadoGato.LIVRE:
            movimento = int(bool(teclas[self.controlos["direita"]])) - int(bool(teclas[self.controlos["esquerda"]]))
            self.rect.x += movimento * self.velocidade
            if teclas[self.controlos["saltar"]]:
                self.saltar()

        self.atualizar_fisica()
