"""T3 – votre bot : il reçoit l'état de la partie, et répond une direction.

Binôme : Clément Le Goff (tout seul)

Bonus : 1, 2, 3

L'arène appelle move(state, me) à chaque tour ; `me` est l'indice de votre
serpent dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
    safe = []
    for d in DIRECTIONS:
        if len(state.snakes) == 1:
            moves = (d,)
        else:
            if me == 0:
                moves = (d,state.snakes[1].direction)
            else:
                moves = (state.snakes[0].direction,d)
        if not is_reverse(d,state.snakes[me].direction) and step(state,moves).snakes[me].alive:
            safe.append(d)
    return safe


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre.

    En solo, ce sont les mêmes que safe_moves.
    """
    if len(state.snakes) == 1:
        return safe_moves(state, me)
    else:
        sure = []
        for d_me in safe_moves(state, me):
            survie = True
            for d in DIRECTIONS:
                if me == 0:
                    moves = (d_me,d)
                else:
                    moves = (d,d_me)
                if not step(state,moves).snakes[me].alive:
                    survie = False
                    break
            if survie:
                sure.append(d_me)
        return sure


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

def room(state: State, me: int, d: Direction) -> int:
    """Le nombre de case que notre tête peut atteindre après le coup d, et 0 si le coup nous tue"""
    if len(state.snakes) == 1:
        moves = (d,)
    else:
        if me == 0:
            moves = (d,state.snakes[1].direction)
        if me == 1:
            moves = (state.snakes[0].direction,d)
    newstate = step(state,moves)
    if not newstate.snakes[me].alive:
        return 0
    else:
        return len(distances(newstate,newstate.snakes[me].head()))


def move(state: State, me: int) -> Direction:
    safe = safe_moves(state, me)
    sure = sure_moves(state, me)
    firststep = first_step(state,state.snakes[me].head(),state.fruit)
    if firststep in sure and room(state,me,firststep) >= len(state.snakes[me].body):
        return firststep
    elif len(sure) > 0:
        m = sure[0]
        for d in sure:
            if room(state,me,d) > room(state,me,m):
                m = d
        return m
    elif firststep in safe:
        return firststep
    elif len(safe) > 0:
        return safe[0]
    else:
        return state.snakes[me].direction
