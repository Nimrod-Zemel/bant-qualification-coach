# Guides

The guides the skill is built from, kept as the author wrote them.

**These files are not open source.** Copyright Nimrod Zemel and Dan Launchpad. All rights reserved. The Apache-2.0 licence of this repository covers the code and does not cover anything in this folder.

The owner states that all consents to publish these guides are in place and that he owns their content (28 November 2026).

## What is in a guide folder

| File | What it is |
| --- | --- |
| `*.md` | A reading copy, copied from the author's page or PDF. The first line of the copy says from where and when |
| `coverage.json` | For every section of the guide: where the skill holds it, or why it does not |

`python3 tools/guide.py --check` verifies that every section is accounted for, and that the lists the skill quotes are word for word from the guide.

Both reading copies were made for the bizdev-cbo repository, by the same author, and are the same files as there.

## sales

`sales-guide.he.md` is the sales guide, V3 of 28 December 2025. It was received as a PDF and the copy was typed from it, so line breaks and lists were rebuilt by hand. It is the governing version of BANT, by customer type. Chapters 2 and 3, the frame and the question bank, are the heart of this skill. Chapters 4 and 5 belong to other skills of bizdev-cbo and are listed in `coverage.json` as left out, with the reason.

## bant

`bant-guide.en.md` is the English version on the author's BANT page. By the author's decision of 26 November 2026 the sales guide is the governing version, so from this page the skill takes two things: the review after a call, with its confidence score, and the question the page says not to ask. The other sections are listed in `coverage.json` with where they are held or why they are left out.
