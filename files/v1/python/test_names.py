"""Every example of ../names.json, against names.py. Standard library alone."""

import json
import os
import tempfile
import unittest
from pathlib import Path

import names

EXAMPLES = (Path(__file__).parent.parent / "names.json").read_text(encoding="utf-8")


def cases(disk: str = "{disk}") -> list[dict]:
    return json.loads(EXAMPLES.replace("{disk}", disk))["cases"]


def table(of):
    if isinstance(of, str):
        return names.parse_table(of)
    return names.default_table() if of is None else names.new_table(of)


def build(disk: list[dict]) -> None:
    for entry in disk:
        at = Path(entry.get("dir") or entry.get("file") or entry["link"])
        if "dir" in entry:
            at.mkdir(parents=True, exist_ok=True)
            continue
        at.parent.mkdir(parents=True, exist_ok=True)
        if "file" in entry:
            at.write_text(entry.get("text", ""), encoding="utf-8")
        else:
            os.symlink(entry["to"], at)


def mark(storages):
    """The examples' own reading of a mark; a service brings its own."""
    if storages is None:
        return None

    def read(volume: str, place: str) -> str | None:
        if volume not in storages:
            return None
        try:
            said = json.loads(Path(place, ".storage.json").read_bytes())["storage"]
        except (OSError, ValueError, KeyError) as e:
            return str(e)
        return None if said == storages[volume] else f"the mark is of storage {said!r}"

    return read


def run(case: dict, disk: str) -> dict:
    op, value = case["op"], case.get("value")
    if "valueHex" in case:  # as Python reads a file's name
        value = bytes.fromhex(case["valueHex"]).decode("utf-8", "surrogateescape")
    if op == "table":
        try:
            return {"places": dict(table(case["table"]).places)}
        except ValueError:
            return {"refused": True}
    try:
        if op == "kind":
            return {"is": "name" if names.is_name(value) else "path"}
        of = table(case["table"])
        if op == "path":
            return {"path": of.path(value)}
        if op == "name":
            return {"name": of.name(value)}
        if op != "check":
            raise AssertionError(f"no such op: {op!r}")
        if case["table"] is None:  # the default table's two places, below the disk
            of = names.Table({names.MEDIA: disk + of.places[names.MEDIA]}, disk + of.others)
        build(case["disk"])
        return {"path": of.check(value, case.get("roots"), mark(case.get("storages")))}
    except names.NameFault as fault:
        volume = {"volume": fault.volume} if fault.volume else {}
        return {"answer": fault.answer} | volume


class Examples(unittest.TestCase):
    def test_examples(self):
        every = cases()
        self.assertTrue(every, "no examples")
        for i, case in enumerate(every):
            with self.subTest(case["case"]), tempfile.TemporaryDirectory() as folder:
                disk = os.path.realpath(folder)
                case = cases(disk)[i]
                self.assertEqual(run(case, disk), case["expect"])


if __name__ == "__main__":
    unittest.main()
