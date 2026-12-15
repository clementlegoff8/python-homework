#----- Étape 1 ----------------------------------------------------------------------

def fabrique(a,b,c):
    def score(x,y):
        return a*x + b*y + c
    return score

score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2

#----- Étape 2 ----------------------------------------------------------------------

def table(score):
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
# Or (1) est équivalent à : -c > 0 (6)
# En sommant (5) et (6) on a : a + b + c > 0 (7)
# (7) est en contradiction directe avec (4), donc le système n'a pas de solutions

