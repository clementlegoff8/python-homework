from collections.abc import Callable

Score = Callable[[float, float], float]

#----- Étape 1 ----------------------------------------------------------------------

def fabrique(a:float, b:float, c:float) -> Score:
    def score(x:float,y:float) -> float:
        return a*x + b*y + c
    return score

score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2

#----- Étape 2 ----------------------------------------------------------------------

def table(score:Score) -> list[int]:
    t = []
    for x,y in [(0,0),(0,1),(1,0),(1,1)]:
        if score(x,y)>0:
            t.append(1)
        else:
            t.append(0)
    return t

#print(table(score))

#Pour le ET :
a,b,c = 1,1,-1
assert table(fabrique(a,b,c)) == [0, 0, 0, 1]

# Q1 – XOR avec un seul score affine et un seuil (étape 2)
# Possible ou impossible ? Impossible
# Justification valable pour tous les coefficients réels : on a le système suivant
# c <= 0 (1) ; a + c > 0 (2) ; b + c > 0 (3) ; a + b + c <= 0 (4)
# En sommant (2) et (3) on a : a + b + 2c > 0 (5)
# En sommant (1) et (4) on a : a + b + 2c <= 0 (6)
# (5) et (6) sont en contradiction directe, donc le système n'a pas de solution

#----- Étape 3 ----------------------------------------------------------------------

class Neurone:
    def __init__(self, a:float, b:float, c:float) -> None:
        self.a = a
        self.b = b
        self.c = c
    
    def __call__(self, x:float, y:float) -> float:
        return self.a * x + self.b * y + self.c

et = Neurone(a,b,c)
assert table(et) == [0, 0, 0, 1]
n = Neurone(2, -1, 1)
assert n(3, 4) == fabrique(2, -1, 1)(3, 4)