"""Build a tree by reading the sentence once, from left to right, with three moves.

Words wait in a queue. We keep a stack of words that still need a head (the word they depend on).

    SHIFT   move the next word from the queue to the stack
    LEFT    the top word of the stack hangs from the next word in the queue
    RIGHT   the top word of the stack hangs from the word below it

A word leaves the stack as soon as it has a head. n words always take 2n moves.
"""
SHIFT, LEFT, RIGHT = 0, 1, 2
NAMES = ["SHIFT", "LEFT", "RIGHT"]


class State:
    def __init__(self, n):
        self.n, self.next, self.stack = n, 0, []
        self.head = [None] * n
        self.left = [[] for _ in range(n + 1)]   # words already hanging from each word, on its left
        self.right = [[] for _ in range(n + 1)]  # and on its right

    def done(self):
        return self.next == self.n and not self.stack

    def moves(self):
        if self.next == self.n:  # the queue is empty. Only the last word may hang from the root
            return [RIGHT] if len(self.stack) > 1 else [LEFT]
        return [SHIFT] + [LEFT] * (len(self.stack) > 0) + [RIGHT] * (len(self.stack) > 1)

    def do(self, move):
        if move == SHIFT:
            self.stack.append(self.next)
            self.next += 1
        else:
            child = self.stack.pop()
            head = self.next if move == LEFT else self.stack[-1]
            self.head[child] = head
            (self.left if child < head else self.right)[head].append(child)


def cost(s, move, gold):
    """How many correct links does this move make impossible?

    This is a "dynamic oracle". It can judge any situation, including ones the parser only reached through its own
    mistakes. That lets the parser practise recovering from them.
    """
    queue = range(s.next, s.n)
    if move == SHIFT:  # the word can now only hang from the word below it, or from words still in the queue
        w = s.next
        blocked = gold[w] == s.n and len(s.stack) > 0  # only the bottom word of the stack can become the main word
        return blocked + (gold[w] in s.stack[:-1]) + sum(gold[d] == w for d in s.stack)
    w = s.stack[-1]  # LEFT and RIGHT remove this word, so it can no longer be anyone's head
    lost = sum(gold[d] == w for d in queue)
    if move == RIGHT:
        return lost + (s.next <= gold[w] < s.n)
    later = s.next < gold[w] < s.n or (s.next < gold[w] == s.n and len(s.stack) == 1)
    return lost + (later or (len(s.stack) > 1 and gold[w] == s.stack[-2]))


def best_moves(s, gold):
    options = s.moves()
    prices = [cost(s, m, gold) for m in options]
    return [m for m, p in zip(options, prices) if p == min(prices)]
