# Code map: Dependency Parsing Using a Perceptron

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
| [`read()`](../src/sentencetree/data.py#L7) | Returns the words, their types, their heads and the link names<br>*Takes* `split` | These are the trees that people drew | `main` in evaluate.py |

## moves.py

The three moves, and the teacher that judges them.

`State` is the whole memory of the parser: which word comes next, which words wait on the stack, and which links have been made. Changing it is only possible through `do`, so the tree can never become invalid.

`cost` is the teacher. It does not know a list of perfect moves. It looks at any situation and counts what each move would destroy, which is why the parser may also practise on its own mistakes.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`class State`](../src/sentencetree/moves.py#L15) | A half-finished parse: the queue, the stack and the links so far | Everything the parser knows at one moment | `Parser.build` in parser.py, `main` in plots.py, `teacher` in plots.py |
| [`.__init__()`](../src/sentencetree/moves.py#L16) | Starts with all words in the queue and an empty stack<br>*Takes* `n` | Every sentence begins here | runs when you create one |
| [`.done()`](../src/sentencetree/moves.py#L22) | Says whether every word has a head | Tells the parser when to stop | `Parser.build` in parser.py, `main` in plots.py, `still_possible` in plots.py |
| [`.moves()`](../src/sentencetree/moves.py#L25) | Lists the moves that are allowed now | Also makes sure that a sentence has only one main word | `best_moves`, `Parser.build` in parser.py, `main` in plots.py, `still_possible` in plots.py |
| [`.do()`](../src/sentencetree/moves.py#L30) | Carries out a move: shifts a word, or hangs the top word from its head<br>*Takes* `move` | Trees are only ever changed here, so they always stay valid | `Parser.build` in parser.py, `main` in plots.py, `still_possible` in plots.py, `teacher` in plots.py |
| [`cost()`](../src/sentencetree/moves.py#L41) | Counts how many correct links a move would make impossible<br>*Takes* `s`, `move`, `gold` | Can judge any situation, even after mistakes | `best_moves`, `teacher` in plots.py |
| [`best_moves()`](../src/sentencetree/moves.py#L60) | Lists the moves that lose the fewest links<br>*Takes* `s`, `gold` | The teacher's answer during training | `Parser.build` in parser.py |

## perceptron.py

A very simple learner.

The numbers are kept in a dictionary of dictionaries: for every clue, one number for each possible answer. A clue that never took part in a mistake has no entry at all. After training there are about 1.3 million numbers for the tree alone.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`class Perceptron`](../src/sentencetree/perceptron.py#L8) | Keeps a number for every clue and answer | Used three times in this project | `Parser.__init__` in parser.py |
| [`.__init__()`](../src/sentencetree/perceptron.py#L9) | Starts with no knowledge | Numbers are added as clues appear | runs when you create one |
| [`.scores()`](../src/sentencetree/perceptron.py#L12) | Adds up the numbers for each answer<br>*Takes* `clues` | The basis for every decision | `.best()` |
| [`.best()`](../src/sentencetree/perceptron.py#L19) | Picks the highest-scoring allowed answer<br>*Takes* `clues`, `options` | Some answers may not be allowed right now | `Parser.build` in parser.py, `Parser.link` in parser.py, `Parser.tag` in parser.py, `main` in plots.py |
| [`.learn()`](../src/sentencetree/perceptron.py#L23) | Raises the right answer and lowers the wrong one<br>*Takes* `clues`, `right`, `guess` | Changes nothing if the answer was right | `Parser.build` in parser.py, `Parser.link` in parser.py, `Parser.tag` in parser.py |
| [`.average()`](../src/sentencetree/perceptron.py#L32) | Replaces each number by its average over training | The last values jump around, and the average is steadier | `Parser.fit` in parser.py |

## parser.py

Three perceptrons working together.

The three functions at the top turn a situation into clues. They contain most of the knowledge about language in this project. Everything below them is general machinery.

`fit` trains the parts one after the other. In its first round, the tree builder is led along the correct path. From the second round on, it follows its own decisions and learns to deal with the consequences.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`tag_clues()`](../src/sentencetree/parser.py#L8) | Lists what to look at when naming a word's type<br>*Takes* `words`, `i`, `before`, `before2` | The word, its ending and its neighbours | `Parser.tag` |
| [`tree_clues()`](../src/sentencetree/parser.py#L18) | Lists what to look at when choosing a move<br>*Takes* `words`, `tags`, `s` | The top of the stack, the queue and the links so far | `Parser.build`, `main` in plots.py |
| [`link_clues()`](../src/sentencetree/parser.py#L43) | Lists what to look at when naming a link<br>*Takes* `words`, `tags`, `child`, `head` | The two words and how far apart they are | `Parser.link` |
| [`class Parser`](../src/sentencetree/parser.py#L53) | Goes from plain words to a finished, labelled tree | The main class of this project | `main` in evaluate.py |
| [`.__init__()`](../src/sentencetree/parser.py#L54) | Creates the three perceptrons | One for types, one for the tree, one for link names | runs when you create one |
| [`.tag()`](../src/sentencetree/parser.py#L57) | Names the type of each word<br>*Takes* `words`, `gold=None` | The tree builder needs the types | `.fit()`, `.parse()`, `main` in plots.py |
| [`.build()`](../src/sentencetree/parser.py#L68) | Builds the tree move by move<br>*Takes* `words`, `tags`, `gold=None`, `follow_teacher=False` | While learning, it also asks the teacher | `.fit()`, `.parse()` |
| [`.link()`](../src/sentencetree/parser.py#L82) | Gives every link a name, such as subject or object<br>*Takes* `words`, `tags`, `heads`, `gold=None` | Runs last, because the name depends on both words | `.fit()`, `.parse()` |
| [`.fit()`](../src/sentencetree/parser.py#L92) | Trains the three parts one after another<br>*Takes* `sentences`, `rounds=(5, 10, 4)`, `seed=0`, `log` | After the first round, it learns from its own mistakes | `main` in evaluate.py |
| [`.parse()`](../src/sentencetree/parser.py#L112) | Runs all three parts on a new sentence<br>*Takes* `words`, `tags=None` | The function you normally use | `main` in evaluate.py, `main` in plots.py |

## evaluate.py

Trains the parser and measures it.

The parser is scored twice: once with the word types that it found itself, and once with perfect ones. The difference shows how much the early mistakes cost.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`score()`](../src/sentencetree/evaluate.py#L12) | Counts words with the right head, link name and type<br>*Takes* `sentences`, `answers` | Used for the parser and the baselines | `main` |
| [`main()`](../src/sentencetree/evaluate.py#L24) | Trains, saves and scores the parser | Produces the numbers in the README | you, from the command line |

## plots.py

Draws the trees and the results.

The trees in the README are drawn from what the trained parser really answered, including the wrong one about the pizza.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`draw()`](../src/sentencetree/plots.py#L21) | Draws one sentence with an arch for every link<br>*Takes* `ax`, `words`, `heads`, `links`, `marked=()` | Makes the trees easy to read | `main`, `teacher` |
| [`still_possible()`](../src/sentencetree/plots.py#L44) | Tries every way to go on and returns the words that end up right in the best one<br>*Takes* `s`, `gold` | Slow, but certainly correct, so it can check the quick rule in `cost` | `teacher` |
| [`teacher()`](../src/sentencetree/plots.py#L56) | Draws which correct links each of the three moves would make impossible<br>*Takes* `path` | Shows how the teacher judges a move | `main` |
| [`main()`](../src/sentencetree/plots.py#L74) | Draws the example trees and all charts, and prints a step-by-step table | Produces the pictures in the README | `draw` |

## download.py

Fetches the public data this project uses.

Each entry in `FILES` holds an address and a size limit in megabytes. A file that is already there is skipped. If a download turns out larger than its limit, the program stops, because then something other than the expected file is arriving.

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
