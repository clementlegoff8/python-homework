"""T1 – Snake procédural : le code de départ (étape 1).

D'après le TP « Snake » de Thierry Parmentelat et Aurélien Noce
(github.com/flotpython/exos-python), réécrit pour le cours AP Python.

Lancez-le avec :  uv run snake.py
Testez-le avec :  uv run pytest
"""

from random import randint

import pygame as pg

# Le plateau : X × Y cases de W × H pixels (étape 3).
X, Y = 30, 30
W, H = 20, 20

UP, DOWN, LEFT, RIGHT = (0, -1), (0, +1), (-1, 0), (+1, 0)


# --- logique du jeu : aucune fonction ici ne dessine -------------------------
# Ces fonctions sont vérifiées par les tests (tests/test_snake.py) :
# gardez leur nom et leurs paramètres.


def in_scope(tile):
    """Vrai si la case `tile` = (x, y) est sur le plateau."""
    return 0 <= tile[0] < X and 0 <= tile[1] < Y


def next_head(snake, direction):
    """La case où arrive la tête (le dernier élément de `snake`)."""
    x,y = snake[-1]
    i,j = direction
    return (x+i,y+j)


def turn(direction, key):
    """La nouvelle direction après l'appui sur la touche `key` (ex. pg.K_UP)."""
    if key == pg.K_UP and direction != DOWN:
        return UP
    elif key == pg.K_DOWN and direction != UP:
        return DOWN
    elif key == pg.K_LEFT and direction != RIGHT:
        return LEFT
    elif key == pg.K_RIGHT and direction != LEFT:
        return RIGHT
    else:
        return direction


def move(snake, direction, fruit):
    """Avance le serpent d'une case, en modifiant la liste `snake` sur place.

    Renvoie ce qui s'est passé : "ate", "moved", "self-bite" ou "out-of-board".
    """
    nexthead = next_head(snake,direction)
    if nexthead == fruit:
        snake.append(nexthead)
        return "ate"
    elif not in_scope(nexthead):
        return "out-of-board"
    elif nexthead in snake:
        return "self-bite"
    else:
        snake.append(nexthead)
        snake.pop(0)
        return "moved"


def random_fruit(snake):
    """Une case libre du plateau, tirée au hasard."""
    x,y = randint(0,X-1), randint(0,Y-1)
    while (x,y) in snake:
        x,y = randint(0,X-1), randint(0,Y-1)
    return (x,y)


# --- la boucle de jeu --------------------------------------------------------

def main():
    pg.init()
    screen = pg.display.set_mode((X*W, Y*H))
    clock = pg.time.Clock()
    snake = [(1, 1), (2, 1), (3, 1)]
    direction = RIGHT
    wanted = RIGHT
    fruit = random_fruit(snake)

    running = True

    while running:
        clock.tick(6)

        # 1. les événements : il faut les lire, sinon la fenêtre ne répond pas
        for event in pg.event.get():
            if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_q):
                running = False
            if event.type == pg.KEYDOWN:
                wanted = event.key
        if not running:
            break

        # 2. l'état (rien pour l'instant)
        direction = turn(direction,wanted)
        action = move(snake,direction,fruit)
        if action == "ate":
            fruit = random_fruit(snake)
        elif action == "out-of-board" or action == "self-bite":
            running = False

        # 3. l'affichage : on prépare l'image en mémoire...
        screen.fill((255,255,255))
        for x in range(X):
            for y in range(Y):
                if (x+y) % 2 == 1:
                    rect = pg.Rect(x*W,y*H,W,H)
                    pg.draw.rect(screen, (200,200,200), rect)
        for case in snake:
            i,j = case
            rect = pg.Rect(W*i,H*j,W,H)
            pg.draw.rect(screen, (0,128,0), rect)
        rectfruit = pg.Rect(W*fruit[0],H*fruit[1],W,H)
        pg.draw.rect(screen, (255,0,0), rectfruit)

        # ... puis on l'envoie à l'écran, une seule fois par tour de boucle
        pg.display.update()
        pg.display.set_caption(f"Score = {len(snake)}")

    print(action)
    print(f"Score final = {len(snake)}")
    pg.quit()

# Ce bloc ne s'exécute que si l'on lance ce fichier (uv run snake.py),
# pas quand un autre fichier fait `import snake` (les tests, par ex.).
if __name__ == "__main__":
    main()
