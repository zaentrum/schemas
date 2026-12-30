#!/usr/bin/env python3
"""Prove the schemas of the facts and the check that a change only adds.

The first part holds the schemas to every combination of step, status and
source the services send today, and to messages they must reject. The second
changes a copy of the schemas in a repository of its own and runs the check as
CI does, against the commit before the change.
"""

import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
FACTS = ROOT / "facts" / "v1"


def module(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), TOOLS / f"{name}.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


validate = module("validate-facts")
SCHEMAS, REGISTRY = validate.load(FACTS)


def accepts(name, message):
    return validate.validator(SCHEMAS[name], REGISTRY).is_valid(message)


def example(name):
    return json.loads((FACTS / "examples" / f"{name}.json").read_text())


def without(message, *fields):
    return {k: v for k, v in message.items() if k not in fields}


# (step, status, source) of each item event as sent today; None: left out.
SENT = {
    "discovered": [("tmdb", None, "scan"), ("tmdb", None, "ingest"), ("tmdb", None, "handover"),
                   ("tmdb", None, "retry"), ("tmdb", "retry", "retry")],
    "enriched": [("analyze", "done", None), ("analyze", "not_found", None),
                 ("analyze", "retry", "retry"), ("analyze", "reencode", "reencode")],
    "analyzed": [("transcode", "done", "analyzer"), ("transcode", "package", "package"),
                 ("transcode", "retry", "retry"), ("transcode", "reencode", "reencode")],
    "transcoded": [("package", "done", "transcoder"), ("package", "retry", "retry"),
                   ("takein", "takein", "takein"), ("takein", "retry", "retry")],
    "packaged": [(None, "done", "katalog-manager")],
    "removed": [(None, "removed", "katalog-manager")],
}


