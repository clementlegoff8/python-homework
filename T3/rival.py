"""Autre stratégie : rival chasse la tête de son adversaire"""

from bot import first_step, safe_moves, sure_moves
from game import Direction, State


def move(state: State, me : int) -> Direction:
    safe = safe_moves(state, me)
    sure = sure_moves(state, me)
    if len(state.snakes) == 1: #en solo, pas de différence
        firststep = first_step(state,state.snakes[me].head(),state.fruit)
    else: #en duel, la case visée est la tête de l'adversaire
        firststep = first_step(state,state.snakes[me].head(),state.snakes[1-me].head())
    if firststep in sure: #le reste de la fonction fait comme bot
        return firststep
    elif len(sure) > 0:
        return sure[0]
    elif firststep in safe:
        return firststep
    elif len(safe) > 0:
        return safe[0]
    else:
        return state.snakes[me].direction