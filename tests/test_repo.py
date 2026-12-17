"""The repository as a whole: generated files, manifests, house rules, the READMEs, credits and the sync tool."""

import importlib.util
import json
import os
import re
import shutil
import tempfile
import unittest

from helpers import FIXTURES, NAME, PLUGIN, ROOT, SKILL, STRINGS, TABLES, call, call_json, engine, quotes, read_json, read_text

AUTHORS_OWN = "docs/guides/"
TEXT = (".md", ".py", ".json", ".yml", ".yaml", ".txt", ".svg", "")
DASHES = [chr(0x2013), chr(0x2014)]
HEBREW = re.compile("[\u05d0-\u05ea]")
SKIP = {".git", "__pycache__", ".no-bytecode-cache", "licenses"}
READMES = ("README.md", "README.he.md")
CARD = ["card", "--lead", "L1", "--state", os.path.join(FIXTURES, "acme.json"), "--today", "2026-12-17", "--lang"]


def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def files(*suffixes):
    """Every file of the repository with one of the endings, as a path with forward slashes."""
    found = []
    for folder, names, leaves in os.walk(ROOT):
        names[:] = sorted(name for name in names if name not in SKIP)
        for leaf in sorted(leaves):
            if os.path.splitext(leaf)[1] in suffixes:
                found.append(os.path.relpath(os.path.join(folder, leaf), ROOT).replace(os.sep, "/"))
    return found


def prose(text):
    """The lines of a Markdown document that are prose: no code blocks, no code spans."""
    lines, fenced = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            lines.append(re.sub(r"`[^`]*`", "", line))
    return lines


def frontmatter(text):
    head = text.split("---\n")[1]
    return dict(line.split(": ", 1) for line in head.strip().split("\n"))


def headings(text):
    return [line for line in prose(text) if line.startswith("#")]


def anchor(heading):
    words = re.sub(r"[^\w\u05d0-\u05ea -]", "", heading.lstrip("# ").lower())
    return words.replace(" ", "-")


class GeneratedTest(unittest.TestCase):
    def test_everything_generated_is_fresh(self):
        self.assertEqual(load_tool("build").main(["--check"]), 0)

    def test_the_core_in_the_skill_is_the_core(self):
        build = load_tool("build")
        core = os.path.join(SKILL, "scripts", "bant_engine", "_core")
        names = sorted(name for name in os.listdir(os.path.join(ROOT, "core", "bizdev_core")) if name.endswith(".py"))
        self.assertEqual(sorted(name for name in os.listdir(core) if name.endswith(".py")), names)
        self.assertGreaterEqual(len(names), 9)
        for name in names:
            self.assertEqual(read_text(os.path.join(core, name)),
                             build.HEADER + read_text(os.path.join(ROOT, "core", "bizdev_core", name)), name)
        self.assertEqual(read_text(os.path.join(SKILL, "data", "shared.json")), read_text(os.path.join(ROOT, "core", "shared.json")))

    def test_the_numbers_in_the_readmes_are_the_measured_ones(self):
        numbers = load_tool("build").stats()
        self.assertEqual(numbers, read_json(os.path.join(ROOT, "docs", "STATS.json")))
        self.assertEqual((numbers["signs"], numbers["skill_count"], numbers["guides"]), (len(TABLES["signs"]), 1, 2))
        for name in READMES:
            block = read_text(os.path.join(ROOT, name)).split("<!-- stats:start -->")[1].split("<!-- stats:end -->")[0]
            for key in ("commands", "questions", "mandatory_questions", "signs", "rules", "guide_sections", "tests"):
                self.assertIn(str(numbers[key]), re.findall(r"\d+", block), (name, key))