class Messages(unittest.TestCase):
    def test_every_item_event_sent_today(self):
        for event, combinations in SENT.items():
            for step, status, source in combinations:
                message = {"eventId": "e", "itemId": "i", "type": "movie", "occurredAt": "2027-01-05T09:30:00Z"}
                for field, value in (("step", step), ("status", status), ("source", source)):
                    if value is not None:
                        message[field] = value
                with self.subTest(event=event, sent=(step, status, source)):
                    self.assertTrue(accepts(f"catalog.item.{event}", message))

    def test_what_a_consumer_passes_over(self):
        for name in SCHEMAS:
            with self.subTest(name=name):
                self.assertTrue(accepts(name, {**example(name), "milestone": True}))

    def test_type_left_out_or_empty(self):
        sent = example("catalog.item.transcoded")
        self.assertTrue(accepts("catalog.item.transcoded", without(sent, "type")))
        self.assertTrue(accepts("catalog.item.transcoded", {**sent, "type": ""}))

    def test_time_with_an_offset(self):
        sent = {**example("catalog.item.analyzed"), "occurredAt": "2027-01-05T09:40:00.123456+00:00"}
        self.assertTrue(accepts("catalog.item.analyzed", sent))

    def test_a_step_that_ended_without_a_run(self):
        sent = example("catalog.step.ended.disc")
        self.assertEqual(sent["attempt"], 0)
        self.assertTrue(accepts("catalog.step.ended", sent))

    def test_a_reason_the_sender_cannot_name(self):
        ended = example("catalog.step.ended")
        for outcome in ("skipped", "failed"):
            with self.subTest(outcome):
                self.assertTrue(accepts("catalog.step.ended", {**ended, "outcome": outcome, "reason": "other"}))
        self.assertFalse(accepts("catalog.step.ended", {**ended, "outcome": "done", "reason": "other"}))

    def test_originals(self):
        name = "catalog.original.settled"
        extra, held, kept = (example(f"{name}.{v}") for v in ("extra", "held", "kept"))
        for case, message in (("an extra's, kept", extra), ("a series, held", held), ("a title's, kept", kept)):
            with self.subTest(case):
                self.assertTrue(accepts(name, message))
        rejected = {
            "kept with no reasons": without(kept, "reasons"),
            "kept with an empty list": {**kept, "reasons": []},
            "an extra's kept with no reasons": without(extra, "reasons"),
            "a title's kept with no sourceId": without(kept, "sourceId"),
            "a title's retired with no sourceId": without(example(name), "sourceId"),
            "title and extra": {**extra, "itemId": "i", "sourceId": "s"},
            "neither title nor extra": without(held, "itemId"),
            "an extra with no parent": without(extra, "parentId"),
        }
        for case, message in rejected.items():
            with self.subTest(case):
                self.assertFalse(accepts(name, message))

    def test_matches(self):
        name = "catalog.item.matched"
        changed, first = example(name), example(f"{name}.first")
        accepted = {
            "changed": changed,
            "the first": first,
            "by an automation": {**changed, "by": "automation"},
        }
        for case, message in accepted.items():
            with self.subTest(case):
                self.assertTrue(accepts(name, message))
        rejected = {
            "no itemId": without(changed, "itemId"),
            "an extra's": {**changed, "extraId": "x"},
            "no outcome": without(first, "outcome"),
            "an outcome of none": {**changed, "outcome": "removed"},
            "no after": without(first, "after"),
            "changed with no before": without(changed, "before"),
            "matched with a before": {**first, "before": {"tmdb": "1"}},
            "no by": without(changed, "by"),
            "by a policy": {**changed, "by": "policy"},
            "an empty after": {**changed, "after": {}},
            "an empty before": {**changed, "before": {}},
            "an id that is no text": {**changed, "after": {"tmdb": 1}},
        }
        for case, message in rejected.items():
            with self.subTest(case):
                self.assertFalse(accepts(name, message))

    def test_wrong_files(self):
        name = "catalog.file.wrong"
        kept, removed, part, episode = (example(name + v) for v in ("", ".removed", ".part", ".episode"))
        for case, message in (("kept", kept), ("removed", removed), ("a part", part), ("an episode", episode)):
            with self.subTest(case):
                self.assertTrue(accepts(name, message))
        numbers = episode["missing"]
        rejected = {
            "no itemId": without(kept, "itemId"),
            "no outcome": without(kept, "outcome"),
            "an outcome of none": {**kept, "outcome": "changed"},
            "no missing": without(kept, "missing"),
            "nothing missing": {**kept, "missing": {}},
            "an id that is no text": {**kept, "missing": {"tmdb": 1}},
            "a season with no episode": {**episode, "missing": without(numbers, "episodeNumber")},
            "an episode with no season": {**episode, "missing": without(numbers, "seasonNumber")},
            "numbers with no id": {**episode, "missing": without(numbers, "tmdb", "tvdb")},
            "a number as text": {**episode, "missing": {**numbers, "seasonNumber": "1"}},
            "no kept": without(removed, "kept"),
            "kept as text": {**kept, "kept": "true"},
            "an empty sourceId": {**kept, "sourceId": ""},
            "no by": without(kept, "by"),
            "by an automation": {**kept, "by": "automation"},
        }
        for case, message in rejected.items():
            with self.subTest(case):
                self.assertFalse(accepts(name, message))

    def test_rejected(self):
        ended = example("catalog.step.ended")
        extra = example("catalog.step.ended.extra")
        cases = {
            "no eventId": ("catalog.item.removed", without(example("catalog.item.removed"), "eventId")),
            "no itemId": ("catalog.item.packaged", without(example("catalog.item.packaged"), "itemId")),
            "a time that is none": ("envelope", {**example("envelope"), "occurredAt": "today"}),
            "no reason": ("catalog.step.ended", without(ended, "reason")),
            "a reason of another outcome": ("catalog.step.ended", {**ended, "reason": "no-match"}),
            "an outcome of none": ("catalog.step.ended", {**ended, "outcome": "retried"}),
            "attempt -1": ("catalog.step.ended", {**ended, "attempt": -1}),
            "neither title nor extra": ("catalog.step.ended", without(ended, "itemId")),
            "title and extra": ("catalog.step.ended", {**extra, "itemId": "i"}),
            "an extra with no parent": ("catalog.step.ended", without(extra, "parentId")),
            "a scan of a title": ("catalog.scan.finished", {**example("catalog.scan.finished"), "itemId": "i"}),
            "a campaign of a title": ("catalog.campaign.changed", {**example("catalog.campaign.changed"), "itemId": "i"}),
            "a point of none": ("catalog.point.asked", {**example("catalog.point.asked"), "point": "after-package"}),
        }
        for case, (name, message) in cases.items():
            with self.subTest(case):
                self.assertFalse(accepts(name, message))


