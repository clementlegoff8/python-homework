from collections.abc import Callable
from math import isclose

from micrograd.engine import Value

Score = Callable[[float, float], float]

def fabrique(a:float, b:float, c:float) -> Score:
    def score(x:float,y:float) -> float:
        return a*x + b*y + c
    return score

score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2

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

class Neurone:
    def __init__(self, a:Value, b:Value, c:Value) -> None:
        self.a = a
        self.b = b
        self.c = c
    
    def __call__(self, x:float | Value, y:float | Value) -> Value:
        return self.a * x + self.b * y + self.c

    def parametres(self):
        return [self.a,self.b,self.c]

def score_et(x:float,y:float) -> float:
    return et(x,y).data

et = Neurone(Value(a),Value(b),Value(c))
assert table(score_et) == [0, 0, 0, 1]
n = Neurone(Value(2), Value(-1), Value(1))
assert n(3, 4).data == fabrique(2, -1, 1)(3, 4)
assert n(3,4).data == 3

resultat = n(3,4)
resultat.backward()
#for i in range(3):
    #print(n.parametres()[i].data,n.parametres()[i].grad)

# Q2 – Effet du biais sur le score (étape 4.4)
# Si c augmente de 1, le score de 1
# Pourquoi cette variation ne dépend-elle ni de x ni de y ? Car c n'est multiplié ni par x ni par y

# Q3 – Signaux pour (0, 1) avant apprentissage (étape 5.1)
# Gauche | score = 0.6 * 0 - 0.6 * 1 - 0.1 = -0.7 | après ReLU = 0
# Droite | score = -0.6 * 0 + 0.6 * 1 - 0.1 = 0.5 | après ReLU = 0.5

gauche = Neurone(Value(0.6),Value(-0.6),Value(-0.1))
droite = Neurone(Value(-0.6),Value(0.6),Value(-0.1))
sortie = Neurone(Value(0.5),Value(0.5),Value(0.1))

def reseau(x,y):
    return sortie(gauche(x,y).relu(),droite(x,y).relu())

assert isclose(reseau(0, 0).data, 0.10)
assert isclose(reseau(0, 1).data, 0.35)
assert isclose(reseau(1, 0).data, 0.35)
assert isclose(reseau(1, 1).data, 0.10)

exemples = [(0,0,0),(0,1,1),(1,0,1),(1,1,0)]

def perte():
    d = 0
    for x,y,c in exemples:
        d += (reseau(x,y)-c)**2
    return d

assert isclose(perte().data, 0.865)

prt = perte()
prt.backward()
#print(sortie.c.data, sortie.c.grad)

parametres = []
for i in range(3):
    parametres.append(gauche.parametres()[i])
for i in range(3):
    parametres.append(droite.parametres()[i])
for i in range(3):
    parametres.append(sortie.parametres()[i])
assert len(parametres) == 9

def entraine(tours, pas):
    for _ in range(tours):
        for p in parametres:
            p.grad = 0
        loss = perte()
        loss.backward()
        for p in parametres:
            p.data = p.data - pas * p.grad

entraine(100,0)
#print(perte().data)
entraine(1,0.05)
assert isclose(sortie.c.data, 0.21)
entraine(99,0.05)
#print(perte().data)

# Q4 – Pertes après 100 tours (étape 6.4)
# Pas de 0    | perte = 0,865
# Pas de 0,05 | perte = 0,00000815
# Effet du pas nul sur les paramètres et la perte : aucun, car quand pas = 0 le .data des paramètres est conservé, et donc la perte reste la même

new_predictions = []
for x,y,_ in exemples:
    if reseau(x,y).data < 0.5:
        new_predictions.append(0)
    else:
        new_predictions.append(1)
assert new_predictions == [0,1,1,0]