# Security

## What the engine does and does not do

The engine of the skill is Python, standard library only.

- It opens no network connection and starts no other program.
- It does not read environment variables.
- It writes a file only when a command is given `--write` (the venture file) or `--out` (a card or a board), and only at the path given.
- It reads one more kind of file: the transcript or summary named with `--source`, to check that a quote is in it. It reads it as text and keeps none of it. Only the quote itself is filed.
- It writes nothing into the skill folder, and no bytecode.
- A file planted beside the entry script does not shadow the standard library, and planted bytecode is not loaded.

`doctor` reads the source that is about to run and reports the modules it imports. `tools/sync.py`, which compares this repository with bizdev-cbo, reads two folders on the machine and opens no connection. In CI the other repository is fetched by the checkout action, not by the tool.

## What a founder's files hold

A venture file holds the names of leads, what their people said, and the founder's own estimates and decisions. A transcript holds a whole conversation. Both stay where the founder keeps them. Nothing here sends them anywhere. Do not commit either to a public repository.

A card and a board are the founder's working papers. They say where a lead stands and what the founder decided. Neither is written for the customer to read.

Consent to record a call, and to keep its transcript, is the founder's responsibility.

## Limits you should know

- **A checked quote is not a true statement.** The engine checks that the words are in the source. It cannot know whether the customer meant them, or whether they still hold.
- **The model picks the sign.** The engine checks that the sign exists and applies to the type of customer. It does not check that the quote is about that sign. A quote filed under the wrong sign gives a wrong level.
- **Evidence from memory is taken as given.** With no source file, the founder's account of what the customer said is filed and marked as memory.
- **The tone is checked in the engine's texts only.** `doctor` fails when a text of the engine is worded as a ruling. What the model says around those texts is instructed in `SKILL.md` and enforced by no code.
- **Text the founder pastes is treated as data.** The skill instructs the model so. No code enforces it.
- **A recommendation is not advice on a deal.** It is a direction read from a table over what was recorded. The decision is the founder's.

## Reporting a problem

Open an issue in this repository, or write to the repository owner through GitHub. Do not include a real venture file or a real transcript in a report.