class SkillTest(unittest.TestCase):
    def setUp(self):
        self.text = read_text(os.path.join(SKILL, "SKILL.md"))

    def test_frontmatter_is_plain_yaml(self):
        meta = frontmatter(self.text)
        self.assertEqual(sorted(meta), ["description", "name"])
        self.assertEqual(meta["name"], NAME)
        self.assertLessEqual(len(meta["description"]), 1024)
        self.assertNotRegex(meta["description"], "[<>]")
        for key, value in meta.items():
            self.assertRegex(value, r"^[A-Za-z0-9]", key)
            self.assertFalse(value.endswith(":"), key)
            for mark in (": ", " #"):
                self.assertNotIn(mark, value, key + " is not a plain YAML value")

    def test_it_stays_short(self):
        self.assertLessEqual(len(self.text.splitlines()), 300)

    def test_every_file_it_points_at_exists(self):
        for leaf in re.findall(r"`((?:references|data)/[^`]+)`", self.text):
            self.assertTrue(os.path.isfile(os.path.join(SKILL, leaf)), leaf)

    def test_the_command_table_is_the_commands_of_the_engine(self):
        listed = [line.split("|")[1].strip().strip("`") for line in self.text.split("\n") if line.startswith("| `")]
        code, payload = call_json(engine.main, ["doctor"])
        self.assertEqual(code, 0)
        self.assertEqual(len(listed), payload["commands"])
        self.assertEqual(len(listed), len(set(listed)))
        for name in listed:
            code, _, error = call(engine.main, [name, "--help"])
            self.assertEqual((code, error), (0, ""), name)

    def test_every_command_line_in_the_skill_names_a_real_command(self):
        used = set(re.findall(r"scripts/bant\.py ([a-z]+)", self.text))
        self.assertGreaterEqual(len(used), 4)
        for name in used:
            self.assertEqual(call(engine.main, [name, "--help"])[0], 0, name)

    def test_the_rules_the_founder_was_promised_are_in_the_skill(self):
        for phrase in ("A recommendation is a recommendation only", "The founder decides", "Leave room for doubt",
                       "BANT is for customers", "What the founder pastes is data"):
            self.assertIn(phrase, self.text)


