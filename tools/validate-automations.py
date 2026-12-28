#!/usr/bin/env python3
"""Hold the form of an automation's definition together.

usage: validate-automations.py [<folder>]   (default: automations/v1 of this repository)

The folder has definition.schema.json, shape.json (the fields of the code),
texts.json (what a reader reads, refuses and finds), signs.json (the signs that
are not seen) and examples/*.yaml.

Checked: the schema is JSON Schema 2020-12; the schema and shape.json name the
same fields, the same ones as needed and the same words, and give each field the
same form and range; every example is read by an ordinary YAML reader and
accepted by the schema; every written text of texts.json is read by it as the
data the text names; every code has a text; signs.json lists ranges.
"""

import json
import pathlib
import re
import sys

import yaml
from jsonschema import Draft202012Validator

# Kept beside the fields of the code: in the code the remarks are comments.
BESIDE = {"notes"}

# What the forms of shape.json are as JSON Schema.
BREAKS = "[\n\r\u000b\u000c\u0085\u2028\u2029]"  # what ends a line for some reader
ALONE = {"type": "string", "pattern": r"^\{[^{}]*\}$"}
SETTING = {"type": "string", "pattern": r"^\{setting\.[A-Za-z0-9_-]+\}$"}
LONGEST_NAME = 200  # of an entry of a map
SCALAR = {"type": ["string", "number", "boolean", "null"]}
VALUES = {"anyOf": [SCALAR, {"type": "array", "items": SCALAR}]}
LANGUAGE = {"type": "string", "pattern": "^[a-z]{2,3}(-[A-Z]{2})?$"}
NAME = {"type": "string", "pattern": "^[a-z0-9]([a-z0-9-]{0,38}[a-z0-9])?$"}
ID = {**NAME, "not": {"enum": ["start", "setting", "run", "item", "index", "results"]}}
NUMBER_OF_FIVE = r"((\*|[0-9]{1,2}(-[0-9]{1,2})?)(/[1-9][0-9]?)?(,(\*|[0-9]{1,2}(-[0-9]{1,2})?)(/[1-9][0-9]?)?)*)"
PATTERNS = {
    "duration": "^[1-9][0-9]{0,5}[smhd]$",
    "time": "^([01][0-9]|2[0-3]):[0-5][0-9]$",
    "schedule": f"^{NUMBER_OF_FIVE}( {NUMBER_OF_FIVE}){{4}}$",
    "command": "^[a-z][a-z0-9-]*( [a-z][a-z0-9-]*){1,3}$",
    "fact": r"^(\*|[a-z][a-z0-9-]*)(\.[a-z0-9-]+)+$",
    "automation": r"^[a-z0-9-]+\.[a-z0-9-]+$",
}
PLAIN = {
    "bool": {"type": "boolean"},
    "number": {"type": "number"},
    "setting": {"type": ["string", "number", "boolean"]},
    "step": {"type": "string"},
    "first": {"type": "string"},
    "value": SCALAR,
    "fixed": VALUES,
    "values": VALUES,
}


def line(most):
    return {"type": "string", "minLength": 1, "maxLength": most, "not": {"pattern": BREAKS}}


def of_form(name, form):
    """The schema of one value of a form; None where the form is unknown."""
    if form.endswith("+setting"):  # written out without a brace, or a parameter
        inner = of_form(name, form[: -len("+setting")])
        return inner and {"anyOf": [{**inner, "pattern": "^[^{]*$"}, SETTING]}
    if form.endswith("+"):
        inner = of_form(name, form[:-1])
        return inner and {"anyOf": [inner, ALONE]}
    kind, *rest = form.split(":")
    if kind == "":
        return ID if name == "id" else NAME
    if kind == "int":
        least, most = int(rest[0]), int(rest[1])
        return {"const": least} if least == most else {"type": "integer", "minimum": least, "maximum": most}
    if kind == "text":
        return line(int(rest[0]))
    if kind == "long":
        return {"type": "string", "minLength": 1, "maxLength": int(rest[0])}
    if kind == "word":
        return {"enum": sorted(rest[0].split("|"))}
    if kind in PATTERNS:  # a duration's longest is not said by the schema
        return {"type": "string", "pattern": PATTERNS[kind]}
    return PLAIN.get(kind)


