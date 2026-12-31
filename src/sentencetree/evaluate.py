"""Train on the treebank, then count how many words get the right head."""
import json
import pickle
import time
from collections import Counter, defaultdict
from pathlib import Path

from .data import read
from .parser import Parser


def score(sentences, answers):
    """heads = share of words with the right head. heads_and_links = the link's name must be right as well."""
    n = heads = both = tags = trees = 0
    for (_, t, h, k), (t2, h2, k2) in zip(sentences, answers):
        n += len(h)
        good = sum(a == b for a, b in zip(h, h2))
        heads, trees = heads + good, trees + (good == len(h))
        both += sum(a == b and c == d for a, b, c, d in zip(h, h2, k, k2))
        tags += sum(a == b for a, b in zip(t, t2))
    return {"heads": round(heads / n, 4), "heads_and_links": round(both / n, 4), "word_types": round(tags / n, 4), "whole_trees": round(trees / len(sentences), 4)}


def main():
    train, test = read("train"), read("test")
    start = time.time()
    parser = Parser().fit(train, log=lambda text: print(f"{time.time() - start:.0f}s {text}", flush=True))
    seconds = time.time() - start
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/parser.pkl").write_bytes(pickle.dumps(parser))
    t = time.time()
    own = [parser.parse(w) for w, *_ in test]
    speed = sum(len(w) for w, *_ in test) / (time.time() - t)
    given = [parser.parse(w, tags) for w, tags, *_ in test]
    previous = [(tags, [i - 1 if i else len(w) for i in range(len(w))], k) for w, tags, _, k in test]
    following = [(tags, [i + 1 for i in range(len(w))], k) for w, tags, _, k in test]
    report = {"train_sentences": len(train), "test_sentences": len(test), "test_words": sum(len(w) for w, *_ in test), "train_seconds": round(seconds),
              "words_per_second": round(speed), "test": {"hang each word from the one before": {"heads": score(test, previous)["heads"]},
                                                         "hang each word from the one after": {"heads": score(test, following)["heads"]},
                                                         "parser": score(test, own), "parser, given perfect word types": score(test, given)}}
    far, links, mix = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0]), Counter()
    for (w, _, h, k), (_, h2, k2) in zip(test, own):
        for i in range(len(w)):
            d = "root" if h[i] == len(w) else abs(h[i] - i)
            far["main word" if d == "root" else "1" if d == 1 else "2" if d == 2 else "3 to 5" if d <= 5 else "6 to 10" if d <= 10 else "over 10"][h[i] == h2[i]] += 1
            links[k[i]][h[i] == h2[i]] += 1
            if h[i] == h2[i] and k[i] != k2[i]:
                mix[k[i], k2[i]] += 1
    report["by_distance"] = {k: {"words": sum(v), "right": round(v[1] / sum(v), 4)} for k, v in far.items()}
    report["by_link"] = {k: {"words": sum(v), "right": round(v[1] / sum(v), 4)} for k, v in sorted(links.items(), key=lambda r: -sum(r[1]))}
    report["links_mixed_up"] = [[a, b, n] for (a, b), n in mix.most_common(8)]
    Path("results").mkdir(exist_ok=True)
    Path("results/metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
