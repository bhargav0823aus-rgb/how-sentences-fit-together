# How Sentences Fit Together

<!-- series -->
*Project 10 of 20 in my NLP from scratch series. Previous: [Find the Names](https://github.com/bhargav0823aus-rgb/find-the-names) · next: [What Is This About?](https://github.com/bhargav0823aus-rgb/what-is-this-about)*
<!-- /series -->

Who did what to whom? To answer that, a computer has to know how the words in a sentence depend on each other. This is called **parsing**, and the result is a tree:

![A sentence as a tree](images/tree.png)

Every arrow points from a word to one that depends on it. *Gave* is the main word. *Sister* is the one who gave (`nsubj`), *bike* is what was given (`obj`), and *old* describes the bike (`amod`).

This parser is written from scratch in plain Python. It drew the tree above.

## The idea: three moves

You read a sentence from left to right, holding a few words in your head until you know where they belong. The parser does the same, with a queue, a stack and three moves:

![Three moves](images/three-moves.png)

Here it is parsing *She likes green tea*. These are the real moves it made:

| Move | Stack | Queue | New link |
|---|---|---|---|
| | | She likes green tea | |
| SHIFT | She | likes green tea | |
| LEFT | | likes green tea | She ← likes |
| SHIFT | likes | green tea | |
| SHIFT | likes green | tea | |
| LEFT | likes | tea | green ← tea |
| SHIFT | likes tea | | |
| RIGHT | likes | | tea ← likes |
| LEFT | | | likes ← main word |

Every word is read once and linked once, so *n* words always take exactly 2*n* moves. That makes it fast: about 3,000 words a second, even in plain Python.

## How the code works

### 1. Choosing a move

[parser.py](src/sentencetree/parser.py) looks at the top of the stack and the front of the queue, and turns what it sees into about 40 clues. Then a **perceptron** picks the move. It is one of the simplest learners there is ([perceptron.py](src/sentencetree/perceptron.py)):

> Every clue has a number for each possible move. Add them up and take the highest. If that was wrong, add 1 to the right move and take 1 from the wrong one. If it was right, change nothing.

### 2. A teacher that copes with mistakes

This is the most interesting part. During training, something has to say which move is right. The simple way is to list the perfect moves for each sentence. But then the parser only ever practises on perfect situations. The first time it makes a mistake for real, it is somewhere it has never been.

[moves.py](src/sentencetree/moves.py) has a better teacher, called a **dynamic oracle**. For any situation, however messy, it asks: *how many correct links would this move make impossible?*

```python
if move == SHIFT:
    blocked = gold[w] == s.n and len(s.stack) > 0
    return blocked + (gold[w] in s.stack[:-1]) + sum(gold[d] == w for d in s.stack)
```

The best move is the one that loses the fewest links. So the parser is allowed to make mistakes while training, and learns how to make the best of them.

This is easy to get subtly wrong, and I did. My first version ignored the rule that a sentence has only one main word. A test that compares the teacher with **every possible future** on small sentences found the problem.

## Results

Trained on 12,544 sentences and tested on 2,077 others (25,094 words) from emails, reviews, blogs and forums.

![Results](results/scores.png)

| Method | Right head | Right head and link name |
|---|---|---|
| Hang each word from the one before | 10.6% | |
| Hang each word from the one after | 29.8% | |
| **Parser** | **81.5%** | **76.3%** |
| Parser, given perfect word types | 85.8% | 82.1% |

- The parser first works out each word's type (noun, verb and so on), and gets 94.1% right. **Those early mistakes cost it 4 points.** Errors pass down the line.
- Just under half of all sentences (49%) have every head right.
- **Distance matters.** Links to the next word are 90% right. Links across more than five words are about 55% right.

## Where it goes wrong

**It does not know what words mean.** These two sentences look the same to it:

![Two kinds of pizza](images/pizza.png)

You eat *with friends*, but the *cheese* is on the pizza. Nothing in the word order tells you that. You know it because you know about pizza.

| Sentence | What it did |
|---|---|
| My sister gave **her** old bike to a friend | Read it as giving something *to her*. In "gave her a bike", that would be right |
| The dog that chased the cat **ran** away | Made *dog* the main word, and got lost in the part about the cat |

**Some trees are out of reach.** The three moves cannot make links that cross each other. That affects 27 of the 2,077 test sentences, but only 0.1% of the links, so it hardly matters in English. In some languages it matters a lot.

## Code map

![Every file and function](docs/code-map.png)

**[Read the full guide](docs/CODE_MAP.md)** to see why each of these 29 functions, classes and methods is there, and what uses it. Every name in the guide links to its code.

## Run it

```bash
pip install -e .[dev]
python -m pytest                    # needs no data
python download.py                  # 19 MB
python -m sentencetree.evaluate     # about 7 minutes, and saves the parser
python -m sentencetree.plots
```

## Some link names

| Name | Meaning | Example |
|---|---|---|
| nsubj | who or what does it | **sister** gave |
| obj | what it is done to | gave the **bike** |
| obl | extra detail, such as when, where or to whom | gave to a **friend** |
| nmod | a noun that belongs to another noun | **my** sister |
| amod | an adjective | **old** bike |
| det | *a*, *the*, *this* | **the** bike |
| case | *to*, *of*, *with* | **to** a friend |

## Credits

- Goldberg and Nivre, *Training Deterministic Parsers with Non-Deterministic Oracles* (2013), for the dynamic oracle
- Kuhlmann, Gómez-Rodríguez and Satta (2011), for this set of moves, known as *arc-hybrid*
- Collins (2002), for the averaged perceptron
- [Universal Dependencies English Web Treebank](https://github.com/UniversalDependencies/UD_English-EWT), CC BY-SA 4.0

<!-- series -->
## The whole series

<details>
<summary>All 20 projects</summary>

**Text basics**

1. [Cleaning Messy Text](https://github.com/bhargav0823aus-rgb/cleaning-messy-text): tokeniser, sentence splitter, stemmer
2. [Three Ways to Split Words](https://github.com/bhargav0823aus-rgb/three-ways-to-split-words): BPE, WordPiece, Unigram
3. [Build a Search Engine](https://github.com/bhargav0823aus-rgb/build-a-search-engine): inverted index, TF-IDF, BM25
4. [Fix My Spelling](https://github.com/bhargav0823aus-rgb/fix-my-spelling): edit distance, noisy channel
5. [Predict the Next Word](https://github.com/bhargav0823aus-rgb/predict-the-next-word): n-grams, Kneser-Ney

**Classic machine learning**

6. [Is This Spam?](https://github.com/bhargav0823aus-rgb/is-this-spam): Naive Bayes
7. [Good Review, Bad Review](https://github.com/bhargav0823aus-rgb/good-review-bad-review): logistic regression
8. [Name That Word Type](https://github.com/bhargav0823aus-rgb/name-that-word-type): hidden Markov model, Viterbi
9. [Find the Names](https://github.com/bhargav0823aus-rgb/find-the-names): conditional random field
10. **How Sentences Fit Together**: dependency parser (you are here)
11. [What Is This About?](https://github.com/bhargav0823aus-rgb/what-is-this-about): LDA topic model
12. [The Short Version](https://github.com/bhargav0823aus-rgb/the-short-version): TextRank, ROUGE

**Neural networks**

13. [Tiny Autograd](https://github.com/bhargav0823aus-rgb/tiny-autograd): automatic differentiation
14. [Networks With Memory](https://github.com/bhargav0823aus-rgb/networks-with-memory): RNN, GRU, LSTM
15. [Reading With Filters](https://github.com/bhargav0823aus-rgb/reading-with-filters): convolutional network
16. [Translate With Attention](https://github.com/bhargav0823aus-rgb/translate-with-attention): seq2seq with attention, BLEU

**Modern language models**

17. [BERT in Miniature](https://github.com/bhargav0823aus-rgb/bert-in-miniature): masked language model
18. [Fine-Tune With Less](https://github.com/bhargav0823aus-rgb/fine-tune-with-less): LoRA
19. [Choosing the Next Word](https://github.com/bhargav0823aus-rgb/choosing-the-next-word): beam search, top-p, speculative decoding
20. [Teach by Preference](https://github.com/bhargav0823aus-rgb/teach-by-preference): DPO

</details>
<!-- /series -->