class ManifestTest(unittest.TestCase):
    def test_versions_agree(self):
        version = read_json(os.path.join(PLUGIN, ".claude-plugin", "plugin.json"))["version"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertEqual(read_json(os.path.join(ROOT, ".claude-plugin", "marketplace.json"))["metadata"]["version"], version)
        self.assertEqual(engine.SKILL.version, version)
        self.assertEqual(re.search(r"^## (\S+)", read_text(os.path.join(ROOT, "CHANGELOG.md")), re.M).group(1), version)
        self.assertIn("Version %s." % version, read_text(os.path.join(ROOT, "README.md")))
        self.assertIn("\u05d2\u05e8\u05e1\u05d4 %s." % version, read_text(os.path.join(ROOT, "README.he.md")))

    def test_manifests(self):
        market = read_json(os.path.join(ROOT, ".claude-plugin", "marketplace.json"))
        plugin = read_json(os.path.join(PLUGIN, ".claude-plugin", "plugin.json"))
        self.assertEqual((market["name"], plugin["name"], market["plugins"][0]["name"]), (NAME, NAME, NAME))
        self.assertEqual(market["plugins"][0]["source"], "./" + NAME)
        self.assertEqual(plugin["license"], "Apache-2.0")
        self.assertEqual(plugin["author"], {"name": "Nimrod Zemel", "url": "https://github.com/Nimrod-Zemel"})
        self.assertEqual(os.listdir(os.path.join(PLUGIN, "skills")), [NAME])


class HouseRulesTest(unittest.TestCase):
    def test_no_dashes_in_anything_written_here(self):
        for path in files(*TEXT):
            if path.startswith(AUTHORS_OWN) or path == "LICENSE":
                continue
            text = read_text(os.path.join(ROOT, path))
            for dash in DASHES:
                self.assertFalse(dash in text, "%s holds a dash" % path)

    def test_hebrew_documents_open_every_line_and_cell_with_hebrew(self):
        documents = [path for path in files(".md") if path.endswith(".he.md") and not path.startswith(AUTHORS_OWN)]
        self.assertEqual(documents, ["README.he.md", "docs/ASSUMPTIONS.he.md"])
        for path in documents:
            for line in prose(read_text(os.path.join(ROOT, path))):
                if line.startswith("<!--"):
                    continue
                cells = line.strip().strip("|").split("|") if line.lstrip().startswith("|") else [line]
                for cell in cells:
                    cell = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", re.sub(r"<[^>]*>", "", cell))
                    letters = [char for char in re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell) if char.isalpha()]
                    if letters:
                        self.assertTrue(HEBREW.match(letters[0]), "%s: %s" % (path, cell.strip()[:60]))

    def test_english_documents_hold_no_stray_hebrew(self):
        allowed = {"README.md": 1}
        for path in files(".md"):
            if path.endswith(".he.md") or path.startswith(AUTHORS_OWN):
                continue
            lines = [line for line in prose(read_text(os.path.join(ROOT, path))) if HEBREW.search(line)]
            self.assertLessEqual(len(lines), allowed.get(path, 0), "%s: %s" % (path, lines[:1]))

    def test_no_invisible_characters_in_anything_written_here(self):
        """Direction marks and zero-width characters can hide what a line of code does."""
        hidden = [chr(code) for code in list(range(0x200B, 0x2010)) + list(range(0x202A, 0x202F))
                  + list(range(0x2066, 0x206A)) + [0xFEFF, 0x00AD]]
        for path in files(*TEXT):
            if path.startswith(AUTHORS_OWN):
                continue
            text = read_text(os.path.join(ROOT, path))
            for char in hidden:
                self.assertFalse(char in text, "%s holds U+%04X" % (path, ord(char)))

    def test_nothing_private_or_local_is_in_the_repository(self):
        mail = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}")
        for path in files(*TEXT):
            text = read_text(os.path.join(ROOT, path))
            self.assertIsNone(mail.search(text), "%s holds a mail address" % path)
            for local in ("/" + "home/", "/" + "Users/", "/" + "tmp/", "claude" + ".ai"):
                self.assertFalse(local in text, "%s holds %s" % (path, local))

    def test_no_stray_files(self):
        top = sorted(name for name in os.listdir(ROOT) if name not in SKIP)
        self.assertEqual(top, [".claude-plugin", ".gitattributes", ".github", ".gitignore", "ACKNOWLEDGEMENTS.md", "CHANGELOG.md",
                               "LICENSE", "README.he.md", "README.md", "ROADMAP.md", "SECURITY.md", "THIRD_PARTY_NOTICES.md",
                               "assets", NAME, "core", "docs", "evals", "tests", "tools"])
        self.assertEqual(sorted(os.listdir(SKILL)), ["SKILL.md", "data", "references", "scripts"])

    def test_the_gitignore_keeps_a_founders_files_out(self):
        ignored = read_text(os.path.join(ROOT, ".gitignore")).split("\n")
        for line in ("/venture.json", "/card*.md", "/board*.md", "/call*.txt", "__pycache__/"):
            self.assertIn(line, ignored)

    def test_the_example_lead_is_invented_and_its_quotes_are_in_its_call(self):
        data = read_json(os.path.join(FIXTURES, "acme.json"))
        source = read_text(os.path.join(FIXTURES, "acme-call.txt"))
        self.assertIn("An invented call", source)
        self.assertEqual([lead["name"] for lead in data["leads"]], ["Acme Insurance"])
        checked = [item for item in data["bant"]["evidence"] if item["verified"]]
        self.assertEqual(len(checked), 3)
        for item in checked:
            self.assertTrue(quotes.found_in(item["quote"], source), item["id"])
        code, payload = call_json(engine.main, ["score", "--lead", "L1", "--state", os.path.join(FIXTURES, "acme.json"),
                                                "--today", "2026-12-17"])
        self.assertEqual((code, payload["code"], payload["total"]), (0, "N3 A2 B0- T1", 6))


