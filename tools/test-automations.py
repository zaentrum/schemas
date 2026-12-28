#!/usr/bin/env python3
"""Prove the form of an automation's definition and its checks.

The first part holds the schema to definitions it must accept and reject, the
second breaks a copy of the folder and runs validate-automations.py, the third
changes a copy in a repository of its own and runs the two checks that a change
only adds, as CI does.
"""

import copy
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

from jsonschema import Draft202012Validator

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
FOLDER = ROOT / "automations" / "v1"


def module(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), TOOLS / f"{name}.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


validate = module("validate-automations")
SCHEMA, SHAPE, TEXTS = validate.load(FOLDER)
NIGHTLY = validate.data((FOLDER / "examples" / "nightly.yaml").read_text())


def accepts(definition):
    return Draft202012Validator(SCHEMA).is_valid(definition)


def nightly(edit):
    changed = copy.deepcopy(NIGHTLY)
    edit(changed)
    return changed


class Definitions(unittest.TestCase):
    def test_the_examples(self):
        for path in sorted((FOLDER / "examples").glob("*.yaml")):
            with self.subTest(path.name):
                self.assertTrue(accepts(validate.data(path.read_text())))

    def test_remarks_beside_the_fields(self):
        self.assertTrue(accepts(nightly(lambda d: d.update(notes={"flow": {"above": ["x"]}, "title": {"beside": ""}}))))

    def test_a_value_in_braces_where_a_form_is_named(self):
        self.assertTrue(accepts(nightly(lambda d: d["steps"][0].update(limit="{setting.longest}"))))

    def test_rejected(self):
        step = lambda d: d["steps"][0]
        cases = {
            "another number of the form": lambda d: d.update(flow=2),
            "a field the form doesn't have": lambda d: d.update(owner="me"),
            "a field of a step the form doesn't have": lambda d: step(d).update(owner="me"),
            "no title": lambda d: d.pop("title"),
            "no start": lambda d: d.update(starts=[]),
            "a title of two lines": lambda d: d.update(title="a\nb"),
            "a title of 41 characters": lambda d: d.update(title="x" * 41),
            "a title that is a number": lambda d: d.update(title=1),
            "a step called item": lambda d: step(d).update(id="item"),
            "an id with a capital": lambda d: step(d).update(id="Look"),
            "a kind there is none of": lambda d: step(d).update(kind="loop"),
            "a command of one word": lambda d: step(d).update(command="storage"),
            "a limit that is no duration": lambda d: step(d).update(limit="5 min"),
            "a schedule of four fields": lambda d: d["starts"][0].update(cron="0 3 * *"),
            "a retry without times": lambda d: step(d).update(retry={"wait": "1m"}),
            "a place of three numbers": lambda d: d["layout"].update(nightly=[1, 2, 3]),
            "a remark of two lines": lambda d: d.update(notes={"flow": {"above": ["a\nb"]}}),
            "a name of an input of 201 characters": lambda d: step(d).update({"with": {"k" * 201: 1}}),
            "an adapter a step names": lambda d: step(d).update(adapter="{a.name}"),
            "an adapter with a value in its text": lambda d: step(d).update(adapter="x-{setting.name}"),
        }
        for case, edit in cases.items():
            with self.subTest(case):
                self.assertFalse(accepts(nightly(edit)))


