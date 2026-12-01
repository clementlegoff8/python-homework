"""T3 – votre bot : il reçoit l'état de la partie, et répond une direction.

Binôme : (vos deux noms ici)

L'arène appelle move(state, me) à chaque tour ; `me` est l'indice de votre
serpent dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque  # noqa: F401  (pour l'étape 5)

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step  # noqa: F401


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
    safe = []
    for move in DIRECTIONS:
        if len(state.snakes) == 1:
            moves = (move,)
        else:
            moves = (move,state.snakes[1-me].direction)
        if not is_reverse(move,state.snakes[me].direction) and step(state,moves).snakes[me].alive:
            safe.append(move)
    return safe


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre.

    En solo, ce sont les mêmes que safe_moves.
    """
    raise NotImplementedError("étape 7")


def neighbours(state: State, tile: Tile) -> list[tuple[Direction, Tile]]:
    """Les cases libres voisines de `tile`, avec la direction pour y aller."""
    obstacles = {t for snake in state.snakes for t in snake.body}
    result = []
    for d in DIRECTIONS:
        nxt = (tile[0] + d[0], tile[1] + d[1])
        if in_scope(nxt) and nxt not in obstacles:
            result.append((d, nxt))
    return result


def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur)."""
    dist = {start: 0}
    file = deque([start])
    while file:
        tile = file.popleft()
        for _,voisine in neighbours(state,tile):
            if voisine not in dist:
                dist[voisine] = dist[tile] + 1
                file.append(voisine)
    return dist


def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de `start` à `goal`, ou None."""
    firststeps = {nxt: d for d,nxt in neighbours(state,start)}
    file = deque(list(firststeps.keys()))
    while file:
        tile = file.popleft()
        for _,voisine in neighbours(state,tile):
            if voisine not in firststeps:
                firststeps[voisine] = firststeps[tile]
                file.append(voisine)
    if goal in firststeps:
        return firststeps[goal]
    else:
        return None


def move(state: State, me: int) -> Direction:
    safe = safe_moves(state,me)
    firststep = first_step(state,state.snakes[me].head(),state.fruit)
    if firststep in safe:
        return firststep
    elif len(safe) > 0:
        return safe[0]
    # Étape 7 : les directions de sure_moves d'abord, celles de safe_moves à défaut.
    return state.snakes[me].direction
