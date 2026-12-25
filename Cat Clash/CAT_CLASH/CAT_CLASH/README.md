# CAT CLASH - THE CLANS WILL FIGHT

Jogo de luta de gatos feito em Python com Pygame.

## Como instalar e jogar
```
python -m pip install -r requirements.txt
python main.py
```

## Modos de jogo
* **Jogador vs Computador**: 4 níveis, cada um com um Boss. Vencer um Boss abre a arena seguinte.
* **Jogador vs Jogador**: 2 pessoas no mesmo teclado, com todas as arenas abertas (não mexe no progresso).

| Nível | Arena | Boss | Dificuldade | O que faz |
|---|---|---|---|---|
| 1 | Névoa | Guardião da Névoa | Fácil | ataques simples, lento |
| 2 | Tempestade | Fúria da Tempestade | Média | golpes mais fortes e Investida |
| 3 | Sol | Rei Solar | Difícil | combos, defesa, Reflexo Solar e ultimate |
| 4 | Sombra | Senhor das Sombras | Muito difícil | esquiva, contra-ataque, combos, Emboscada e ultimate |

## Progresso
O ficheiro `progresso.txt` é criado sozinho e guarda o número da maior arena desbloqueada (1 a 4).
Se já houver progresso, o jogo pergunta se queres **Continuar** ou **Recomeçar**.

## Controlos
| Ação | Jogador 1 | Jogador 2 |
|---|---|---|
| Esquerda / Direita | A / D | setas esquerda / direita |
| Saltar | W | seta cima |
| Defender (manter) | S | seta baixo |
| Morder | F | , (vírgula) |
| Bater por cima | G | . (ponto) |
| Habilidade do clã | H | / (barra) |
| Ultimate (energia cheia) | R | Shift direito |
| Esquiva | Q | Ctrl direito |

Menus: setas ou W/S e ENTER, ou o rato. ESC volta. Na luta, ESC pausa.

## Habilidades dos clãs
* **Névoa - Passos Fantasmas**: corre e atravessa o adversário, sem dano.
* **Tempestade - Investida Trovejante**: avisa e depois avança, empurrando.
* **Sol - Reflexo Solar**: devolve um golpe (não protege do ultimate).
* **Sombra - Emboscada**: mostra uma sombra e aparece atrás do adversário.

## Ficheiros
```
main.py        início, menus, escolhas e progressão
jogadores.py   clãs, controlos, classe Gato e habilidades
combate.py     valores do jogo, golpes, esquiva, combos e ultimate
arenas.py      arenas, Bosses (inteligência artificial), desenho e a luta
progresso.py   guardar e ler o progresso
```
Os gráficos são provisórios (formas simples).
