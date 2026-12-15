def fabrique(a,b,c):
    def score(x,y):
        return a*x + b*y + c
    return score

score = fabrique(2, -1, -1)
assert score(1, 0) == 1
assert score(1, 1) == 0
assert score(0, 1) == -2