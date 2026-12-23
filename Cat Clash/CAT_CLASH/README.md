# CAT CLASH - THE CLANS WILL FIGHT

Jogo de luta de gatos feito em Python com Pygame.
**Modo Arena**: luta para 2 jogadores no mesmo teclado.

## Como instalar e rodar
```
python -m pip install -r requirements.txt
python main.py
```
Para rodar os testes: `python testes.py`

## Controles
| Ação | Jogador 1 | Jogador 2 |
|---|---|---|
| Esquerda / Direita | A / D | setas esquerda / direita |
| Saltar | W | seta cima |
| Defender (segurar) | S | seta baixo |
| Morder | F | , (vírgula) |
| Bater por cima | G | . (ponto) |

Nos menus: setas (ou W/S) e ENTER. ESC volta. Na luta, ESC pausa.

## Como a luta funciona
* Cada golpe tem 3 fases: **preparação** (contorno cinza), **ativo** (contorno branco, é quando acerta) e **recuperação**.
* "Bater por cima" é mais forte e mais lento que "Morder".
* Levar um golpe empurra e atordoa o gato. Defender (parado, no chão) reduz o dano.
* A barra de energia sobe ao acertar e ao apanhar (ainda não tem uso).

## Arquivos
```
main.py                 começa o jogo e troca de tela
config.py               tamanho da janela, cores, teclas, golpes, arenas
classes/gato.py         a classe Gato (movimento, golpes, desenho)
sistemas/combate.py     acertos, dano e colisão entre os gatos
menus/interface.py      funções de desenho e o menu de opções
menus/menu_principal.py menu principal e tela de controles
menus/menu_arena.py     escolha de clã, nome e arena
modos/modo_arena.py     a luta
dados/personagens.json  os 4 clãs
testes.py               testes simples
```

## Ainda falta fazer
Esquiva, combos, ultimate, habilidades dos clãs, arte final e sons.
Os desenhos atuais são provisórios (formas simples).
