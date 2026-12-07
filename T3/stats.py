from arena import *
from game import *


def cause(before: State,after: State,i: int) -> str:
    snake_before = before.snakes[i]
    snake_after = after.snakes[i]
    if snake_after.alive:
        return None
    nexthead = next_head(snake_before,snake_after.direction)
    if not in_scope(nexthead):
        return "mur"
    elif nexthead in {tile for tile in snake_before.body}:
        return "lui-même"
    elif nexthead in {tile for tile in before.snakes[1-i].body}:
        return "l'autre"
    else:
        return "tête-contre-tête"

def play_stat(bots,seed: int) -> list[str]:
    """Joue une partie jusqu'au bout ; renvoie la cause de mort."""
    state = new_game(seed, players=len(bots))
    causes = [None for bot in bots]
    while not is_over(state):
        moves = []
        for me, bot in enumerate(bots):
            move = bot.move(state, me)
            if move not in DIRECTIONS:
                move = state.snakes[me].direction
            moves.append(move)
        before = state
        state = step(state, tuple(moves))
        for i in range(len(bots)):
            causes[i] = cause(before,state,i)
    return causes

def solo_stat(name: str, seeds: range) -> None:
    bot = load(name)
    compte_causes = {"mur":0, "lui-même":0, "l'autre":0, "tête-contre-tête":0}
    for seed in seeds:
        cause = play_stat([bot],seed)[0]
        if cause != None:
            compte_causes[cause] = compte_causes[cause] + 1
    print(f"{name} : " + ", ".join(f"{n} {ncause}" for ncause,n in compte_causes.items()) + f" (sur {len(seeds)} parties)")

def duel_stat(name0: str, name1: str, seeds: range) -> None:
    bots = load(name0), load(name1)
    compte_causes_0 = {"mur":0, "lui-même":0, "l'autre":0, "tête-contre-tête":0}
    compte_causes_1 = {"mur":0, "lui-même":0, "l'autre":0, "tête-contre-tête":0}
    comptes = [compte_causes_0,compte_causes_1]
    for seed in seeds:
        for swap in (False, True):
            order = (1, 0) if swap else (0, 1)  # order[i] : le bot qui joue le serpent i
            causes = play_stat([bots[order[0]], bots[order[1]]], seed)
            for i in range(2):
                cause = causes[order[i]]
                if cause != None:
                    comptes[order[i]][cause] = comptes[order[i]][cause] + 1
    total = 2 * len(seeds)
    print(f"{name0} : " + ", ".join(f"{n} {ncause}" for ncause,n in compte_causes_0.items()) + f" (sur {total} parties)")
    print(f"{name1} : " + ", ".join(f"{n} {ncause}" for ncause,n in compte_causes_1.items()))

def main() -> None:
    ap = argparse.ArgumentParser(description="Les stats du tournoi de bots Snake.")
    ap.add_argument("bots", nargs="+", help="un bot (solo) ou deux (duel)")
    ap.add_argument("-n", type=int, default=20, help="nombre de graines")
    args = ap.parse_args()
    seeds = range(args.n)
    if len(args.bots) == 1:
        solo_stat(args.bots[0], seeds)
    else:
        duel_stat(args.bots[0], args.bots[1], seeds)

if __name__ == "__main__":
    main()