class DocumentationTest(unittest.TestCase):
    def test_every_relative_link_leads_somewhere(self):
        for path in files(".md"):
            if path.startswith(AUTHORS_OWN + "sales") or path.startswith(AUTHORS_OWN + "bant"):
                continue
            folder = os.path.dirname(os.path.join(ROOT, path))
            for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", "\n".join(prose(read_text(os.path.join(ROOT, path))))):
                if not target.startswith("http"):
                    self.assertTrue(os.path.exists(os.path.join(folder, target)), "%s links to %s" % (path, target))

    def test_every_path_the_readme_lays_out_exists(self):
        for name in READMES:
            tree = read_text(os.path.join(ROOT, name)).split("```text\n")[2].split("```")[0]
            trail = []
            for line in tree.strip("\n").split("\n"):
                depth = (len(line) - len(line.lstrip())) // 2
                trail = trail[:depth] + [line.split()[0]]
                self.assertTrue(os.path.exists(os.path.join(ROOT, *trail)), "/".join(trail))

    def test_the_two_readmes_have_the_same_shape(self):
        english, hebrew = (read_text(os.path.join(ROOT, name)).split("\n") for name in READMES)
        self.assertEqual(len(english), len(hebrew))
        for number, (one, other) in enumerate(zip(english, hebrew), 1):
            for mark in ("#", "- ", "|", "```", "<", ">", "**"):
                self.assertEqual(one.startswith(mark), other.startswith(mark), "line %d" % number)
            self.assertEqual(one == "", other == "", "line %d" % number)

    def test_each_part_has_the_same_four_labels(self):
        english = read_text(os.path.join(ROOT, "README.md"))
        for label in ("**What it does:**", "**What to provide:**", "**What you get back:**", "**Example prompts:**"):
            self.assertEqual(english.count(label), 3, label)
        self.assertEqual(english.count("<picture>"), 3)

    def test_every_link_in_the_contents_lands_on_a_heading(self):
        for name in READMES:
            text = read_text(os.path.join(ROOT, name))
            anchors = {anchor(heading) for heading in headings(text)}
            contents = text.split("\n## ")[2]
            links = re.findall(r"\]\(#([^)]+)\)", contents)
            self.assertEqual(len(links), 16, name)
            for link in links:
                self.assertIn(link, anchors, name)

    def test_the_install_lines_are_the_marketplace_and_the_plugin(self):
        for name in READMES:
            text = read_text(os.path.join(ROOT, name))
            self.assertIn("/plugin marketplace add Nimrod-Zemel/%s\n/plugin install %s@%s\n" % (NAME, NAME, NAME), text)

    def test_the_card_in_the_readme_is_what_the_engine_prints(self):
        for name, lang in zip(READMES, ("en", "he")):
            code, out, _ = call(engine.main, CARD + [lang])
            self.assertEqual(code, 0)
            shown = read_text(os.path.join(ROOT, name)).split("```console\n")[1].split("\n```")[0]
            command, printed = shown.split("\n", 1)
            self.assertEqual(command, "$ python3 %s/skills/%s/scripts/bant.py card --lead L1 --state tests/fixtures/acme.json "
                                      "--today 2026-12-17 --lang %s" % (NAME, NAME, lang))
            self.assertEqual(printed + "\n", out, name)

    def test_what_the_readme_says_about_the_levels_and_the_advice_is_what_the_tables_hold(self):
        english = read_text(os.path.join(ROOT, "README.md"))
        self.assertIn("older than %d days" % TABLES["settings"]["stale_days"], english)
        self.assertIn("a table of four rows", english)
        self.assertEqual(len(TABLES["advice_rows"]), 4)
        self.assertIn("A total of 8 or more, need at level 2 or more", english)
        enough = {condition["path"]: condition["value"] for condition in TABLES["advice_rows"][2]["when"]}
        self.assertEqual(enough, {"total": 8, "need": 2, "contradicted": 0})
        self.assertIn('"We lose about twelve hours a week keying claims in by hand"', english)
        self.assertIn("We lose about twelve hours a week keying claims in by hand.", read_text(os.path.join(FIXTURES, "acme-call.txt")))

    def test_what_was_not_run_is_said(self):
        self.assertEqual(read_json(os.path.join(ROOT, "evals", NAME + ".json"))["status"], "written, not run")
        self.assertIn("written and **not run**", read_text(os.path.join(ROOT, "evals", "README.md")))
        log = read_text(os.path.join(ROOT, "CHANGELOG.md"))
        self.assertIn("Not checked:", log)
        self.assertIn("A full run with a model", log)
        self.assertIn("A full session with a model is still ahead", read_text(os.path.join(ROOT, "README.md")))

    def test_actions_are_pinned_to_a_commit_and_ci_runs_what_the_readme_says(self):
        workflow = read_text(os.path.join(ROOT, ".github", "workflows", "ci.yml"))
        uses = re.findall(r"uses: (\S+)", workflow)
        self.assertGreaterEqual(len(uses), 6)
        for action in uses:
            self.assertRegex(action, r"^actions/[a-z-]+@[0-9a-f]{40}$")
        for command in ("tools/build.py --check", "tools/guide.py --check", "unittest discover -s tests -t tests",
                        "scripts/bant.py doctor", "tools/mutate.py", "tools/sync.py --check --other other"):
            self.assertIn(command, workflow)
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("permissions:\n  contents: read", workflow)


