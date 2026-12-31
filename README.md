# Dependency Parsing Using a Perceptron

Who did what to whom? To answer that, a computer has to know how the words in a sentence depend on each other. This is called **parsing**, and the result is a tree:

![A sentence as a tree](images/tree.png)

Every arrow points from a word to one that depends on it. *Gave* is the main word. *Sister* is the one who gave (`nsubj`), *bike* is what was given (`obj`), and *old* describes the bike (`amod`).

This parser is written from scratch in plain Python. It drew the tree above.

## Where this is used

A list of words does not say who did what. *The dog bit the man* and *the man bit the dog* use exactly the same words. The tree tells them apart, because it shows which word is the subject.

- **Collecting facts.** To learn from the news that *company A bought company B*, a program has to know who bought whom.
- **Checking grammar.** *The box of apples are heavy* is wrong because *box* is the subject, not *apples*. That is only visible in the tree.
- **Studying languages.** The Universal Dependencies project uses the same kind of tree for more than 100 languages, so they can be compared.

**Do language models not do this already?** They pick up a lot about sentence structure without being told. But they do not give you a tree that you can check, count or search. And they need far more computing power. This parser reads about 3,000 words a second on an ordinary processor.

**A little history.** The idea that every word depends on another one was already used by grammarians in ancient India. The French linguist Lucien Tesnière gave it its modern form in a book published in 1959. Building the tree with a stack and a few simple moves became popular around 2003.

### The words used on this page

| Term | Meaning |
|---|---|
| Head | the word that another word depends on. The head of *old* in *old bike* is *bike* |
| Main word | the one word that depends on nothing, usually the verb. It is also called the root |
| Stack | words that have been read and still need a head. Only the top ones can be used |
| Queue | words that have not been read yet |
| Oracle | the teacher that knows the correct tree and judges the moves during training |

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

**A real decision.** The parser has *She* on the stack, and *likes* comes next. Should *She* hang from *likes* (LEFT), or should it read on first (SHIFT)? These are some of the 41 clues and the numbers that it has learned for them:

| Clue | LEFT | SHIFT |
|---|---|---|
| the next word is a verb | +18.5 | −26.0 |
| the next three are a verb, an adjective and a noun | +6.2 | −12.1 |
| a pronoun is on the stack and a verb comes next | +3.9 | −4.1 |
| a pronoun is on the stack | −5.2 | +7.2 |
| always there | −10.8 | +19.3 |
| **all 41 together** | **+58.4** | **−26.1** |

Reading on is the more common move, so SHIFT starts with an advantage ("always there"). But a verb in the queue is strong evidence that the word before it is its subject. LEFT wins clearly.

**Where do these numbers come from?** Only from mistakes. Every wrong move raises the clues of the right one by 1 and lowers those of the wrong one by 1. After ten rounds through 12,544 sentences, the numbers settle. The parser then uses their **average** over the whole training, because the last values still jump around.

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

**Two situations, and what the teacher says.** The correct tree is *She ← likes*, *green ← tea*, *tea ← likes*.

| Stack | Next word | SHIFT costs | LEFT costs | RIGHT costs |
|---|---|---|---|---|
| likes, green | tea | 2 | **0** | 1 |
| She, likes | green | **0** | 1 | 1 |

In the first row, LEFT hangs *green* from *tea*, which is right and costs nothing. RIGHT would hang it from *likes* and lose one correct link. SHIFT would lose two: *green* could no longer reach *tea*, and *tea* could no longer reach *likes*.

Here is that first row as a picture. *She likes green* has been read, and *tea* comes next:

![What each move would make impossible](images/teacher.png)

Blue links can still be made after the move. Orange ones are lost for good, whatever the parser does later.

The second row can only happen after a mistake. *She* should have been linked before *likes* was read, and now that link is lost for good. The teacher does not mind. It only asks what can still be saved, and says: read on.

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

### How to read the scores

Every word has exactly one head, so the score is simple: for how many words did the parser find the right one? This is known as UAS. If the name of the link has to be right as well, it is called LAS.

### Some links are easier than others

![How often each kind of link is right](results/links.png)

Small words are easy. *The* and *a* nearly always belong to the next noun, and *has* or *will* to the next verb. The difficult ones are the links that hold larger parts together. In *I bought bread and milk and went home*, does *went* go with *bought* or with *milk*? The parser gets only 58% of these connections (`conj`) right, because the words next to them do not help much.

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

**[Read the full guide](docs/CODE_MAP.md)** to see why each of these 31 functions, classes and methods is there, and what uses it. Every name in the guide links to its code.

## Run it

```bash
pip install -e .[dev]
python -m pytest                    # needs no data
python download.py                  # 19 MB
python -m sentencetree.evaluate     # about 7 minutes, and saves the parser
python -m sentencetree.plots
```

## Questions you might ask

**Why does each sentence take exactly 2*n* moves?** Every word is put on the stack once (SHIFT) and taken off once (LEFT or RIGHT). There is no going back. That is why it is fast, and also why a mistake cannot be repaired later.

**Why three separate learners?** They answer different questions: what type is this word, which move comes next, and what is this link called? Each one uses what the one before it found out. The price is that mistakes are passed on, and here they cost 4 points.

**What is a perceptron?** The great-grandparent of today's neural networks, from the 1950s. It has one layer and learns only from its mistakes. For this task, good clues matter more than a complicated learner.

**What would come next?** Word vectors in place of single words, so that the parser knows that *cheese* and *salami* behave alike. And a way to keep several possible trees open, so that one wrong move does not spoil the rest.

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
