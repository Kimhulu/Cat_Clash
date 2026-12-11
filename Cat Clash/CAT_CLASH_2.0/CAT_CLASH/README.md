# CAT CLASH — THE CLANS WILL FIGHT

Jogo 2D de gatos feito em **Python + Pygame**, com dois modos independentes:

* **Modo História** — campanha individual (**ainda não implementado**).
* **Modo Arena** — luta para dois jogadores locais (**em desenvolvimento**).

## Estado atual (Etapas 2, 3 e parte da 4)

| Item | Estado |
|---|---|
| Janela, ciclo principal e gestão de estados | IMPLEMENTADO |
| Menu principal, menu da História, tela de controles | IMPLEMENTADO |
| Seleção da Arena (clã, nome, arena) para 2 jogadores | IMPLEMENTADO |
| Luta na Arena com um ataque básico, defesa e salto | IMPLEMENTADO (provisório) |
| Quatro clãs corretos (dados em `dados/personagens.json`) | IMPLEMENTADO |
| Morder, bater por cima, ultimate, combos, esquiva | PENDENTE (Etapa 5) |
| Habilidades exclusivas dos clãs | PENDENTE (Etapa 5) |
| Modo História, save, missões, relações, finais | PENDENTE (Etapas 7 e 8) |
| Arte definitiva, animações e áudio | PENDENTE (Etapa 9) |

Todos os gráficos são **provisórios** (formas do Pygame).

## Instalação
```bash
python -m pip install -r requirements.txt
```

## Executar
```bash
python main.py
```

## Testes
```bash
python -m unittest discover -s tests -v
```

## Controles
| Ação | Jogador 1 | Jogador 2 |
|---|---|---|
| Esquerda / Direita | A / D | Seta esquerda / direita |
| Saltar | W | Seta cima |
| Atacar | F | L |
| Defender (segurar) | G | K |

Menus: setas (ou W/S) navegam, ENTER confirma, ESC volta. Na luta, ESC pausa.

## Estrutura
```
CAT_CLASH/
├── main.py                 ponto de entrada
├── config.py               constantes e controles
├── classes/                gato, jogador, ataque
├── sistemas/               gerenciador (ciclo e estados), recursos, selecao, arena, combate, colisoes
├── menus/                  menus, tela de controles, seleção, desenho da interface
├── modos/                  modo_arena.py (modo_historia.py virá na Etapa 7)
├── dados/                  personagens.json, arenas.json
├── assets/                 (vazio por enquanto: personagens, cenarios, arenas, efeitos, musica, fontes)
└── tests/                  testes automáticos
```