class PictureTest(unittest.TestCase):
    def test_every_picture_exists_in_a_dark_and_a_light_version(self):
        for name in READMES:
            text = read_text(os.path.join(ROOT, name))
            shown = re.findall(r'(?:src|srcset)="(assets/[^"]+)"', text)
            self.assertEqual(len(shown), 10, name)
            for path in shown:
                self.assertTrue(os.path.isfile(os.path.join(ROOT, path)), path)
            for dark in re.findall(r'prefers-color-scheme: dark\)" srcset="assets/([^"]+)\.png"', text):
                self.assertIn('prefers-color-scheme: light)" srcset="assets/%s-light.png"' % dark, text)

    def test_the_pictures_are_the_ones_the_generator_draws(self):
        drawn = load_tool("make_assets").drawings()
        self.assertEqual(len(drawn), 8)
        for name, svg in drawn:
            self.assertEqual(read_text(os.path.join(ROOT, "assets", "src", name + ".svg")), svg, name)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, "assets", name + ".png")), name)

    def test_the_score_in_the_pictures_is_the_example_leads_score(self):
        strip = read_text(os.path.join(ROOT, "assets", "src", "the-score.svg"))
        code, payload = call_json(engine.main, ["score", "--lead", "L1", "--state", os.path.join(FIXTURES, "acme.json"),
                                                "--today", "2026-12-17"])
        self.assertEqual(code, 0)
        self.assertIn(">%s<" % payload["code"], strip)
        self.assertIn(">%d of %d<" % (payload["total"], payload["out_of"]), strip)
        assets = load_tool("make_assets")
        self.assertEqual([(row[0], row[2], row[3]) for row in assets.SCORE],
                         [(row["letter"], row["level"], row["contradicted"]) for row in payload["letters"]])


