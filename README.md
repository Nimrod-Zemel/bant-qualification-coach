<!-- THIRD-PARTY: founder-skills (page structure, rewritten). See THIRD_PARTY_NOTICES.md. -->
<p align="center">
  <img src="assets/header.png" alt="BANT Coach. Where a lead stands, from evidence. A skill for early-stage founders." />
</p>

[![CI](https://github.com/Nimrod-Zemel/bant-qualification-coach/actions/workflows/ci.yml/badge.svg)](https://github.com/Nimrod-Zemel/bant-qualification-coach/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-3FB27F.svg)](https://agentskills.io)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=fff)](https://code.claude.com/docs/en/plugins)
[![Python packages: none](https://img.shields.io/badge/python_packages-none-3FB27F.svg)](SECURITY.md)

**A BANT coach for an early-stage founder: a score for each sales lead on Budget, Authority, Need and Timing, what is still missing, and the next question to ask.** By [Nimrod Zemel](https://github.com/Nimrod-Zemel), built on the BANT guide of [Dan Launchpad](https://www.danlaunchpad.co.il/), Tel Aviv University's venture enhancement program.

Ask an AI whether a lead is any good and it answers from the mood of your message. "Great meeting, they loved it" comes back as a hot lead. This skill works the other way around. Every line of the score is a piece of evidence: what the customer said, checked against the transcript when there is one, or what the customer gave. What can be computed is computed in code, with the rules written as data: the level of each letter, what is missing, the next question. And the recommendation is a recommendation only. It comes with what it rests on, what the engine cannot see, and a question back to you. The founder decides.

It covers three things: evidence and the score, what is missing and the next question, and the recommendation with your own decision beside it.

Version 0.1.0. The engine is tested on every push. A full session with a model is still ahead: [the roadmap](ROADMAP.md) says what is built and what is next.

[עברית: README.he.md](README.he.md)

## What is inside

One skill, in one plugin. The skill is a folder that also works on its own.

- **BANT qualification coach** ([`bant-qualification-coach`](bant-qualification-coach/skills/bant-qualification-coach)): the score of a lead from evidence, what is missing, the next question, and a recommendation that is a recommendation only.

It is the same BANT as in [BizDev CBO](https://github.com/Nimrod-Zemel/bizdev-cbo), the full set of business development skills by the same author. Take this one alone, the whole CBO, or both. They read the same `venture.json`, and the BANT tables of the two repositories are checked against each other on every push.

## Contents

- [What is inside](#what-is-inside)
- [What it does](#what-it-does)
  - [Evidence and the score](#evidence-and-the-score)
  - [What is missing, and the next question](#what-is-missing-and-the-next-question)
  - [The recommendation, and your decision](#the-recommendation-and-your-decision)
  - [What the skill holds to](#what-the-skill-holds-to)
- [Getting started](#getting-started)
  - [Claude Code](#claude-code)
  - [Claude: desktop and web](#claude-desktop-and-web)
  - [Together with BizDev CBO](#together-with-bizdev-cbo)
  - [What to expect on your first run](#what-to-expect-on-your-first-run)
- [How it works](#how-it-works)
- [Development](#development)
- [Acknowledgments](#acknowledgments)
- [Contact](#contact)
- [License](#license)

## What it does

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-score.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-score-light.png">
  <img alt="" src="assets/the-score.png">
</picture>

### Evidence and the score

Where a lead stands on each of the four letters. For a founder who came out of a call and wants to know what was really learned in it.

**What it does:**
- Files each thing the customer said against a sign from a closed list, by the type of customer: a small one or a large organization
- Checks a quote against the transcript or the summary it came from, and refuses a quote that is not there
- Gives each letter a level, from nothing known to something the customer gave
- Marks a letter the customer answered against, and marks evidence older than 60 days. Neither lowers the score
- Sets your own estimate, 1 to 5, beside the total, and says when the two are far apart
- Gives no score to an investor or a partner. BANT is for customers

**What to provide:** A transcript, a written summary, or what you remember from the call, and whether the customer is small or large.

**What you get back:** A line such as `N3 A2 B0- T1`, a total out of 12, and for every letter the evidence it rests on.

**Example prompts:**
- "Here is the transcript of yesterday's call. Where does this lead stand?"
- "Score my three open leads and set them side by side."
- "They said there is no budget this year. What does that do to the score?"

| Level | What it means | An example |
| --- | --- | --- |
| 0 | Nothing known | No evidence was filed for the letter |
| 1 | Your hypothesis | "A new regulation probably pushes them to act" |
| 2 | The customer said it | "Finance and IT both have to sign off on a new system" |
| 3 | The customer gave a number, a name, a date or a deed | "We lose about twelve hours a week keying claims in by hand" |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-next-question.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-next-question-light.png">
  <img alt="" src="assets/the-next-question.png">
</picture>

### What is missing, and the next question

What to find out next, and how to ask it. For a founder who is preparing the next conversation with the lead.

**What it does:**
- Lists the signs the customer has not answered yet, letter by letter. A hypothesis of yours does not close a sign
- Keeps an answer against as an answer. A customer who said no is not asked the same thing again
- Picks the next question from the guide's bank, from the lowest letter up, need first
- Fits the question to the type of customer: the small customer's version or the large organization's
- Checks your wording before you use it. "What's your budget?" comes back with the question the guide asks in its place
- Reminds you how the guide runs the conversation: the questions are woven in, not read out as a checklist at the end

**What to provide:** Nothing new. It reads the evidence that was already filed.

**What you get back:** One question for the next conversation, or three before a full call, each with the letter it serves and what an answer would show.

**Example prompts:**
- "What should I ask them on Thursday?"
- "What is still missing before we talk about a Proof of Value?"
- "Is this a good way to ask about the budget?"

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/the-recommendation.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/the-recommendation-light.png">
  <img alt="" src="assets/the-recommendation.png">
</picture>

### The recommendation, and your decision

A direction to weigh, not a verdict. For a founder who asks whether a lead is worth more time.

**What it does:**
- Reads the recommendation from a table of four rows, in order. No model writes it
- Treats need as a gate: a high total with no need heard from the customer does not point at a Proof of Value
- Prints every recommendation with three things: what it rests on, what the engine does not see, and a question back to you
- Records your own decision beside the recommendation of that moment, also when you decide against it
- Fails its own self-check when a text you read is worded as a ruling
- Writes a card for one lead, and a board of all of them. The order of the board is for reading only

**What to provide:** Your own estimate of the lead, and in the end your decision.

**What you get back:** The recommendation with its three companions, a card for the lead, and your decision on record.

**Example prompts:**
- "Should I keep chasing this lead?"
- "Give me the card for Acme."
- "I am going ahead with the pilot anyway. Record that."

| When | The direction |
| --- | --- |
| Need was answered against, and no need was heard from the customer | Weigh releasing the lead or deferring it |
| Two letters or more were answered against | The same |
| A total of 8 or more, need at level 2 or more, and nothing answered against | There is a basis to talk about a Proof of Value |
| Anything else | Go deeper in discovery |

### What the skill holds to

- **Interview first.** Questions from a bank, the mandatory ones first, three at a time, each with its reason.
- **Evidence, not impressions.** A level comes from a filed piece of evidence. The model states no number the engine did not print.
- **Code before judgement.** Levels, totals, gaps, the next question and the recommendation are code, and the rules are written as data.
- **A recommendation only.** A founder at the start of the road can take a tool's words as the last word. This one is built to leave room for doubt.
- **The founder decides.** The decision is recorded as it is, also against the score.
- **One venture file.** It reads and writes the same `venture.json` as the skills of BizDev CBO. A lead is entered once.

> The agent's own instructions are in [`SKILL.md`](bant-qualification-coach/skills/bant-qualification-coach/SKILL.md), for whoever is curious.

## Getting started

### Claude Code

```text
/plugin marketplace add Nimrod-Zemel/bant-qualification-coach
/plugin install bant-qualification-coach@bant-qualification-coach
```

It needs Python 3.9 or newer. There are no packages to install.

### Claude: desktop and web

There is no release file yet. Build the plugin file from a clone:

```bash
git clone https://github.com/Nimrod-Zemel/bant-qualification-coach
cd bant-qualification-coach/bant-qualification-coach
zip -r ../../bant-qualification-coach.plugin .
```

It writes `bant-qualification-coach.plugin` next to the clone. Install that file in Claude as a plugin. The engine needs code execution to be on.

### Together with BizDev CBO

This skill stands on its own, and it also stands beside the ten skills of [BizDev CBO](https://github.com/Nimrod-Zemel/bizdev-cbo). Some founders want one part of the CBO and some want all of it, so each repository is complete without the other. Install both and they share one `venture.json`: a lead entered in the sales-call skill is the lead this skill scores, and the confidence score of a call review there is the estimate this skill sets beside the evidence.

### What to expect on your first run

- **Ask in your own words.** "Where does this lead stand?" or "what should I ask them next?" is enough. Hebrew or English.
- **Name it if it stays quiet.** If the agent answers from general knowledge, say "use the bant-qualification-coach skill".
- **It asks before it answers.** At most three questions a round, the mandatory ones first, each with its reason.
- **It keeps a file.** What you tell it goes into `venture.json` in your working folder: leads, and what customers said. Keep that file out of a public repository.
- **It does not decide for you.** It shows the picture and asks. Every result ends with what the code worked out and what nobody verified.

## How it works

| The model | The code |
|---|---|
| Interviews you, in your language | Picks the next questions: the mandatory ones first, three a round |
| Reads a transcript or a summary, as data | Refuses a quote that is not in the source it was said to come from |
| Proposes evidence: a sign, and the customer's words | Files it against the closed list of signs, and works out the level of each letter |
| Fits the next question to this lead | Picks that question from the guide's bank, and checks the wording |
| Gives the recommendation as a direction to weigh | Reads the recommendation from a table, with what it rests on and what it cannot see |

The skill has an engine in Python, standard library only, with its rules, tables and questions in JSON beside it. The model never writes a score. It proposes evidence, and the engine does the rest.

<details>
<summary><b>See what the engine actually prints</b></summary>

The card of Acme Insurance, an invented lead from the tests, as the code prints it. No model wrote a word of it.

```console
$ python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py card --lead L1 --state tests/fixtures/acme.json --today 2026-12-17 --lang en
# BANT card: Acme Insurance

Customer type: Large customer, enterprise

Score: N3 A2 B0- T1. Total: 6 out of 12.

| Letter | Level | What it rests on | Marks |
| --- | --- | --- | --- |
| N, Need | 3: The customer gave: a number, a name, a date or a deed | The customer put a number on the pain: hours, money or risk |  |
| A, Authority | 2: The customer said | Who else is affected by the solution or involved in the decision |  |
| B, Budget | 0: Nothing known | None | answered against |
| T, Timeline | 1: The founder's hypothesis | Why now, and what the trigger is |  |

## What is missing

- Need: The customer described the problem in their own words, and where it is felt (reaches level 2)
- Need: How they handle the process today, and what they tried that did not work (reaches level 2)
- Need: What happens at the customer if the problem is not solved in the next six months (reaches level 2)
- Need: Which department feels the problem, and whether the users, the stakeholders and the budget sit in the same division (reaches level 2)
- Authority: Who decides or approves, by name or by role (reaches level 3)
- Authority: Whether there is a committee or an internal approval process, and from which amount (reaches level 2)
- Authority: What success would mean for the champion personally (reaches level 2)
- Authority: The decision maker took part in a call, or the champion brought in another stakeholder (reaches level 3)
- Budget: How new technology solutions get approved there, and from which budget (reaches level 2)
- Budget: Which solutions they spend money on today to solve the problem (reaches level 2)
- Budget: Resources were allocated to the Proof of Value: a team member, data or time (reaches level 3)
- Timeline: Why now, and what the trigger is (reaches level 2)
- Timeline: The team's goals for the coming quarter, and how the solution connects to them (reaches level 2)
- Timeline: The stages and timing of the procurement process, and the move between budget years (reaches level 2)
- Timeline: A coming event with a date: a conference, a launch or an audit (reaches level 3)
- Timeline: A next step with a date was agreed (reaches level 3)

## What the customer answered against

- There is an approved procurement budget. The customer: "There is no budget line for this before the next fiscal year."

## The next question

How do new technology solutions usually get approved at your company? (An innovation budget? A departmental one? IT?)

Letter: Budget. An answer would show: How new technology solutions get approved there, and from which budget.

## The recommendation

Where the evidence points: go deeper in discovery before moving forward.

This is a recommendation only. It rests only on what was recorded here, and the decision is yours.

### What the engine does not see

- The engine did not hear the call. It sees only what was recorded.
- The engine cannot know whether what the customer said is true, or still true today.
- The engine does not know your market, your personal tie with the lead, or what was not said in words.
- A low score can be a good lead that has not been asked yet, and a high score can be a polite customer.

A question for you: What do you know about this lead that the score does not?

## Your estimate and your decision

Your estimate: 4 out of 5. The recorded evidence: 3 out of 5.

Your last decision: Move to a Proof of Value (2026-12-17).

## What was checked and what was not

- Worked out in code: a level for each letter, the total, the open signs, the next question and the recommendation. A quote that was given a source was checked against the source.
- Not checked: whether what the customer said is true, whether the lead will buy, and anything not recorded here. The decision is yours.
```

</details>

<!-- stats:start -->
In numbers, measured by the build:

- 25 engine commands, and 7 interview questions, 4 of them asked before anything is scored.
- 19 signs of evidence in a closed list, and 18 rules written as data, where the author can read and change them.
- 2 source guides, with 12 sections accounted for one by one.
- 255 tests.
<!-- stats:end -->

The design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). What the skill rests on: [docs/SOURCES.md](docs/SOURCES.md). What the engine does with your files, and its limits: [SECURITY.md](SECURITY.md). What was checked for each version, and what was not: [CHANGELOG.md](CHANGELOG.md).

## Development

Nothing to install. Python 3.9 or newer is enough.

```bash
git clone https://github.com/Nimrod-Zemel/bant-qualification-coach.git
cd bant-qualification-coach
python3 tools/build.py                              # copy the core into the skill, write the entry script and the numbers
python3 tools/guide.py --check                      # every section of every guide has its place in the skill
python3 -B -m unittest discover -s tests -t tests   # the test suite
```

Most changes are a change to a sign, to a row of the advice table or to a question, and those are JSON:

1. Edit a table under `bant-qualification-coach/skills/bant-qualification-coach/data/`, or a shared one under `core/`.
2. Run the three commands.
3. Commit. CI repeats them on Linux and on macOS, with Python 3.9 and with Python 3.13, runs the self-check of the engine, runs the mutation tests, and compares the BANT tables with the ones in BizDev CBO.

The BANT tables are held in two repositories. A change to one of them is made in both, and this is how to see that it was:

```bash
git clone https://github.com/Nimrod-Zemel/bizdev-cbo.git ../bizdev-cbo
python3 tools/sync.py --check --other ../bizdev-cbo   # the shared tables are the same in both
python3 tools/sync.py --pull --other ../bizdev-cbo    # or copy them from there into this repository
```

The engine runs without a model:

```bash
python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py signs --lang en
python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py score --lead L1 --state tests/fixtures/acme.json --lang en
python3 bant-qualification-coach/skills/bant-qualification-coach/scripts/bant.py ask --lead L1 --count 3 --state tests/fixtures/acme.json --lang en
```

```text
bant-qualification-coach/   the plugin
  skills/bant-qualification-coach/
    SKILL.md                the flow, as the model reads it
    data/                   the rules, the tables and the question bank, as JSON
    scripts/                the engine, standard library only
    references/             the method in one page
core/                       the code and the tables shared with BizDev CBO, copied in by the build
tools/                      build, guide coverage, mutation tests, the sync check, the picture generator
tests/                      unittest suite, and an invented example lead
evals/                      scenarios for a run with a model, written and not run
docs/                       architecture, sources, assumptions, releasing
docs/guides/                reading copies of the guides, all rights reserved
assets/                     the pictures of this page and their SVG sources
licenses/                   the license text of every source, unmodified
```

More: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/RELEASING.md](docs/RELEASING.md), [ROADMAP.md](ROADMAP.md).

## Acknowledgments

Each credit is for what actually came from where. Adapted material, with its commit and license text, is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Ideas are in [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md).

- **[Dan Launchpad](https://www.danlaunchpad.co.il/)**, Tel Aviv University. The guides the skill is built on: the sales guide, with BANT by the type of customer, and the BANT page.
- **[lool ventures](https://github.com/lool-ventures/founder-skills)**, founder-skills. The structure of this page.

## Contact

- **A rule that is wrong, and bugs:** [GitHub Issues](https://github.com/Nimrod-Zemel/bant-qualification-coach/issues)
- **Security problems:** how to report one is in [SECURITY.md](SECURITY.md)
- **Dan Launchpad:** [danlaunchpad.co.il](https://www.danlaunchpad.co.il/)

## License

[Apache 2.0](LICENSE) for the code and the documentation. The guides under [`docs/guides/`](docs/guides/README.md) are not open source: all rights reserved.
