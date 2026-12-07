from itertools import combinations

from arena import *
from game import *


def match(name0: str, name1: str, seeds: range) -> list[int]:
    """Liste des points des 2 bots sur plusieurs parties"""
    bots = load(name0), load(name1)
    points = [0, 0]
    for seed in seeds:
        for swap in (False, True):
            order = (1, 0) if swap else (0, 1)  # order[i] : le bot qui joue le serpent i
            end = play([bots[order[0]], bots[order[1]]], seed)
            w = winner(end)
            if w is None:
                points[0] += 1
                points[1] += 1
            else:
                points[order[w]] += 3
    return points

def main():
    ap = argparse.ArgumentParser(description="Le tournoi de bots Snake.")
    ap.add_argument("bots", nargs="+", help="un à cinq bots")
    ap.add_argument("-n", type=int, default=20, help="nombre de graines")
    args = ap.parse_args()
    seeds = range(args.n)
    total = {bot:0 for bot in args.bots}
    for a,b in combinations(args.bots,2):
        points = match(a,b,seeds)
        total[a] += points[0]
        total[b] += points[1]
    liste_finale = [(pts,bot) for bot,pts in total.items()]
    classement = sorted(liste_finale, reverse=True)
    print(f"Classement (sur {2*len(seeds)} parties jouées entre chaque paire de bots) :")
    i = 0
    for pts,bot in classement:
        i += 1  # noqa: SIM113
        print(f"{i}. {bot} : {pts} points.")

if __name__ == "__main__":
    main()