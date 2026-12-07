"""Tests sur stats.py"""

from game import *
from stats import *


def test_cause_mur():
    me = Snake(((2,1),(1,1),(0,1)),LEFT)
    before = State((me,),(5,5))
    after = step(before,(LEFT,))
    assert cause(before,after,0) == "mur"

def test_cause_lui_meme():
    me = Snake(((3,3),(4,3),(4,4),(3,4)),LEFT)
    before = State((me,),(5,5))
    after = step(before,(UP,))
    assert cause(before,after,0) == "lui-même"

def test_cause_l_autre():
    me = Snake(((3,3),(4,3),(5,3)),RIGHT)
    other = Snake(((6,1),(6,2),(6,3)),DOWN)
    before = State((other,me),(7,5))
    after = step(before,(DOWN,RIGHT))
    assert cause(before,after,1) == "l'autre"

def test_cause_tete_contre_tete():
    me = Snake(((7,7),(6,7),(5,7)),LEFT)
    other = Snake(((4,4),(4,5),(4,6)),DOWN)
    before = State((me,other),(0,2))
    after = step(before,(LEFT,DOWN))
    assert cause(before,after,1) == "tête-contre-tête"