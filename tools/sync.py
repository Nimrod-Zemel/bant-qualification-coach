#!/usr/bin/env python3
"""Keep the BANT tables the same here and in bizdev-cbo.

  python3 tools/sync.py --check --other PATH   fail when the shared tables differ from a clone of bizdev-cbo
  python3 tools/sync.py --pull --other PATH    copy the shared tables from that clone into this repository
  python3 tools/sync.py --format               rewrite the tables file in its one fixed layout

The frame, the question bank, the Fast No signs, the review questions and the
reminders are held twice: here, and in the sales-call skill of bizdev-cbo. A
founder may install either or both, so each repository carries its own copy,
and every change is made in both. This tool is how a change that was made in
one place only is noticed. The shared core is reported too, and never fails
the check: the two repositories may be released at different times.

It reads two folders on this machine and opens no network connection.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MINE = os.path.join("bant-qualification-coach", "skills", "bant-qualification-coach", "data", "tables.json")
THEIRS = os.path.join("bizdev-cbo", "skills", "sales-call", "data", "tables.json")
CORE = os.path.join("core", "bizdev_core")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def _row(value):
    return json.dumps(value, ensure_ascii=False)


def _block(value, pad):
    inner = pad + "  "
    if isinstance(value, list) and value and all(isinstance(entry, dict) for entry in value):
        return "[\n" + ",\n".join(inner + _row(entry) for entry in value) + "\n" + pad + "]"
    if isinstance(value, dict) and value and all(isinstance(entry, (list, dict)) for entry in value.values()):
        return "{\n" + ",\n".join("%s%s: %s" % (inner, json.dumps(key), _block(entry, inner))
                                  for key, entry in value.items()) + "\n" + pad + "}"
    return _row(value)


def layout(tables):
    """The tables file in its one fixed layout: a table to a block, a row to a line."""
    return "{\n" + ",\n".join("  %s: %s" % (json.dumps(key), _block(value, "  ")) for key, value in tables.items()) + "\n}\n"


def differences(mine, theirs):
    """Where the shared tables differ, as sentences. An empty list means the two copies are the same."""
    found = []
    for name in mine["shared_with_bizdev_cbo"]:
        if name not in theirs:
            found.append("table %s is not in the other copy" % name)
        elif mine[name] != theirs[name]:
            ours, other = _rows(mine[name]), _rows(theirs[name])
            changed = sorted(key for key in set(ours) | set(other) if ours.get(key) != other.get(key))
            found.append("table %s differs in: %s" % (name, ", ".join(changed)))
    return found


def _rows(table):
    """The rows of a table by their id, whether the table is a list or a mapping of lists."""
    rows = table if isinstance(table, list) else [row for part in table.values() for row in part]
    return {row["id"]: row for row in rows}


def core_drift(other):
    """Files of the shared core that are not the same in the two repositories. Reported, never a failure."""
    drift = []
    theirs = os.path.join(other, CORE)
    names = sorted(set(os.listdir(os.path.join(ROOT, CORE))) | set(os.listdir(theirs) if os.path.isdir(theirs) else []))
    for name in names:
        if not name.endswith(".py"):
            continue
        paths = [os.path.join(ROOT, CORE, name), os.path.join(theirs, name)]
        if not all(os.path.isfile(path) for path in paths) or read(paths[0]) != read(paths[1]):
            drift.append(name)
    return drift


def main(argv):
    if "--format" in argv:
        path = os.path.join(ROOT, MINE)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(layout(json.loads(read(path))))
        return 0
    if "--other" not in argv or argv.index("--other") + 1 >= len(argv) or not {"--check", "--pull"} & set(argv):
        sys.stderr.write(__doc__)
        return 2
    other = argv[argv.index("--other") + 1]
    try:
        mine, theirs = json.loads(read(os.path.join(ROOT, MINE))), json.loads(read(os.path.join(other, THEIRS)))
    except (OSError, ValueError) as error:
        sys.stderr.write("sync: cannot read the tables: %s\n" % error)
        return 2
    found = differences(mine, theirs)
    if "--pull" in argv:
        for name in mine["shared_with_bizdev_cbo"]:
            if name in theirs:
                mine[name] = theirs[name]
        with open(os.path.join(ROOT, MINE), "w", encoding="utf-8") as handle:
            handle.write(layout(mine))
        print("sync: pulled %d shared tables, %d of them changed" % (len(mine["shared_with_bizdev_cbo"]), len(found)))
        return 0
    for name in core_drift(other):
        print("sync: note, the shared core differs in %s" % name)
    if found:
        sys.stderr.write("the BANT tables are not the same in the two repositories:\n  " + "\n  ".join(found) + "\n")
        return 1
    print("sync: %d shared tables, the same in both repositories" % len(mine["shared_with_bizdev_cbo"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
