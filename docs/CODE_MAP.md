# Code map: How Sentences Fit Together

Every file, class, method and function in this project: what it does, and why it is there.

![Code map](code-map.png)


## Files

| File | What it is for | Uses |
|---|---|---|
| [data.py](../src/sentencetree/data.py) | Reads sentences and their trees. | nothing else here |
| [moves.py](../src/sentencetree/moves.py) | The three moves, and the teacher that judges them. | nothing else here |
| [perceptron.py](../src/sentencetree/perceptron.py) | A very simple learner. | nothing else here |
| [parser.py](../src/sentencetree/parser.py) | Three perceptrons working together. | [moves.py](#movespy), [perceptron.py](#perceptronpy) |
| [evaluate.py](../src/sentencetree/evaluate.py) | Trains the parser and measures it. | [data.py](#datapy), [parser.py](#parserpy) |
| [plots.py](../src/sentencetree/plots.py) | Draws the trees and the results. | [moves.py](#movespy), [parser.py](#parserpy) |
| [download.py](../download.py) | Fetches the public data this project uses. | nothing else here |

## data.py

Reads sentences and their trees.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`read()`](../src/sentencetree/data.py#L7) | Returns the words, their types, their heads and the link names | These are the trees that people drew | `main` in evaluate.py |

## moves.py

The three moves, and the teacher that judges them.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`class State`](../src/sentencetree/moves.py#L15) | A half-finished parse: the queue, the stack and the links so far | Everything the parser knows at one moment | `Parser.build` in parser.py, `main` in plots.py |
| [`.__init__()`](../src/sentencetree/moves.py#L16) | Starts with all words in the queue and an empty stack | Every sentence begins here | runs when you create one |
| [`.done()`](../src/sentencetree/moves.py#L22) | Says whether every word has a head | Tells the parser when to stop | `Parser.build` in parser.py, `main` in plots.py |
| [`.moves()`](../src/sentencetree/moves.py#L25) | Lists the moves that are allowed now | Also makes sure that a sentence has only one main word | `best_moves`, `Parser.build` in parser.py, `main` in plots.py |
| [`.do()`](../src/sentencetree/moves.py#L30) | Carries out a move: shifts a word, or hangs the top word from its head | Trees are only ever changed here, so they always stay valid | `Parser.build` in parser.py, `main` in plots.py |
| [`cost()`](../src/sentencetree/moves.py#L41) | Counts how many correct links a move would make impossible | Can judge any situation, even after mistakes | `best_moves` |
| [`best_moves()`](../src/sentencetree/moves.py#L60) | Lists the moves that lose the fewest links | The teacher's answer during training | `Parser.build` in parser.py |

## perceptron.py

A very simple learner.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`class Perceptron`](../src/sentencetree/perceptron.py#L8) | Keeps a number for every clue and answer | Used three times in this project | `Parser.__init__` in parser.py |
| [`.__init__()`](../src/sentencetree/perceptron.py#L9) | Starts with no knowledge | Numbers are added as clues appear | runs when you create one |
| [`.scores()`](../src/sentencetree/perceptron.py#L12) | Adds up the numbers for each answer | The basis for every decision | `.best()` |
| [`.best()`](../src/sentencetree/perceptron.py#L19) | Picks the highest-scoring allowed answer | Some answers may not be allowed right now | `Parser.build` in parser.py, `Parser.link` in parser.py, `Parser.tag` in parser.py, `main` in plots.py |
| [`.learn()`](../src/sentencetree/perceptron.py#L23) | Raises the right answer and lowers the wrong one | Changes nothing if the answer was right | `Parser.build` in parser.py, `Parser.link` in parser.py, `Parser.tag` in parser.py |
| [`.average()`](../src/sentencetree/perceptron.py#L32) | Replaces each number by its average over training | The last values jump around, and the average is steadier | `Parser.fit` in parser.py |

## parser.py

Three perceptrons working together.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`tag_clues()`](../src/sentencetree/parser.py#L8) | Lists what to look at when naming a word's type | The word, its ending and its neighbours | `Parser.tag` |
| [`tree_clues()`](../src/sentencetree/parser.py#L18) | Lists what to look at when choosing a move | The top of the stack, the queue and the links so far | `Parser.build`, `main` in plots.py |
| [`link_clues()`](../src/sentencetree/parser.py#L43) | Lists what to look at when naming a link | The two words and how far apart they are | `Parser.link` |
| [`class Parser`](../src/sentencetree/parser.py#L53) | Goes from plain words to a finished, labelled tree | The main class of this project | `main` in evaluate.py |
| [`.__init__()`](../src/sentencetree/parser.py#L54) | Creates the three perceptrons | One for types, one for the tree, one for link names | runs when you create one |
| [`.tag()`](../src/sentencetree/parser.py#L57) | Names the type of each word | The tree builder needs the types | `.fit()`, `.parse()`, `main` in plots.py |
| [`.build()`](../src/sentencetree/parser.py#L68) | Builds the tree move by move | While learning, it also asks the teacher | `.fit()`, `.parse()` |
| [`.link()`](../src/sentencetree/parser.py#L82) | Gives every link a name, such as subject or object | Runs last, because the name depends on both words | `.fit()`, `.parse()` |
| [`.fit()`](../src/sentencetree/parser.py#L92) | Trains the three parts one after another | After the first round, it learns from its own mistakes | `main` in evaluate.py |
| [`.parse()`](../src/sentencetree/parser.py#L112) | Runs all three parts on a new sentence | The function you normally use | `main` in evaluate.py, `main` in plots.py |

## evaluate.py

Trains the parser and measures it.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`score()`](../src/sentencetree/evaluate.py#L12) | Counts words with the right head, link name and type | Used for the parser and the baselines | `main` |
| [`main()`](../src/sentencetree/evaluate.py#L24) | Trains, saves and scores the parser | Produces the numbers in the README | you, from the command line |

## plots.py

Draws the trees and the results.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`draw()`](../src/sentencetree/plots.py#L20) | Draws one sentence with an arch for every link | Makes the trees easy to read | `main` |
| [`main()`](../src/sentencetree/plots.py#L43) | Draws the example trees and charts, and prints a step-by-step table | Produces the pictures in the README | `draw` |

## download.py

Fetches the public data this project uses.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`main()`](../download.py#L14) | Downloads each file once, and stops if a file is larger than expected | The data belongs to others, so it is fetched from them and not stored here | you, from the command line |

## Tests

Each test checks one promise that the code makes.

**[test_sentencetree.py](../tests/test_sentencetree.py)**

- Moves by hand
- The teacher can always rebuild the tree
- The teacher is right even after mistakes
- Every parse is a proper tree
- Quick averaging matches the slow way
- Learns a tiny language
