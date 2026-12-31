"""Draw trees made by the trained parser, and the results. Run evaluate first."""
import json
import pickle
import sys
from copy import deepcopy
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .moves import LEFT, NAMES, RIGHT, SHIFT, State, cost  # noqa: E402
from .parser import tree_clues  # noqa: E402

BLUE, ORANGE, GREEN, GREY = "#2563a8", "#c2571a", "#2e7d4f", "#8a8a8a"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10, "figure.dpi": 150})


def draw(ax, words, heads, links, marked=()):
    """An arch from each word's head to the word. The arrow points at the word that hangs from the other."""
    n, x, top = len(words), [1.2 * i for i in range(len(words))], 0
    for i, h in enumerate(heads):
        if h == n:
            continue
        height, colour = 0.55 + 0.5 * (abs(h - i) - 1), ORANGE if i in marked else BLUE
        a, b = x[h] + (0.13 if i > h else -0.13), x[i]
        angle = np.linspace(0, np.pi, 60)
        ax.plot((a + b) / 2 - (b - a) / 2 * np.cos(angle), 0.32 + height * np.sin(angle) ** 0.6, color=colour, lw=2.2 if i in marked else 1.3)
        ax.plot(b, 0.32, marker="v", color=colour, ms=7)
        ax.text((a + b) / 2, 0.32 + height, links[i], ha="center", va="center", fontsize=9, color=colour, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
        top = max(top, height)
    main = heads.index(n)
    ax.plot([x[main]] * 2, [0.36, top + 0.75], color=GREEN, lw=1.6)
    ax.plot(x[main], 0.32, marker="v", color=GREEN, ms=8)
    ax.text(x[main], top + 0.85, "main word", ha="center", va="bottom", color=GREEN, fontsize=9)
    for i, w in enumerate(words):
        ax.text(x[i], 0, w, ha="center", va="center", fontsize=12)
    ax.set(xlim=(-0.6, x[-1] + 0.6), ylim=(-0.25, top + 1.2))
    ax.axis("off")


def still_possible(s, gold):
    """Tries every way to go on from here, and returns the words that get their correct head in the best one."""
    if s.done():
        return {i for i, h in enumerate(s.head) if h == gold[i]}
    futures = []
    for move in s.moves():
        t = deepcopy(s)
        t.do(move)
        futures.append(still_possible(t, gold))
    return max(futures, key=len)


def teacher(path):
    """The same situation three times: which correct links can still be made after each move?"""
    words, gold = "She likes green tea".split(), [1, 4, 3, 1]
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 3.2))
    for ax, move in zip(axes, (LEFT, RIGHT, SHIFT)):
        s = State(len(words))
        for m in (SHIFT, LEFT, SHIFT, SHIFT):  # now "likes" and "green" are on the stack, and "tea" comes next
            s.do(m)
        price = cost(s, move, gold)
        s.do(move)
        lost = set(range(len(words))) - still_possible(s, gold)
        assert len(lost) == price  # the quick rule and the slow search agree
        draw(ax, words, gold, ["lost" if i in lost else "" for i in range(len(words))], marked=lost)
        ax.set_title(f"{NAMES[move]}: " + ("nothing is lost" if not lost else f"{price} correct link{'s' * (price > 1)} lost"), fontsize=12, color=ORANGE if lost else GREEN)
    fig.tight_layout(w_pad=3)
    fig.savefig(path)


def main():
    teacher("images/teacher.png")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = pickle.loads(Path("artifacts/parser.pkl").read_bytes())
    words = "My sister gave the old bike to a friend".split()
    tags, heads, links = parser.parse(words)
    fig, ax = plt.subplots(figsize=(10.5, 4))
    draw(ax, words, heads, links)
    fig.tight_layout()
    fig.savefig("images/tree.png")

    fig, axes = plt.subplots(2, 1, figsize=(9.5, 6))
    for ax, text, last in zip(axes, ("I ate the pizza with my friends", "I ate the pizza with extra cheese"), ("right", "wrong: the cheese belongs to the pizza")):
        w = text.split()
        _, h, k = parser.parse(w)
        draw(ax, w, h, k, marked=(len(w) - 1,))
        ax.set_title(last, loc="left", color=GREEN if last == "right" else ORANGE, fontsize=11)
    fig.tight_layout()
    fig.savefig("images/pizza.png")

    words = "She likes green tea".split()
    tags = parser.tag(words)
    low, s = [w.lower() for w in words], State(len(words))
    print("| Move | Stack | Queue | New link |\n|---|---|---|---|\n| | | She likes green tea | |")
    while not s.done():
        move = parser.builder.best(tree_clues(low, tags, s), s.moves())
        child = s.stack[-1] if move else None
        s.do(move)
        new = "" if child is None else f"{words[child]} ← {(words + ['main word'])[s.head[child]]}"
        print(f"| {NAMES[move]} | {' '.join(words[i] for i in s.stack)} | {' '.join(words[s.next:])} | {new} |")

    m = json.loads(Path("results/metrics.json").read_text())
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.4), width_ratios=[1.25, 1])
    rows = [(k, v["heads"] * 100) for k, v in m["test"].items()][::-1]
    bars = a.barh([k for k, _ in rows], [v for _, v in rows], color=["#9db8d6", BLUE, GREY, GREY], height=0.6)
    a.bar_label(bars, fmt="%.1f%%", padding=4)
    a.set(xlim=(0, 104), xlabel="Words attached to the right head")
    order = ["1", "2", "3 to 5", "6 to 10", "over 10"]
    bars = b.bar(order, [m["by_distance"][k]["right"] * 100 for k in order], color=BLUE, width=0.65)
    b.bar_label(bars, fmt="%.0f%%", padding=2)
    b.set(ylim=(0, 104), xlabel="Distance between the word and its head", ylabel="Right (%)", title="Long links are harder")
    fig.tight_layout()
    fig.savefig("results/scores.png")

    names = {"aux": "has gone", "det": "the bike", "obj": "bought bread", "case": "to a friend", "nsubj": "she likes", "amod": "old bike", "nmod": "cup of tea",
             "compound": "phone number", "obl": "went to town", "advcl": "left when it rained", "conj": "bread and milk", "appos": "Ann, my sister"}
    rows = sorted(((v["right"] * 100, f"{k}   ({names[k]})") for k, v in m["by_link"].items() if k in names))
    fig, ax = plt.subplots(figsize=(8.4, 4))
    bars = ax.barh([n for _, n in rows], [v for v, _ in rows], color=[ORANGE if v < 70 else BLUE for v, _ in rows], height=0.68)
    ax.bar_label(bars, fmt="%.0f%%", padding=4)
    ax.set(xlim=(0, 108), xlabel="Links of this kind with the right head (%)")
    fig.tight_layout()
    fig.savefig("results/links.png")


if __name__ == "__main__":
    main()
