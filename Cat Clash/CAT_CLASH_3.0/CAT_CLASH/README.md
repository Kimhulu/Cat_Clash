# CAT CLASH — THE CLANS WILL FIGHT

Jogo 2D de gatos feito em **Python + Pygame**, com dois modos independentes:

* **Modo História** — campanha individual (**ainda não implementado**).
* **Modo Arena** — luta para dois jogadores locais (**em desenvolvimento**).

## Estado atual (Etapas 2, 3, 4 parcial e sub-etapa 5A)

| Item | Estado |
|---|---|
| Janela, ciclo principal e gestão de estados | IMPLEMENTADO |
| Menu principal, menu da História, tela de controles | IMPLEMENTADO |
| Seleção da Arena (clã, nome, arena) para 2 jogadores | IMPLEMENTADO |
| Quatro clãs corretos (dados em `dados/personagens.json`) | IMPLEMENTADO |
| Estados de combate (livre, atacando, defendendo, atordoado...) | IMPLEMENTADO (5A) |
| Morder e Bater por cima, com preparação, golpe e recuperação | IMPLEMENTADO (5A) |
| Knockback, atordoamento, invulnerabilidade curta, interrupção | IMPLEMENTADO (5A) |
| Barra de energia (carrega ao acertar e ao apanhar) | IMPLEMENTADO (5A) |
| Defesa (só parado no chão) | IMPLEMENTADO |
| Esquiva | PENDENTE (5B) |
| Combos | PENDENTE (5C) |
| Ultimate (agarrar e chutar) | PENDENTE (5D) |
| Habilidades exclusivas dos clãs | PENDENTE (5E) |
| Equilíbrio entre clãs | PENDENTE (após 5E) |
| Modo História, save, missões, relações, finais | PENDENTE (Etapas 7 e 8) |
| Arte definitiva, animações e áudio | PENDENTE (Etapa 9) |

Todos os gráficos e todos os números de combate são **provisórios**.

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
| Defender (segurar, parado no chão) | S | Seta baixo |
| Morder | F | , (vírgula) |
| Bater por cima | G | . (ponto) |
| Habilidade do clã (5E) | H | / (barra) |
| Ultimate (5D) | R | Shift direito |
| Esquiva (5B) | Q | Ctrl direito |

Menus: setas (ou W/S) navegam, ENTER confirma, ESC volta. Na luta, ESC pausa.

## Como o combate funciona (5A)
Cada golpe tem 3 fases: **preparação** (contorno cinza: o adversário pode reagir),
**ativo** (contorno branco: só aqui acerta) e **recuperação** (vulnerável).
Acertar empurra e atordoa o alvo; depois do atordoamento há uma folga de 250 ms sem
poder ser atingido. *Bater por cima* interrompe um golpe em preparação; *Morder* não.

## Estrutura
```
CAT_CLASH/
├── main.py                 ponto de entrada
├── config.py               constantes e controles
├── classes/                gato (estados), jogador, ataque (golpes e hitbox)
├── sistemas/               gerenciador (ciclo e estados), recursos, selecao, arena, combate, colisoes
├── menus/                  menus, tela de controles, seleção, desenho da interface
├── modos/                  modo_arena.py (modo_historia.py virá na Etapa 7)
├── dados/                  personagens.json, arenas.json
├── assets/                 (vazio por enquanto: personagens, cenarios, arenas, efeitos, musica, fontes)
└── tests/                  testes automáticos
```
