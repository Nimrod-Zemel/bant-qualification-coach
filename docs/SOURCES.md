# Sources

What each part of the skill rests on. Reading copies of the guides are in [`docs/guides/`](guides/README.md), and `coverage.json` in each guide folder says, section by section, where the skill holds it.

## The guides

| Source | What is taken from it |
| --- | --- |
| Dan Launchpad's sales guide, V3 of 28 December 2025 | The four letters by the type of customer, the question bank, the difference between a vitamin and a painkiller, the goal of a fast no or a qualified yes, and how to run the conversation |
| The author's BANT page | The review after a call with its confidence score, and the question the page says not to ask about the budget, with the one it asks in its place |

By the author's decision of 26 November 2026 the sales guide, by customer type, is the governing version of BANT. The frame and the question bank are quoted from it word for word, and `tools/guide.py --check` verifies that.

## What the guides do not say

These parts were proposed while the skill was designed and approved by the author on 17 December 2026. None of them is a quote from a guide.

| Part | What was approved |
| --- | --- |
| The four levels | 0 nothing known, 1 the founder's hypothesis, 2 the customer said, 3 the customer gave a number, a name, a date or a deed |
| The closed list of signs | Nineteen signs, each written from a line of the guide: a question of the frame or of the bank, or one of the Fast No signs |
| The order between letters at the same level | Need first, as the guide calls it the most critical part. Then authority, budget, timeline |
| An answer against | Evidence that contradicts a sign gives no level, marks the letter and closes the sign |
| Need as a gate | A recommendation to talk about a Proof of Value is not given while need is below level 2 |
| The founder's estimate beside the total | A gap of two or more on the scale of 1 to 5 is a finding |
| Old evidence | Evidence older than 60 days is marked. The score does not drop |
| A score and a recommendation | The skill may score and recommend. A recommendation is a recommendation only, and it leaves the founder room to think and to decide otherwise |

The Fast No signs were worded for the sales-call skill of bizdev-cbo from the sales guide, and are held here unchanged.

## Field experience

Two principles rest on the combined knowledge and experience of several managers in the field: deeds weigh more than words, and what a customer gives is counted in four currencies, time, resources, reputation and money. The four currencies are held in the shared tables, the same ones as in bizdev-cbo.

## Not used

Nothing in the skill is taken from a source outside these. No outside framework for qualifying leads was read into the tables.
