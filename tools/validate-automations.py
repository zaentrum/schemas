#!/usr/bin/env python3
"""Hold the form of an automation's definition together.

usage: validate-automations.py [<folder>]   (default: automations/v1 of this repository)

The folder has definition.schema.json, shape.json (the fields of the code),
texts.json (what a reader reads, refuses and finds) and examples/*.yaml.

Checked: the schema is JSON Schema 2020-12; the schema and shape.json name the
same fields, the same ones as needed and the same words; every example is read
by an ordinary YAML reader and accepted by the schema; every written text of
texts.json is read by it as the data the text names; every code has a text.
"""

import json
import pathlib
import sys

import yaml
from jsonschema import Draft202012Validator

# Kept beside the fields of the code: in the code the remarks are comments.
BESIDE = {"notes"}


def load(folder):
    return (json.loads((folder / name).read_text()) for name in ("definition.schema.json", "shape.json", "texts.json"))


def resolve(schema, node):
    while "$ref" in node:
        node = schema["$defs"][node["$ref"].rsplit("/", 1)[1]]
    return node


def fields(schema, shape):
    """Where the schema and shape.json differ."""
    out = []
    for typ, table in shape.items():
        node = schema if typ == "flow" else schema.get("$defs", {}).get(typ)
        if node is None:
            out.append(f"shape.json has {typ}, the schema has no $defs/{typ}")
            continue
        names = {f[0] for f in table}
        props = set(node.get("properties", {})) - (BESIDE if typ == "flow" else set())
        for name in sorted(names - props):
            out.append(f"{typ}.{name}: in shape.json, not in the schema")
        for name in sorted(props - names):
            out.append(f"{typ}.{name}: in the schema, not in shape.json")
        needed = {f[0] for f in table if f[4] == "*"}
        required = set(node.get("required", []))
        if needed != required:
            out.append(f"{typ}: shape.json needs {sorted(needed)} of every one, the schema {sorted(required)}")
        for name, _, form, _, _ in table:
            if name not in props or not form.startswith("word:"):
                continue
            words = set(resolve(schema, node["properties"][name]).get("enum", []))
            if words != set(form[5:].split("|")):
                out.append(f"{typ}.{name}: the words are {sorted(words)} in the schema, {form[5:]} in shape.json")
    types = set(shape) | {"note"}
    for name, node in schema.get("$defs", {}).items():
        if "properties" in node and name not in types:
            out.append(f"$defs/{name} has fields and shape.json has no {name}")
    return out


def data(text):
    """A written text as an ordinary YAML reader reads it, without the remarks."""
    return yaml.safe_load(text)


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def texts(cases):
    out = []
    codes = cases["codes"]
    for code in sorted(set(codes["hint"]) - set(codes["problem"])):
        out.append(f"{code}: a hint that is no problem")
    used = {
        "fault": {c["code"] for c in cases["refused"]},
        "problem": {p[2] for c in cases["problems"] for p in c["problems"]},
    }
    for group, seen in used.items():
        for code in sorted(set(codes[group]) - seen):
            out.append(f"{group} {code}: no text has it")
        for code in sorted(seen - set(codes[group])):
            out.append(f"{group} {code}: not among the codes")
    for case in cases["read"]:
        want = {k: v for k, v in case["as"].items() if k not in BESIDE}
        if not same(data(case["written"]), want):
            out.append(f"read, {case['name']}: a YAML reader reads the written text as {data(case['written'])}")
    for group in ("read", "refused", "problems"):
        names = [c["name"] for c in cases[group]]
        for name in sorted({n for n in names if names.count(n) > 1}):
            out.append(f"{group}: two texts are called {name}")
    return out


def examples(folder, schema):
    out = []
    checker = Draft202012Validator(schema)
    found = sorted((folder / "examples").glob("*.yaml"))
    if not found:
        out.append("no example")
    for path in found:
        definition = data(path.read_text())
        for error in checker.iter_errors(definition):
            out.append(f"{path.name}: {error.json_path}: {error.message[:200]}")
    return out


def main(argv):
    root = pathlib.Path(__file__).resolve().parent.parent
    folder = pathlib.Path(argv[1]) if len(argv) > 1 else root / "automations" / "v1"
    schema, shape, cases = load(folder)
    Draft202012Validator.check_schema(schema)
    out = fields(schema, shape) + texts(cases) + examples(folder, schema)
    for line in out:
        print("FAIL " + line)
    print(f"{folder.name}: {len(shape)} types, {len(cases['read'])} read, {len(cases['refused'])} refused, "
          f"{len(cases['problems'])} with problems, {len(out)} faults")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