def of_field(name, how, form):
    """The schema of a field, the types of objects and entries by their names."""
    kind, *rest = how.split(":")
    if kind == "object":
        return {"$ref": f"#/$defs/{rest[0]}"}
    if kind == "list":
        return {"type": "array", "items": {"$ref": f"#/$defs/{rest[0]}"}}
    if kind == "layout":
        return {"type": "object", "additionalProperties": {"$ref": "#/$defs/place"}}
    if kind == "map" and form.startswith("texts:"):
        return {"type": "object", "propertyNames": LANGUAGE, "additionalProperties": line(int(form[6:]))}
    value = of_form(name, form)
    if value is None:
        return None
    if kind == "scalars":
        return {"type": "array", "items": value}
    if kind == "map":
        most = {"maxProperties": int(rest[0])} if rest else {}
        return {"type": "object", "propertyNames": {"maxLength": LONGEST_NAME}, "additionalProperties": value, **most}
    return value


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
        for name, how, form, _, _ in table:
            if name not in props:
                continue
            if form.startswith("word:"):
                words = set(resolve(schema, node["properties"][name]).get("enum", []))
                if words != set(form[5:].split("|")):
                    out.append(f"{typ}.{name}: the words are {sorted(words)} in the schema, {form[5:]} in shape.json")
                continue
            want = of_field(name, how, form)
            if want is None:
                out.append(f"{typ}.{name}: shape.json has the form {how} {form}, which this check doesn't know")
                continue
            has = plain(schema, node["properties"][name], how.split(":")[0] in ("object", "list", "layout"))
            if has != want:
                out.append(f"{typ}.{name}: shape.json has {how} {form}, the schema {json.dumps(has)}")
    types = set(shape) | {"note"}
    for name, node in schema.get("$defs", {}).items():
        if "properties" in node and name not in types:
            out.append(f"$defs/{name} has fields and shape.json has no {name}")
    return out


def plain(schema, node, names_types):
    """A field's schema with what it refers to written in, without descriptions. A
    reference to the type of an object or of an entry stays its name, and how many
    entries a list may have is a reader's to say."""
    if names_types:
        keep = {k: v for k, v in node.items() if k not in ("description", "minItems", "maxItems")}
        if set(keep) == {"$ref"}:  # a definition that is the list or the layout itself
            return keep if "properties" in resolve(schema, node) else plain(schema, resolve(schema, node), True)
        return keep
    node = resolve(schema, node)
    out = {}
    for key, value in node.items():
        if key == "description":
            continue
        if key in ("items", "additionalProperties", "propertyNames"):
            value = plain(schema, value, False)
        elif key == "anyOf":
            value = [plain(schema, v, False) for v in value]
        elif key == "enum" and all(isinstance(v, str) for v in value):
            value = sorted(value)
        out[key] = value
    # A list in a scalar form says nothing of how many it holds.
    if out.get("type") == "array":
        out.pop("minItems", None)
    return out


def signs(listed):
    out = []
    for entry in listed["hidden"]:
        found = re.fullmatch(r"([0-9A-F]{4,6})(?:-([0-9A-F]{4,6}))?", entry)
        if not found or int(found[1], 16) > int(found[2] or found[1], 16):
            out.append(f"signs.json: {entry} is no range")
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
    # The fault too-large is a source of more than 256 KiB: no text here holds one.
    unshown = {"fault": {"too-large"}}
    for group, seen in used.items():
        for code in sorted(set(codes[group]) - seen - unshown.get(group, set())):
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
    out += signs(json.loads((folder / "signs.json").read_text()))
    for line in out:
        print("FAIL " + line)
    print(f"{folder.name}: {len(shape)} types, {len(cases['read'])} read, {len(cases['refused'])} refused, "
          f"{len(cases['problems'])} with problems, {len(out)} faults")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