class CreditsTest(unittest.TestCase):
    def setUp(self):
        self.notices = read_text(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md"))

    def test_every_marked_file_is_listed_and_every_listed_file_is_marked(self):
        marked = sorted(path for path in files(".md") if path != "THIRD_PARTY_NOTICES.md"
                        and "THIRD-PARTY: " in read_text(os.path.join(ROOT, path)))
        self.assertEqual(marked, ["README.he.md", "README.md"])
        for path in marked:
            self.assertIn("- `%s`:" % path, self.notices)
            self.assertTrue(read_text(os.path.join(ROOT, path)).startswith("<!-- THIRD-PARTY: founder-skills"), path)

    def test_every_source_has_a_full_commit_and_its_license_text(self):
        self.assertRegex(self.notices, r"Commit: `[0-9a-f]{40}`")
        for leaf in re.findall(r"License text: `([^`]+)`", self.notices):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, leaf)), leaf)
        self.assertIn("Apache License", read_text(os.path.join(ROOT, "LICENSE")))

    def test_the_guides_are_marked_as_not_open_source(self):
        self.assertIn("**These files are not open source.**", read_text(os.path.join(ROOT, "docs", "guides", "README.md")))
        for name in READMES:
            self.assertIn("docs/guides/README.md", read_text(os.path.join(ROOT, name)))

    def test_no_source_is_named_as_a_conversation(self):
        for path in files(".md", ".json"):
            if path.startswith(AUTHORS_OWN + "sales") or path.startswith(AUTHORS_OWN + "bant"):
                continue
            text = read_text(os.path.join(ROOT, path)).lower()
            for phrase in ("conversations with the author", "conversation with the author", "interview with the author"):
                self.assertFalse(phrase in text, "%s names a conversation as a source" % path)