class Additive(unittest.TestCase):
    ENDED = "catalog.step.ended"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        shutil.copytree(ROOT / "facts", self.root / "facts")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.name=test", "-c", "user.email=test@invalid", "-c", "commit.gpgsign=false",
                 "commit", "-qm", "base")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def path(self, name):
        return self.root / "facts" / "v1" / f"{name}.schema.json"

    def change(self, name, edit):
        schema = json.loads(self.path(name).read_text())
        edit(schema)
        self.path(name).write_text(json.dumps(schema, indent=2))

    def check(self, base="HEAD"):
        return subprocess.run(
            [sys.executable, str(TOOLS / "check-facts-additive.py"), base, "--root", str(self.root)],
            capture_output=True, text=True)

    def fails(self, name, edit, says):
        self.change(name, edit)
        run = self.check()
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn(says, run.stdout)

    def passes(self, name, edit):
        self.change(name, edit)
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout)

    def test_nothing_changed(self):
        self.assertEqual(self.check().returncode, 0)

    def test_removed_field(self):
        self.fails(self.ENDED, lambda s: s["properties"].pop("runId"), "properties/runId: removed")

    def test_removed_field_of_a_shared_definition(self):
        self.fails("envelope", lambda s: s["$defs"]["identity"]["properties"].pop("seasonNumber"),
                   "identity/properties/seasonNumber: removed")

    def test_removed_field_called_like_a_note(self):
        self.change(self.ENDED, lambda s: s["properties"].update(title={"type": "string"}))
        self.git("add", "-A")
        self.git("-c", "user.name=test", "-c", "user.email=test@invalid", "-c", "commit.gpgsign=false",
                 "commit", "-qm", "a field called title")
        self.fails(self.ENDED, lambda s: s["properties"].pop("title"), "properties/title: removed")

    def test_narrowed_type(self):
        def two(schema):
            schema["properties"]["left"]["type"] = ["integer", "null"]
        self.change("catalog.campaign.changed", two)
        self.git("add", "-A")
        self.git("-c", "user.name=test", "-c", "user.email=test@invalid", "-c", "commit.gpgsign=false",
                 "commit", "-qm", "two types")
        self.fails("catalog.campaign.changed", lambda s: s["properties"]["left"].update(type="integer"),
                   "left/type: null removed")

    def test_number_narrowed_to_integer(self):
        self.fails("envelope", lambda s: s["properties"]["itemId"].update(type="integer"), "itemId/type")

    def test_new_constraint(self):
        self.fails(self.ENDED, lambda s: s["properties"]["runId"].update(format="uuid"), "runId/format: added")

    def test_new_required_field(self):
        self.fails(self.ENDED, lambda s: s["required"].append("runId"), "required: runId added")

    def test_new_requirement_beside_the_list(self):
        self.fails("catalog.item.enriched", lambda s: s["allOf"].append({"required": ["source"]}), "allOf: changed")

    def test_a_field_of_the_envelope_narrowed_by_a_fact(self):
        self.fails(self.ENDED, lambda s: s["properties"].update(source={"enum": ["katalog-manager"]}),
                   "properties/source: added to a field that is there already")

    def test_a_field_narrowed_in_a_branch(self):
        self.fails(self.ENDED, lambda s: s["allOf"][2]["then"]["properties"].update(runId={"const": "x"}),
                   "properties/runId: added to a field that is there already")

    def test_no_longer_required(self):
        self.fails(self.ENDED, lambda s: s["required"].remove("reason"), "required: reason removed")

    def test_removed_enum_value(self):
        self.fails(self.ENDED, lambda s: s["properties"]["reason"]["enum"].remove("no-key"),
                   'reason/enum: value "no-key" removed')

    def test_removed_enum_value_of_one_outcome(self):
        self.fails(self.ENDED, lambda s: s["allOf"][3]["then"]["properties"]["reason"]["enum"].remove("no-key"),
                   'value "no-key" removed')

    def test_changed_condition(self):
        self.fails(self.ENDED, lambda s: s["allOf"][3]["if"]["properties"]["outcome"].update(const="done"),
                   "if: changed")

    def test_removed_schema(self):
        self.path("catalog.point.asked").unlink()
        run = self.check()
        self.assertEqual(run.returncode, 1)
        self.assertIn("schema removed", run.stdout)

    def test_added_optional_field(self):
        self.passes(self.ENDED, lambda s: s["properties"].update(milestone={"type": "boolean"}))

    def test_envelope_takes_a_name_a_fact_uses(self):
        self.fails("envelope", lambda s: s["properties"].update(reasons={"type": "string"}),
                   "properties/reasons: added to a field that is there already")

    def test_shared_definition_takes_a_name_a_fact_uses(self):
        self.fails("envelope", lambda s: s["$defs"]["identity"]["properties"].update(left={"type": "string"}),
                   "properties/left: added to a field that is there already")

    def test_envelope_takes_a_new_name(self):
        self.passes("envelope", lambda s: s["properties"].update(traceId={"type": "string"}))

    def test_added_annotations(self):
        def annotate(schema):
            schema["properties"]["runId"].update(deprecated=True, readOnly=True, description="other words")
        self.passes(self.ENDED, annotate)

    def test_added_enum_value(self):
        def add(schema):
            schema["properties"]["reason"]["enum"].append("no-space")
            schema["allOf"][4]["then"]["properties"]["reason"]["enum"].append("no-space")
        self.passes(self.ENDED, add)

    def test_added_schema_and_notes(self):
        shutil.copy(self.path("envelope"), self.path("catalog.new.fact"))
        self.passes(self.ENDED, lambda s: s.update(description="other words"))

    def test_base_that_is_not_there(self):
        self.assertEqual(self.check("no-such-ref").returncode, 2)


if __name__ == "__main__":
    unittest.main()