class Folder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name) / "v1"
        shutil.copytree(FOLDER, self.folder)

    def edit(self, name, change):
        path = self.folder / name
        value = json.loads(path.read_text())
        change(value)
        path.write_text(json.dumps(value))

    def check(self):
        return subprocess.run([sys.executable, str(TOOLS / "validate-automations.py"), str(self.folder)],
                              capture_output=True, text=True)

    def fails(self, says):
        run = self.check()
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn(says, run.stdout)

    def test_as_it_is(self):
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_a_field_the_schema_lacks(self):
        self.edit("shape.json", lambda s: s["step"].append(["pause", "scalar", "bool", "wait", ""]))
        self.fails("step.pause: in shape.json, not in the schema")

    def test_a_field_the_table_lacks(self):
        self.edit("definition.schema.json", lambda s: s["$defs"]["step"]["properties"].update(pause={}))
        self.fails("step.pause: in the schema, not in shape.json")

    def test_a_word_the_schema_lacks(self):
        self.edit("definition.schema.json", lambda s: s["$defs"]["step"]["properties"]["kind"]["enum"].remove("end"))
        self.fails("step.kind: the words are")

    def test_needed_in_one_and_not_the_other(self):
        self.edit("definition.schema.json", lambda s: s["required"].remove("title"))
        self.fails("flow: shape.json needs")

    def test_a_range_the_schema_has_otherwise(self):
        self.edit("definition.schema.json",
                  lambda s: s["$defs"]["retry"]["properties"]["times"].update(maximum=11))
        self.fails("retry.times: shape.json has scalar int:1:10")

    def test_a_length_the_schema_has_otherwise(self):
        self.edit("definition.schema.json", lambda s: s["$defs"]["text60"].update(maxLength=61))
        self.fails("start.title: shape.json has scalar text:60")

    def test_a_form_the_schema_has_otherwise(self):
        self.edit("definition.schema.json",
                  lambda s: s["$defs"]["step"]["properties"]["limit"].update({"$ref": "#/$defs/time-or-value"}))
        self.fails("step.limit: shape.json has scalar duration:30d:model:60s+")

    def test_a_pattern_the_schema_has_otherwise(self):
        self.edit("definition.schema.json", lambda s: s["$defs"]["command"].update(pattern="."))
        self.fails("step.command: shape.json has scalar command")

    def test_the_items_of_a_list_otherwise(self):
        self.edit("definition.schema.json",
                  lambda s: s["$defs"]["step"]["properties"]["steps"]["items"].update({"$ref": "#/$defs/case"}))
        self.fails("step.steps: shape.json has list:step:id:id")

    def test_a_sign_range_the_wrong_way_round(self):
        self.edit("signs.json", lambda s: s["hidden"].append("2069-2066"))
        self.fails("2069-2066 is no range")

    def test_a_code_without_a_text(self):
        self.edit("texts.json", lambda t: t["codes"]["fault"].append("bom"))
        self.fails("fault bom: no text has it")

    def test_a_written_text_that_reads_otherwise(self):
        self.edit("texts.json", lambda t: t["read"][0]["as"].update(title="other"))
        self.fails("a YAML reader reads the written text as")


