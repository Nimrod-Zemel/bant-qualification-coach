# Releasing

## Every change

```
python3 tools/build.py
python3 tools/guide.py --check
python3 -B -m unittest discover -s tests -t tests
claude plugin validate . && claude plugin validate ./bant-qualification-coach
```

`python3 tools/mutate.py` runs the mutation tests: it changes the engine and the shared core in one small way at a time and expects a test to notice. It takes several minutes, and CI runs it once on every push. A change that truly makes no difference is recorded in `tools/mutants_accepted.json` with the reason.

## A change to the BANT tables

The frame, the question bank, the Fast No signs, the review questions and the reminders are held here and in the sales-call skill of bizdev-cbo. A change to one of them is made in both repositories.

```
python3 tools/sync.py --check --other ../bizdev-cbo
```

The check fails while the two copies differ. CI runs it on every push, against the main branch of bizdev-cbo. To bring a change that was made there into this repository:

```
python3 tools/sync.py --pull --other ../bizdev-cbo
python3 tools/build.py
```

A change made here first is typed into `bizdev-cbo/skills/sales-call/data/tables.json` in the other repository, and the check is run again. The signs of this skill quote no text of those tables, and they point at questions by id. After a question is added or removed, `doctor` says which sign points at nothing.

The shared core under `core/` is a copy of the core of bizdev-cbo at its version 0.2.1. The check reports every core file that differs today and does not fail on it. Bring a newer core over only together with its tests.

## A new version

The version is written in these places, and tests check that they agree:

- `bant-qualification-coach/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- the `__init__.py` of the engine, under `bant-qualification-coach/skills/bant-qualification-coach/scripts/bant_engine/`
- the first entry of `CHANGELOG.md`
- the version line near the top of `README.md` and of `README.he.md`

The first entry of `CHANGELOG.md` also holds the lists of what was checked for the version and what was not. The README points to it, and a test reads it.

## The pictures

```
python3 tools/make_assets.py
```

It writes the SVG sources to `assets/src/` and renders them to PNG when `rsvg-convert` and the Inter typeface are installed. A test compares the SVG sources with what the tool draws. `assets/social-preview.png` is uploaded by hand in the settings of the repository.

## The plugin file

```
cd bant-qualification-coach
zip -r ../../bant-qualification-coach.plugin .
```

## Commits

Commits carry the author's name only.
