# Changelog

## 0.1.0 (2026-12-17)

The first version: one skill, `bant-qualification-coach`, with its engine, its tables and its tests.

### What is in it

- **Evidence.** A closed list of nineteen signs, by the type of customer. A piece of evidence names a sign, and the sign fixes the letter and the level it can reach. A quote that is given a source file is checked against it, and refused when it is not there.
- **The score.** A level from 0 to 3 for each of the four letters, a total out of 12, and one line such as `N3 A2 B0- T1`.
- **An answer against.** Evidence that contradicts a sign gives no level, marks the letter and closes the sign. The five Fast No signs of the guide are carried by five of the signs.
- **What is missing, and the next question.** The open signs letter by letter, and a question picked from the guide's bank, from the lowest letter up, need first. The wording of a question is checked against what the guide says not to ask.
- **The recommendation.** Read from a table of four rows. Need is a gate. A recommendation is printed with what it rests on, what the engine does not see and a question back to the founder.
- **The founder's side.** The founder's own estimate, 1 to 5, is set beside the total, and a gap of two or more is a finding. The founder's decision is recorded beside the recommendation of that moment, also when the two differ.
- **Old evidence.** Evidence older than 60 days is marked. The score does not drop.
- **Not a customer.** For an investor or a partner the engine stops and gives no score.
- **The card and the board.** A card of one lead, and all the leads side by side, as Markdown.
- **Two repositories.** The guide tables are the ones of the sales-call skill in bizdev-cbo. `tools/sync.py` compares the two copies, and CI runs it on every push.

### Checked, and not checked

Checked on every push:

- The test suite, on Linux and on macOS, with Python 3.9 and with Python 3.13.
- Every generated file is fresh: the shared core and the shared tables copied into the skill, the entry script, and the numbers in the READMEs.
- Every section of the two guides is accounted for, and what is quoted from a guide is verbatim.
- The self-check of the engine, which also fails when a text the founder reads is worded as a ruling.
- Mutation tests: the engine and the shared core are changed in one small way at a time, and a test must notice. The changes that make no real difference are listed, with the reason, in `tools/mutants_accepted.json`.
- The BANT tables are the same here and in bizdev-cbo.

Checked by hand for this version: `claude plugin validate` on the marketplace and on the plugin, the suite on Python 3.9, 3.11, 3.12 and 3.13, the pictures as files, and the engine on an invented lead from a venture file through evidence, score, question, decision, card and board. One venture file was written by the sales-call skill of bizdev-cbo 0.4.0, with a lead and a call review, then scored here with the confidence score of that review, and read again there. The mutation run of this version made 666 changes: 665 were noticed by a test, 1 is recorded as making no difference, and none survived.

Not checked:

- A full run with a model: the interview, the model proposing evidence from a transcript, the wording of a question and the way a recommendation is given. The engine is tested. No flow was ever run in a live session.
- Whether the model keeps the tone the skill asks for. The engine's own texts are checked for words of a ruling. What the model says around them is not.
- Installing the plugin from this repository, in Claude Code or as a plugin file.
- Founders reading a card.
- The scenarios in `evals/` are written and not run.
- Real cases. The lead in the tests is invented.
- The other skills of bizdev-cbo beside this one on the same venture file. Only sales-call was tried, once, by hand.
- The shared core here is the one of bizdev-cbo 0.2.1. The newer core there was not brought over.
- Windows.
- The page as GitHub renders it.
