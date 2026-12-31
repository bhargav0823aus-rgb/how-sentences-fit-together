"""The averaged perceptron, one of the simplest learners there is.

Every clue has a number for each possible answer. Add up the numbers and pick the highest answer. If it was wrong,
add 1 to the clues' numbers for the right answer and take 1 from the wrong one. If it was right, change nothing.
"""


class Perceptron:
    def __init__(self):
        self.w, self.sum, self.t = {}, {}, 0

    def scores(self, clues):
        total = {}
        for c in clues:
            for answer, v in self.w.get(c, {}).items():
                total[answer] = total.get(answer, 0) + v
        return total

    def best(self, clues, options):
        total = self.scores(clues)
        return max(options, key=lambda a: (total.get(a, 0), -options.index(a)))

    def learn(self, clues, right, guess):
        if right != guess:
            for c in clues:
                w, s = self.w.setdefault(c, {}), self.sum.setdefault(c, {})
                for answer, change in ((right, 1), (guess, -1)):
                    w[answer] = w.get(answer, 0) + change
                    s[answer] = s.get(answer, 0) + change * self.t
        self.t += 1

    def average(self):
        """Use the average of the numbers over the whole of training, not the last values, which jump around.

        Adding up every number after every example would be slow. A change made at time t is part of the average for
        the remaining T - t steps, so change x (T - t) / T gives the same result.
        """
        for c, row in self.w.items():
            self.w[c] = {a: v - self.sum[c][a] / self.t for a, v in row.items() if v - self.sum[c][a] / self.t}
        return self
