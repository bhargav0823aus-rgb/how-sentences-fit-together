import random
from copy import deepcopy
from functools import lru_cache

import pytest

from sentencetree.moves import LEFT, RIGHT, SHIFT, State, best_moves, cost
from sentencetree.parser import Parser
from sentencetree.perceptron import Perceptron


def random_tree(n, rng):
    """Make a tree by random moves, so that it is always one the parser could build."""
    s = State(n)
    while not s.done():
        s.do(rng.choice(s.moves()))
    return s.head


def test_moves_by_hand():
    """She likes tea: She <- likes -> tea"""
    s = State(3)
    for m in (SHIFT, LEFT, SHIFT, SHIFT, RIGHT, LEFT):
        assert m in s.moves()
        s.do(m)
    assert s.done() and s.head == [1, 3, 1]


def test_the_teacher_can_always_rebuild_the_tree():
    rng = random.Random(0)
    for _ in range(300):
        gold = random_tree(rng.randint(1, 12), rng)
        s, count = State(len(gold)), 0
        while not s.done():
            s.do(rng.choice(best_moves(s, gold)))
            count += 1
        assert s.head == gold and count == 2 * len(gold)


def test_the_teacher_is_right_even_after_mistakes():
    """Compare the quick rule with trying every possible future, from messy half-finished states."""
    rng = random.Random(1)

    def most_right(s, gold):
        if s.done():
            return sum(a == b for a, b in zip(s.head, gold))
        best = 0
        for m in s.moves():
            t = deepcopy(s)
            t.do(m)
            best = max(best, most_right(t, gold))
        return best

    for _ in range(60):
        n = rng.randint(2, 5)
        gold, s = random_tree(n, rng), State(n)
        for _ in range(rng.randint(0, 2 * n - 1)):  # wander off course
            s.do(rng.choice(s.moves()))
        if s.done():
            continue
        futures = {}
        for m in s.moves():
            t = deepcopy(s)
            t.do(m)
            futures[m] = most_right(t, gold)
        assert set(best_moves(s, gold)) == {m for m, v in futures.items() if v == max(futures.values())}
        for m in s.moves():
            assert most_right(s, gold) - futures[m] <= cost(s, m, gold)


def test_every_parse_is_a_proper_tree():
    rng = random.Random(2)
    for _ in range(200):
        n = rng.randint(1, 10)
        heads = random_tree(n, rng)
        assert heads.count(n) == 1  # one main word
        for i in range(n):  # following heads always reaches the root
            seen = set()
            while i != n:
                assert i not in seen
                seen.add(i)
                i = heads[i]


def test_quick_averaging_matches_the_slow_way():
    p, after_each = Perceptron(), []
    for right, guess in (("a", "b"), ("a", "a"), ("b", "a"), ("a", "b"), ("b", "b")):
        p.learn(["x"], right, guess)
        after_each.append(dict(p.w["x"]))
    p.average()
    assert p.w["x"] == pytest.approx({k: sum(w[k] for w in after_each) / 5 for k in "ab"})


def test_learns_a_tiny_language():
    data = [(["the", "dog", "sees", "a", "cat"], ["DET", "NOUN", "VERB", "DET", "NOUN"], [1, 2, 5, 4, 2], ["det", "nsubj", "root", "det", "obj"]),
            (["a", "cat", "sleeps"], ["DET", "NOUN", "VERB"], [1, 2, 3], ["det", "nsubj", "root"]),
            (["the", "cat", "likes", "the", "dog"], ["DET", "NOUN", "VERB", "DET", "NOUN"], [1, 2, 5, 4, 2], ["det", "nsubj", "root", "det", "obj"])] * 5
    tags, heads, links = Parser().fit(data).parse(["a", "dog", "likes", "the", "cat"])
    assert tags == ["DET", "NOUN", "VERB", "DET", "NOUN"] and heads == [1, 2, 5, 4, 2] and links == ["det", "nsubj", "root", "det", "obj"]
