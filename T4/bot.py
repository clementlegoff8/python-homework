"""T4 – vos bots : des bots fabriqués par une fonction, et leurs réglages.

Nom : Clément Le Goff

Réglages essayés (étape 6) : pour chacun, ce que donnent
uv run arena.py <bot> reference   et   uv run arena.py <bot> hasard

|    bot    | contre reference | contre hasard |  (nombre de victoires sur 20 parties)
|-----------|------------------|---------------|
| gourmand  |         7        |      15       |
| spacieux  |         3        |       3       |
|territorial|        17        |      15       |
| melange1  |         9        |       9       |
| melange2  |        10        |      14       |
| melange3  |        10        |      18       |
| melange4  |         7        |      15       |
| melange5  |         7        |      15       |
| melange6  |         7        |      15       |
| melange7  |        16        |      14       | 
| melange8  |        13        |      12       |
| melange9  |         7        |      10       |
| melange10 |        15        |      15       |
| melange11 |        15        |      15       |
| melange12 |        17        |      15       |
| melange13 |        17        |      15       |
| melange14 |         4        |       7       |
| melange15 |         4        |       5       |

Celui qui entre au tournoi, et pourquoi : territorial, car il a la plus grande somme de
victoires contre reference et hasard (pareil que melange12 et melange13, qui correspondent
à un mélange territorial + 0.1 * spacieux et territorial + 0.01 * spacieux, mais en faisant
s'affronter territorial avec ces mélanges ça donne 20 matchs nuls, ce qui laisse supposer
que la partie spacieux ne fait aucune différence)
"""

from collections import deque
from functools import cache  #(pour l'étape 5)

from game import DIRECTIONS, Direction, State, Tile, X, Y, in_scope, is_reverse, step

# --- le T3, corrigé (déjà écrit) -------------------------------------------------


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit."""
    snake = state.snakes[me]
    safe = []
    for d in DIRECTIONS:
        if is_reverse(d, snake.direction):
            continue
        moves = [s.direction for s in state.snakes]
        moves[me] = d
        if step(state, tuple(moves)).snakes[me].alive:
            safe.append(d)
    return safe


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre."""
    if len(state.snakes) == 1:
        return safe_moves(state, me)
    other = 1 - me
    sure = []
    for d in safe_moves(state, me):
        survives = True
        for e in DIRECTIONS:
            moves = [d, d]
            moves[other] = e
            if not step(state, tuple(moves)).snakes[me].alive:
                survives = False
        if survives:
            sure.append(d)
    return sure

#State peut servir de clé car c'est une dataclass frozen avec des attributs immuables
#donc State est hashable et peut servir de clé dans le dictionnaire cache.
#Si Snake.body était une liste, qui n'est pas hashable, State ne serait plus hashable
#non plus, et donc on aurait une erreur au moment de l'appel à distances, car
#State ne peut plus servir de clé du dictionnaire cache.

@cache
def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur).

    Le parcours du T3, en plus rapide : les obstacles sont calculés une fois par appel,
    et non plus pour chaque case visitée (c'était l'indice du bonus 5).
    """
    obstacles = {t for snake in state.snakes for t in snake.body}
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = tile = queue.popleft()
        for nxt in ((x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)):
            if in_scope(nxt) and nxt not in obstacles and nxt not in dist:
                dist[nxt] = dist[tile] + 1
                queue.append(nxt)
    return dist


def after(state: State, me: int, d: Direction) -> State:
    """L'état après mon coup `d`, si l'autre va tout droit."""
    moves = [s.direction for s in state.snakes]
    moves[me] = d
    return step(state, tuple(moves))


def territory(state: State, me: int, d: Direction) -> int:
    """Après le coup `d`, le nombre de cases où ma tête arrive strictement avant l'autre."""
    nxt = after(state, me, d)
    mine = distances(nxt, nxt.snakes[me].head())
    if len(nxt.snakes) == 1:
        return len(mine)
    theirs = distances(nxt, nxt.snakes[1 - me].head())
    return sum(1 for tile, n in mine.items() if n < theirs.get(tile, X * Y))


# --- étape 1 : trier les coups ------------------------------------------------------


def ranked(state: State, me: int, moves: list[Direction], score) -> list[Direction]:
    """Les coups, du meilleur au moins bon selon `score(state, me, d)` (plus grand = mieux)."""
    return sorted(moves, key=lambda d: score(state,me,d), reverse=True)


# --- étape 2 : deux scores ----------------------------------------------------------


def greedy(state: State, me: int, d: Direction) -> int:
    """Moins la distance au fruit après le coup `d` : plus on est près, plus c'est grand."""
    dist = distances(after(state,me,d),after(state,me,d).snakes[me].head())
    return -dist.get(state.fruit,X*Y)


def roomy(state: State, me: int, d: Direction) -> int:
    """Le nombre de cases que ma tête peut encore atteindre après le coup `d`."""
    dist = distances(after(state,me,d),after(state,me,d).snakes[me].head())
    return len(dist)


# --- étape 3 : la fabrique ----------------------------------------------------------


def make_bot(score):
    """Un bot qui joue, parmi les coups sûrs, celui que `score` préfère."""
    def move(state,me):
        distances.cache_clear()
        snake = state.snakes[me]
        safe = sure_moves(state, me)
        if not safe:
            safe = safe_moves(state, me)
        if not safe:
            return snake.direction
        return ranked(state,me,safe,score)[0]

    return move


# --- étape 4 : mélanger deux scores ----------------------------------------------------


def mix(a, b, w: float):
    """Le score a + w × b."""
    def new_score(state,me,d):
        return a(state,me,d) + w * b(state,me,d)
    return new_score

#La version avec lambda ne marche pas car le w dans le lambda est cherché uniquement
#quand on a besoin de lui, pas au moment où les bots sont créés. Or on a besoin de lui
#quand les bots jouent, et à ce moment la boucle est finie et w = 1. Donc w = 1 pour
#les trois bots et ils jouent pareil.

#La version avec mix n'a pas ce souci car le w est cherché au moment de la création
#des bots, car c'est un argument de la fonction mix qui est appelée.

# --- les bots -------------------------------------------------------------------------
# Étape 3 : fabriquez vos bots ici, un par ligne (gourmand = make_bot(greedy)…).

gourmand = make_bot(greedy)
spacieux = make_bot(roomy)
territorial = make_bot(territory)
melange1 = make_bot(mix(greedy, territory, 1))
melange2 = make_bot(mix(greedy, territory, 0.1))
melange3 = make_bot(mix(greedy, territory, 0.01))
melange4 = make_bot(mix(greedy, roomy, 1))
melange5 = make_bot(mix(greedy, roomy, 0.1))
melange6 = make_bot(mix(greedy, roomy, 0.01))
melange7 = make_bot(mix(roomy, territory, 1))
melange8 = make_bot(mix(roomy, territory, 0.1))
melange9 = make_bot(mix(roomy, territory, 0.01))
melange10 = make_bot(mix(territory, greedy, 0.1))
melange11 = make_bot(mix(territory, greedy, 0.01))
melange12 = make_bot(mix(territory, roomy, 0.1))
melange13 = make_bot(mix(territory, roomy, 0.01))
melange14 = make_bot(mix(roomy, greedy, 0.1))
melange15 = make_bot(mix(roomy, greedy, 0.01))

move = territorial