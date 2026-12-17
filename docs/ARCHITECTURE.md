# Architecture

## The idea

The skill has two halves. The model interviews the founder, reads what the founder brings and phrases the answer. Code does everything that can be computed or checked: whether a quote is in its source, the level of each letter, the total, what is missing, the next question and the recommendation. Where an answer depends on business judgement, the code shows the picture and asks. The founder decides.

The model never writes a score. It proposes evidence, and each piece of evidence names a sign from a closed list. Everything after that is a table.

## Layout

```
.claude-plugin/marketplace.json     one marketplace, one plugin
bant-qualification-coach/           the plugin
  .claude-plugin/plugin.json
  skills/bant-qualification-coach/  the skill, a folder that works on its own
    SKILL.md                        the flow, short
    references/method.md            the method in one page
    data/                           tables.json, interview.json, i18n.json, and a copy of the shared tables
    scripts/bant.py                 the entry point, written by the build
    scripts/bant_engine/            the engine
      engine.py                     the commands, the documents and the self-check of the tables
      score.py                      the arithmetic, as pure functions
      quotes.py                     the checks on wording
      _core/                        the shared core, copied in by the build
core/bizdev_core/                   the shared core, the one place it is edited here
core/shared.json                    the shared tables, the one place they are edited here
tools/                              build.py, guide.py, mutate.py, sync.py, make_assets.py
tests/                              the suite and an invented example lead
docs/                               this file, assumptions, sources, releasing, guides
evals/                              scenarios for a run with a model
assets/                             the README pictures and their SVG sources, drawn by tools/make_assets.py
licenses/                           the license text of every source listed in THIRD_PARTY_NOTICES.md
```

The skill folder works on its own. That is why the shared core is copied into it by `tools/build.py` and not imported from outside it.

## From what the founder brings to a decision

| Step | The model | The code |
| --- | --- | --- |
| The source | Saves the transcript or the summary as a file in the founder's folder | Nothing |
| Evidence | Proposes a sign, the customer's words and what the customer gave | Checks the sign against the closed list and the type of customer, and refuses a quote that is not in the source |
| The score | Nothing | A level for each letter, the total, the marks |
| What is missing | Nothing | The signs the customer has not answered, and what was answered against |
| The next question | Fits the wording to the lead | Picks the question from the bank, and checks the wording against what the guide says not to ask |
| The recommendation | Gives it as a direction to weigh | Reads it from the advice table, with what it rests on, what the engine does not see and the question back |
| The decision | Asks the founder | Records it beside the recommendation of that moment |

## Evidence

One record for each thing the customer said or did, and for each hypothesis of the founder.

```
id          E1, E2, ...
lead        the lead it is about
sign        one of the signs in the table
letter      need, authority, budget or timeline, taken from the sign
basis       customer or hypothesis
direction   supports or contradicts
date        when it was said or done
quote       the customer's words, or the founder's hypothesis
value       what the customer gave: a number, a name, a date or a deed
gave        the currencies it cost the customer: time, resources, reputation, money
from        where it is from, in the founder's words
verified    true when the quote was found in a source file
```

The engine refuses evidence from the customer with no words, a quote that is not in the source it was given, a hypothesis that contradicts, a sign that does not apply to the lead's type of customer, and a date after today.

## The tables

`data/tables.json` holds everything the engine decides by.

| Table | What it holds |
| --- | --- |
| `frame`, `questions`, `signals`, `postmortem`, `reminders` | The guide: the four letters by type of customer, the question bank, the Fast No signs, the review after a call, how to run the conversation. Shared with bizdev-cbo |
| `letters` | The four letters in the order that breaks a tie: need, authority, budget, timeline |
| `levels` | The four levels, 0 to 3 |
| `signs` | The closed list: for each sign its letter, the level it reaches, the types of customer it applies to, the questions that ask about it, and the Fast No sign it carries |
| `advice_rows`, `advice` | The recommendation: rows with conditions, read in order, and the three texts they give |
| `advice_frame`, `blind_spots` | What is printed with every recommendation |
| `decisions` | The founder's four decisions, and the recommendation each one fits |
| `verdict_words` | Words no text the founder reads may use |
| `do_not_ask` | Wordings the guide says not to ask, and the question to ask in their place |
| `settings` | The numbers: days until evidence is old, the least length of a quote, the gap that is a finding, the step of the band |
| `rules` | The findings and the conditions under which each is raised |
| `forms` | The fields of a piece of evidence and of a decision |

## The score

`score.py` is pure functions over the tables and the evidence of one lead.

- A piece of evidence that supports reaches level 1 when it is a hypothesis, and otherwise the level of its sign. A sign of level 3 with no `value` reaches level 2.
- A letter stands at the highest level its supporting evidence reaches.
- A letter with evidence that contradicts is marked. Its level does not change.
- A letter is marked old when all of its strongest evidence is older than the number of days in `settings`.
- A letter is marked as resting on memory when none of its strongest evidence has a checked source.
- The total is the sum of the four levels. The band is the total on the founder's scale of 1 to 5.

## The recommendation

The advice table is rows with conditions over the facts of one lead: the four levels, the total, how many letters were answered against, and whether need was. The engine takes the first row whose conditions hold. The last row has no conditions.

A recommendation is never printed alone. The engine attaches the ids of the evidence it rests on, the list of what the engine does not see, and the question back to the founder. `doctor` fails when a text the founder reads uses a word from `verdict_words`.

## The shared core and the venture file

The core is a copy of the core of bizdev-cbo as it stood at its version 0.2.1: the venture file, the interview engine, findings, rules as data, the ledger of leads, and the command line. The core of bizdev-cbo has moved on since, and what it added there is not needed here. The venture file has the same schema, `bizdev-cbo/venture@1`, so a founder who uses both sets of skills keeps one file.

This skill writes to the section `bant`:

```
bant
  answers      the founder's answers to the interview, by question id
  evidence     the list of evidence
  relations    what a lead is, when it is not a customer: by lead id
  confidence   the founder's estimate, 1 to 5, and its date: by lead id
  decisions    the founder's decisions, each with the recommendation, the score and the total of that moment
```

It reads two things it does not write: the list `leads`, which every skill shares, and `calls.debriefs`, where the sales-call skill of bizdev-cbo keeps the confidence score of a call review. That score is used as the founder's estimate until one is given here.

## Two repositories, one BANT

The five guide tables are held here and in the sales-call skill of bizdev-cbo. A founder may install either or both, so each repository is complete without the other, and every change to those tables is made in both. `tools/sync.py --check` compares them against a clone of the other repository, and CI runs it on every push. It reports a difference in the shared core as a note and does not fail on it, because the two repositories are released at different times. Today the note names four files.

## Findings and exit codes

Every check returns findings. A finding has a code, a severity and parameters. Its text comes from `i18n.json` in Hebrew and English.

| Severity | Meaning | Exit code |
| --- | --- | --- |
| note | information | 0 |
| ask | a question for the founder, not an error | 1 |
| stop | the engine does not go on: the lead is not a customer | 2 |
| (error) | bad usage, a refused quote, an unreadable file, an internal fault | 10 |

An internal fault is always 10, so it cannot be read as "ask" or "stop".
