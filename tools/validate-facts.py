#!/usr/bin/env python3
"""Hold the examples of the facts to their schemas.

usage: validate-facts.py [<folder>]      (default: facts/v1 of this repository)

Every *.schema.json of the folder is checked as JSON Schema 2020-12 with all
$refs resolving from the folder alone. Each schema has examples/<name>.json,
and may have examples/<name>.<variant>.json; every example has a schema.
"""

import json
import pathlib
import sys

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

SUFFIX = ".schema.json"


def load(folder):
    """The folder's schemas by name, and a registry that holds them by $id."""
    schemas = {p.name[: -len(SUFFIX)]: json.loads(p.read_text()) for p in sorted(folder.glob("*" + SUFFIX))}
    registry = Registry().with_resources(
        (s["$id"], Resource.from_contents(s)) for s in schemas.values()
    )
    return schemas, registry


def validator(schema, registry):
    checker = FormatChecker()
    # Without rfc3339-validator a date-time is silently not checked.
    if "date-time" not in checker.checkers:
        sys.exit('install "jsonschema[format-nongpl]": date-time is not checked without it')
    return Draft202012Validator(schema, registry=registry, format_checker=checker)


def schema_of(example, names):
    stem = example.name[: -len(".json")]
    found = [n for n in names if stem == n or stem.startswith(n + ".")]
    return max(found, key=len) if found else None


def main(argv):
    root = pathlib.Path(__file__).resolve().parent.parent
    folder = pathlib.Path(argv[1]) if len(argv) > 1 else root / "facts" / "v1"
    schemas, registry = load(folder)
    if not schemas:
        print(f"FAIL no schemas in {folder}")
        return 1
    bad = 0
    for name, schema in schemas.items():
        Draft202012Validator.check_schema(schema)
        if not (folder / "examples" / f"{name}.json").is_file():
            print(f"FAIL {name}: no examples/{name}.json")
            bad += 1
    for example in sorted((folder / "examples").glob("*.json")):
        name = schema_of(example, schemas)
        if name is None:
            print(f"FAIL {example.name}: no schema of that name")
            bad += 1
            continue
        errors = list(validator(schemas[name], registry).iter_errors(json.loads(example.read_text())))
        for error in errors:
            print(f"FAIL {example.name} at {error.json_path}: {error.message}")
        bad += len(errors)
        if not errors:
            print(f"ok   {example.name}")
    print(f"{len(schemas)} schemas, {bad} failures")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