class Additive(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        shutil.copytree(ROOT / "automations", self.root / "automations")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.name=test", "-c", "user.email=test@invalid", "-c", "commit.gpgsign=false",
                 "commit", "-qm", "base")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def change(self, name, edit):
        path = self.root / "automations" / "v1" / name
        value = json.loads(path.read_text())
        edit(value)
        path.write_text(json.dumps(value))

    def run_check(self, script, *args):
        return subprocess.run([sys.executable, str(TOOLS / script), "HEAD", "--root", str(self.root), *args],
                              capture_output=True, text=True)

    def check(self):
        schema = self.run_check("check-facts-additive.py", "--folder", "automations")
        rest = self.run_check("check-automations-additive.py")
        return schema.returncode or rest.returncode, schema.stdout + rest.stdout

    def fails(self, name, edit, says):
        self.change(name, edit)
        code, said = self.check()
        self.assertEqual(code, 1, said)
        self.assertIn(says, said)

    def passes(self, name, edit):
        self.change(name, edit)
        code, said = self.check()
        self.assertEqual(code, 0, said)

    def test_nothing_changed(self):
        code, said = self.check()
        self.assertEqual(code, 0, said)
        self.assertIn("1 schemas at HEAD", said)
        self.assertIn("3 files at HEAD", said)

    def test_a_field_removed_from_the_schema(self):
        self.fails("definition.schema.json", lambda s: s["$defs"]["step"]["properties"].pop("title"),
                   "title: removed")

    def test_a_range_narrowed_in_the_schema(self):
        self.fails("definition.schema.json",
                   lambda s: s["$defs"]["retry"]["properties"]["times"].update(maximum=3), "maximum: changed")

    def test_a_field_added_to_both(self):
        self.change("definition.schema.json",
                    lambda s: s["$defs"]["step"]["properties"].update(pause={"type": "boolean"}))
        self.passes("shape.json", lambda s: s["step"].append(["pause", "scalar", "bool", "wait", ""]))

    def test_a_new_kind(self):
        def add(shape):
            field = shape["step"][1]
            field[2] += "|notify"
        self.change("definition.schema.json",
                    lambda s: s["$defs"]["step"]["properties"]["kind"]["enum"].append("notify"))
        self.passes("shape.json", add)

    def test_a_field_removed(self):
        self.fails("shape.json", lambda s: s["step"].pop(2), "step.title: removed")

    def test_a_field_moved(self):
        self.fails("shape.json", lambda s: s["step"].insert(2, s["step"].pop(3)), "the order of the fields changed")

    def test_a_form_narrowed(self):
        self.fails("shape.json", lambda s: s["retry"][0].__setitem__(2, "int:1:3"), "form changed")

    def test_a_word_removed(self):
        self.fails("shape.json", lambda s: s["step"][1].__setitem__(2, "word:action|end"), "word choose removed")

    def test_taken_by_fewer(self):
        self.fails("shape.json", lambda s: s["step"][2].__setitem__(3, "action"), "taken by fewer kinds")

    def test_needed_where_it_was_not(self):
        self.fails("shape.json", lambda s: s["step"][2].__setitem__(4, "action"), "needed where it was not")

    def test_a_new_field_that_is_needed(self):
        self.fails("shape.json", lambda s: s["step"].append(["pause", "scalar", "bool", "wait", "wait"]),
                   "a new field that is needed")

    def test_a_text_no_longer_read(self):
        self.fails("texts.json", lambda t: t["read"].pop(0), "no longer read")

    def test_a_text_written_another_way(self):
        self.fails("texts.json", lambda t: t["read"][0].update(written="flow: 1\n"), "written changed")

    def test_a_code_removed(self):
        self.fails("texts.json", lambda t: t["codes"]["problem"].remove("secret"), "code secret removed")

    def test_a_refused_text_comes_to_be_read(self):
        def read(t):
            text = t["refused"].pop(0)
            t["read"].append({"name": text["name"], "typed": text["typed"], "written": "", "as": {}})
        self.passes("texts.json", read)

    def test_a_refused_text_removed(self):
        self.fails("texts.json", lambda t: t["refused"].pop(0), "no longer refused")

    def test_a_text_with_problems_removed(self):
        self.fails("texts.json", lambda t: t["problems"].pop(0), "no longer checked")

    def test_a_clean_text_that_gains_a_problem(self):
        def gain(t):
            clean = next(c for c in t["problems"] if not c["problems"])
            clean["problems"].append([1, "title", "form"])
        self.fails("texts.json", gain, "a text without problems has some")

    def test_problems_emptied(self):
        self.fails("texts.json", lambda t: t["problems"][0].update(problems=[]), "a text with problems has none")

    def test_a_new_kind_that_needs_a_field_that_is_there(self):
        def add(shape):
            shape["step"][1][2] += "|notify"
            shape["step"][3][3] += " notify"
            shape["step"][3][4] += " notify"
        self.change("definition.schema.json",
                    lambda s: s["$defs"]["step"]["properties"]["kind"]["enum"].append("notify"))
        self.passes("shape.json", add)

    def test_a_sign_that_is_seen_again(self):
        self.fails("signs.json", lambda s: s["hidden"].remove("061C"), "U+061C is no longer")

    def test_a_sign_more(self):
        self.fails("signs.json", lambda s: s["hidden"].append("FE00"), "U+FE00 is newly")

    def test_a_problem_with_another_code(self):
        def another(t):
            case = next(c for c in t["problems"] if len(c["problems"]) > 1)
            case["problems"][0][2] = "too-large"
        self.fails("texts.json", another, "a problem is gone")

    def test_a_problem_that_becomes_a_hint(self):
        self.fails("texts.json", lambda t: t["codes"]["hint"].append("secret"), "the problem secret is now a hint")

    def test_a_text_shortened(self):
        def shorten(t):
            t["problems"][0]["typed"] = t["problems"][0]["typed"].rsplit("\n", 3)[0] + "\n"
        self.fails("texts.json", shorten, "typed changed")

    def test_a_refused_text_with_another_code(self):
        self.fails("texts.json", lambda t: t["refused"][0].update(code="text"), "code changed")


if __name__ == "__main__":
    unittest.main()