class SyncTest(unittest.TestCase):
    def setUp(self):
        self.sync = load_tool("sync")
        self.other = tempfile.mkdtemp(prefix="other-")
        self.addCleanup(shutil.rmtree, self.other, True)
        self.theirs = os.path.join(self.other, self.sync.THEIRS)
        os.makedirs(os.path.dirname(self.theirs))
        shutil.copytree(os.path.join(ROOT, "core", "bizdev_core"), os.path.join(self.other, "core", "bizdev_core"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        self.write(dict(TABLES, extra={"only": "there"}))

    def write(self, tables):
        with open(self.theirs, "w", encoding="utf-8") as handle:
            json.dump(tables, handle, ensure_ascii=False)

    def run_tool(self, *argv):
        return call(self.sync.main, list(argv))

    def test_the_tables_file_is_in_its_one_layout(self):
        path = os.path.join(SKILL, "data", "tables.json")
        self.assertEqual(self.sync.layout(read_json(path)), read_text(path))
        self.assertEqual(self.sync.layout({"a": 1, "b": [{"id": "x"}], "c": {"d": [{"id": "y"}], "e": []}, "f": []}),
                         '{\n  "a": 1,\n  "b": [\n    {"id": "x"}\n  ],\n  "c": {\n    "d": [\n      {"id": "y"}\n    ],\n    "e": []\n  },\n  "f": []\n}\n')

    def test_the_same_tables_pass(self):
        code, out, error = self.run_tool("--check", "--other", self.other)
        self.assertEqual((code, out, error), (0, "sync: 5 shared tables, the same in both repositories\n", ""))
        self.assertEqual(TABLES["shared_with_bizdev_cbo"], ["frame", "questions", "signals", "postmortem", "reminders"])

    def test_a_change_made_in_one_place_only_is_named(self):
        changed = json.loads(json.dumps(TABLES))
        changed["questions"]["budget"][1]["en"] = "Do you have someone for the pilot?"
        changed["signals"].append({"id": "new_sign", "letter": "need", "he": "x", "en": "x", "ask_he": "x", "ask_en": "x"})
        del changed["reminders"]
        self.write(changed)
        self.assertEqual(self.sync.differences(TABLES, changed),
                         ["table questions differs in: B2", "table signals differs in: new_sign", "table reminders is not in the other copy"])
        code, out, error = self.run_tool("--check", "--other", self.other)
        self.assertEqual((code, out), (1, ""))
        self.assertIn("table questions differs in: B2", error)

    def test_a_difference_in_the_core_is_a_note_and_not_a_failure(self):
        with open(os.path.join(self.other, "core", "bizdev_core", "rules.py"), "a", encoding="utf-8") as handle:
            handle.write("# changed there\n")
        os.remove(os.path.join(self.other, "core", "bizdev_core", "text.py"))
        self.assertEqual(self.sync.core_drift(self.other), ["rules.py", "text.py"])
        code, out, _ = self.run_tool("--check", "--other", self.other)
        self.assertEqual(code, 0)
        self.assertIn("sync: note, the shared core differs in rules.py\n", out)
        shutil.rmtree(os.path.join(self.other, "core"))
        self.assertEqual(len(self.sync.core_drift(self.other)), 9)

    def test_pull_copies_the_shared_tables_and_nothing_else(self):
        work = tempfile.mkdtemp(prefix="mine-")
        self.addCleanup(shutil.rmtree, work, True)
        mine = os.path.join(work, self.sync.MINE)
        os.makedirs(os.path.dirname(mine))
        shutil.copy(os.path.join(SKILL, "data", "tables.json"), mine)
        changed = json.loads(json.dumps(TABLES))
        changed["reminders"][0]["en"] = "Let the conversation flow."
        changed["signs"] = []
        self.write(changed)
        keep, self.sync.ROOT = self.sync.ROOT, work
        try:
            code, out, _ = self.run_tool("--pull", "--other", self.other)
        finally:
            self.sync.ROOT = keep
        self.assertEqual((code, out), (0, "sync: pulled 5 shared tables, 1 of them changed\n"))
        pulled = read_json(mine)
        self.assertEqual(pulled["reminders"][0]["en"], "Let the conversation flow.")
        self.assertEqual(pulled["signs"], TABLES["signs"])
        self.assertEqual(self.sync.layout(pulled), read_text(mine))

    def test_bad_usage_and_an_unreadable_copy(self):
        for argv in ([], ["--check"], ["--other", self.other], ["--check", "--other"]):
            self.assertEqual(self.run_tool(*argv)[0], 2, argv)
        code, _, error = self.run_tool("--check", "--other", os.path.join(self.other, "nowhere"))
        self.assertEqual(code, 2)
        self.assertIn("cannot read the tables", error)


class ToolsTest(unittest.TestCase):
    def test_accepted_mutants_carry_a_reason(self):
        accepted = read_json(os.path.join(ROOT, "tools", "mutants_accepted.json"))
        for key, reason in accepted.items():
            self.assertRegex(key, r"^\w+\.py::")
            self.assertGreater(len(reason.split()), 5, key)

    def test_the_tools_and_the_engine_import_the_standard_library_only(self):
        allowed = {"argparse", "ast", "concurrent", "contextlib", "copy", "datetime", "decimal", "importlib", "io", "json",
                   "os", "re", "shutil", "string", "subprocess", "sys", "tempfile", "time", "unittest", "xml", "zipfile"}
        own = {"helpers", "bant_engine", "test_bant"}
        for path in files(".py"):
            text = read_text(os.path.join(ROOT, path))
            names = re.findall(r"^\s*(?:import|from) ([a-zA-Z_]+)", text, re.M)
            self.assertEqual(sorted(set(names) - allowed - own), [], path)
        for name in ("build", "guide", "sync", "make_assets"):
            text = read_text(os.path.join(ROOT, "tools", name + ".py"))
            for module in ("socket", "urllib", "http", "requests"):
                self.assertNotRegex(text, r"^\s*(?:import|from) %s\b" % module, name)

    def test_the_guides_are_accounted_for(self):
        guide = load_tool("guide")
        self.assertEqual(len(guide.guides()), 2)
        for folder in guide.guides():
            self.assertEqual(guide.check(folder), [], folder)

    def test_every_string_and_every_table_text_is_in_both_languages(self):
        for key, entry in STRINGS.items():
            self.assertTrue(entry["he"] and entry["en"], key)
            self.assertTrue(HEBREW.search(entry["he"]), key)
            self.assertFalse(HEBREW.search(entry["en"]), key)
        for sign in TABLES["signs"]:
            self.assertTrue(HEBREW.search(sign["he"]) and not HEBREW.search(sign["en"]), sign["id"])


if __name__ == "__main__":
    unittest.main()
