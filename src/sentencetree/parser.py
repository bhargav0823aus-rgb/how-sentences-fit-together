"""Three small perceptrons: one names the word types, one builds the tree, one labels the links."""
import random

from .moves import State, best_moves
from .perceptron import Perceptron


def tag_clues(words, i, before, before2):
    w = words[i]
    low = w.lower()
    near = lambda j: words[j].lower() if 0 <= j < len(words) else "-"
    kind = "digit" if any(c.isdigit() for c in w) else "capital" if w[0].isupper() else "symbol" if not any(c.isalpha() for c in w) else "lower"
    return ["always", ("w", low), ("end3", low[-3:]), ("end2", low[-2:]), ("start", low[0], kind), ("kind", kind, i == 0), ("t-1", before),
            ("t-2 t-1", before2, before), ("t-1 w", before, low), ("w-1", near(i - 1)), ("w-1 end", near(i - 1)[-3:]), ("w-2", near(i - 2)),
            ("w+1", near(i + 1)), ("w+1 end", near(i + 1)[-3:]), ("w+2", near(i + 2))]


def tree_clues(words, tags, s):
    """What the parser looks at: the top of the stack, the next words, and what already hangs from them."""
    def w(i):
        return "-" if i is None else "ROOT" if i >= s.n else words[i]

    def t(i):
        return "-" if i is None else "ROOT" if i == s.n else tags[i] if i < s.n else "-"

    s0, s1, s2 = ([None] * 3 + s.stack)[-1], ([None] * 3 + s.stack)[-2], ([None] * 3 + s.stack)[-3]
    q0, q1, q2 = s.next, s.next + 1, s.next + 2
    first = lambda kids: t(kids[-1]) if kids else "-"
    s0w, s0t, s1w, s1t, q0w, q0t, q1t = w(s0), t(s0), w(s1), t(s1), w(q0), t(q0), t(q1)
    l0, r0, r1, lq = (first(k) for k in (s.left[s0] if s0 is not None else [], s.right[s0] if s0 is not None else [],
                                         s.right[s1] if s1 is not None else [], s.left[q0]))
    nl, nr = (len(k) for k in ((s.left[s0], s.right[s0]) if s0 is not None else ((), ())))
    gap = min(q0 - s0, 6) if s0 is not None else 0
    gap2 = min(s0 - s1, 6) if s1 is not None else 0
    return ["always", (0, s0w), (1, s0t), (2, s0w, s0t), (3, s1w), (4, s1t), (5, s1w, s1t), (6, q0w), (7, q0t), (8, q0w, q0t), (9, w(q1), q1t),
            (10, q1t), (11, t(q2)), (12, s0w, s0t, q0w, q0t), (13, s0w, s0t, q0t), (14, s0t, q0w, q0t), (15, s0w, q0w), (16, s0t, q0t),
            (17, s0t, q0t, q1t), (18, q0t, q1t, t(q2)), (19, s1t, s0t), (20, s1w, s0w), (21, s1t, s0w, s0t), (22, s1w, s1t, s0t),
            (23, s1t, s0t, q0t), (24, t(s2), s1t, s0t), (25, s0t, l0, q0t), (26, s0t, r0, q0t), (27, s1t, r1, s0t), (28, q0t, lq, s0t),
            (29, s0t, l0, r0), (30, s0w, nl), (31, s0t, nl), (32, s0w, nr), (33, s0t, nr), (34, s0t, q0t, gap), (35, s0w, gap), (36, q0w, gap),
            (37, s1t, s0t, gap2), (38, s1t, s0t, q0t, q1t), (39, s1w, s0t, q0t)]


def link_clues(words, tags, child, head):
    n = len(words)
    hw, ht = (words[head], tags[head]) if head < n else ("ROOT", "ROOT")
    cw, ct, side, far = words[child], tags[child], child < head, min(abs(child - head), 5)
    near = lambda j: tags[j] if 0 <= j < n else "-"
    return ["always", (0, cw), (1, ct), (2, hw), (3, ht), (4, ct, ht, side), (5, cw, ht, side), (6, ct, hw, side), (7, cw, hw), (8, ct, ht, side, far),
            (9, near(child - 1), ct, ht), (10, ct, near(child + 1), ht), (11, near(child - 1), ct, side), (12, cw[-3:], ht, side),
            (13, words[child - 1] if child else "-", ct)]


class Parser:
    def __init__(self):
        self.tagger, self.builder, self.linker = Perceptron(), Perceptron(), Perceptron()

    def tag(self, words, gold=None):
        out, before, before2 = [], "<s>", "<s>"
        for i in range(len(words)):
            clues = tag_clues(words, i, before, before2)
            guess = self.tagger.best(clues, self.tags)
            if gold:
                self.tagger.learn(clues, gold[i], guess)
            out.append(guess)
            before, before2 = guess, before
        return out

    def build(self, words, tags, gold=None, follow_teacher=False):
        words, s = [w.lower() for w in words], State(len(words))
        while not s.done():
            options = s.moves()
            clues = tree_clues(words, tags, s)
            move = self.builder.best(clues, options)
            if gold:
                good = best_moves(s, gold)
                self.builder.learn(clues, move if move in good else self.builder.best(clues, good), move)
                if follow_teacher and move not in good:
                    move = self.builder.best(clues, good)
            s.do(move)
        return s.head

    def link(self, words, tags, heads, gold=None):
        words, out = [w.lower() for w in words], []
        for i, h in enumerate(heads):
            clues = link_clues(words, tags, i, h)
            guess = self.linker.best(clues, self.links)
            if gold:
                self.linker.learn(clues, gold[i], guess)
            out.append(guess)
        return out

    def fit(self, sentences, rounds=(5, 10, 4), seed=0, log=lambda text: None):
        self.tags = sorted({t for _, tags, _, _ in sentences for t in tags})
        self.links = sorted({k for *_, links in sentences for k in links})
        rng, order = random.Random(seed), list(sentences)
        for r in range(rounds[0]):
            rng.shuffle(order)
            right = sum(sum(a == b for a, b in zip(self.tag(w, t), t)) for w, t, _, _ in order)
            log(f"word types, round {r + 1}: {right / sum(len(w) for w, *_ in order):.3f} right while learning")
        for r in range(rounds[1]):
            rng.shuffle(order)
            right = sum(sum(a == b for a, b in zip(self.build(w, t, h, follow_teacher=r == 0), h)) for w, t, h, _ in order)
            log(f"tree, round {r + 1}: {right / sum(len(w) for w, *_ in order):.3f} right while learning{' (the teacher corrects every move)' if r == 0 else ''}")
        for r in range(rounds[2]):
            rng.shuffle(order)
            for w, t, h, k in order:
                self.link(w, t, h, k)
        for p in (self.tagger, self.builder, self.linker):
            p.average()
        return self

    def parse(self, words, tags=None):
        tags = tags or self.tag(words)
        heads = self.build(words, tags)
        return tags, heads, self.link(words, tags, heads)
