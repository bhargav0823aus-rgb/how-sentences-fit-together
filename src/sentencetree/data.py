import os
from pathlib import Path

DATA = Path(os.environ.get("DATA_DIR", "data"))


def read(split):
    """Returns sentences as (words, tags, heads, links). A head is a position in the sentence. The main word's head is len(words)."""
    out, rows = [], []
    for line in (DATA / f"ewt_{split}.conllu").read_text(encoding="utf-8").splitlines() + [""]:
        if not line and rows:
            n = len(rows)
            heads = [int(r[6]) - 1 if r[6] != "0" else n for r in rows]
            out.append(([r[1] for r in rows], [r[3] for r in rows], heads, [r[7].split(":")[0] for r in rows]))
            rows = []
        elif line and line[0].isdigit():
            cols = line.split("\t")
            if cols[0].isdigit():
                rows.append(cols)
    return out
