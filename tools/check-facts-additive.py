#!/usr/bin/env python3
"""Fail a change to the schemas of the facts that does more than add.

usage: check-facts-additive.py <base-ref> [--root <repository>] [--folder <folder>]

Compares every <folder>/**/*.schema.json of the working tree with the one at
<base-ref>; the folder is facts where none is named, and automations for the
form of an automation's definition. Allowed: a new schema, a new property, a new $defs entry, a new
value of an enum, and any change to the annotations: title, description,
$comment, examples, deprecated, readOnly and writeOnly. A new property of the
envelope may not take a name that another schema of its folder uses.
Everything else fails: among it a removed schema, property or $defs entry, a
changed type, a changed list of required fields, a removed enum value, and a
keyword added, removed or changed.

It reads schemas only. It cannot see what a service sends.
"""

import argparse
import json
import pathlib
import subprocess
import sys

NOTES = {"title", "description", "$comment", "examples", "deprecated", "readOnly", "writeOnly"}
NAMED = {"properties", "$defs"}  # name -> schema, where a name may be new


def bare(node, named=False):
    """node without its notes. A name under properties is no note."""
    if isinstance(node, dict):
        return {k: bare(v, k in NAMED) for k, v in node.items() if named or k not in NOTES}
    if isinstance(node, list):
        return [bare(v) for v in node]
    return node


def key(value):
    return json.dumps(value, sort_keys=True)


def compare(old, new, path, out, branch=False, shared=frozenset()):
    """Append to out what new does to the schema old beyond adding.

    A new property name narrows where the field is already there: in a branch
    (allOf, then), and for a name in shared, which a $ref brings in. There it
    is no addition."""
    if not isinstance(old, dict) or not isinstance(new, dict):
        if key(bare(old)) != key(bare(new)):
            out.append(f"{path}: changed")
        return
    for word in sorted((old.keys() | new.keys()) - NOTES):
        at = f"{path}/{word}"
        if word in NAMED:
            was, now = old.get(word, {}), new.get(word, {})
            for name in sorted(was):
                if name in now:
                    # A $defs entry is a part of its schema: the shared names hold there too.
                    compare(was[name], now[name], f"{at}/{name}", out,
                            shared=shared if word == "$defs" else frozenset())
                else:
                    out.append(f"{at}/{name}: removed")
            if word == "properties":
                for name in sorted(now.keys() - was.keys()):
                    if branch or name in shared:
                        out.append(f"{at}/{name}: added to a field that is there already")
            continue
        if word not in new:
            out.append(f"{at}: removed")
        elif word not in old:
            what = ", ".join(map(str, new[word])) if word == "required" else ""
            out.append(f"{at}: added" + (f" ({what})" if what else ""))
        elif word == "enum":
            gone = {key(v) for v in old[word]} - {key(v) for v in new[word]}
            for value in sorted(gone):
                out.append(f"{at}: value {value} removed")
        elif word in ("required", "type"):
            was, now = ({v} if isinstance(v, str) else set(v) for v in (old[word], new[word]))
            for value in sorted(was - now):
                out.append(f"{at}: {value} removed")
            for value in sorted(now - was):
                out.append(f"{at}: {value} added")
        elif word == "then":
            compare(old[word], new[word], at, out, branch=True)
        elif word in ("items", "additionalProperties"):
            compare(old[word], new[word], at, out)
        elif word == "allOf" and len(old[word]) == len(new[word]):
            for i, (was, now) in enumerate(zip(old[word], new[word])):
                compare(was, now, f"{at}/{i}", out, branch=True)
        elif key(bare(old[word])) != key(bare(new[word])):
            out.append(f"{at}: changed")


def names(node):
    """The property names a schema declares, its branches and $defs included."""
    found = set()
    if isinstance(node, dict):
        for word, value in node.items():
            if word == "properties":
                found |= set(value)
            elif word not in NOTES:
                found |= names(value)
    elif isinstance(node, list):
        for value in node:
            found |= names(value)
    return found


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("base", help="the git ref the change is measured against")
    parser.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    parser.add_argument("--folder", default="facts", help="the folder of schemas that only add")
    args = parser.parse_args(argv)
    root = pathlib.Path(args.root)
    try:
        commit = git(root, "rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").strip()
        listed = git(root, "ls-tree", "-r", "-z", "--name-only", commit, "--", args.folder).split("\0")
    except subprocess.CalledProcessError as e:
        print(f"FAIL cannot read {args.base}: {e.stderr.strip()}")
        return 2
    before = sorted(p for p in listed if p.endswith(".schema.json"))
    was = {path: json.loads(git(root, "show", f"{commit}:{path}")) for path in before}
    # The fields every message of a version has from its envelope.
    envelopes = {}
    for path, schema in was.items():
        if path.endswith("/envelope.schema.json"):
            envelopes[path.rsplit("/", 1)[0]] = names(schema)
    # The names the other schemas of a folder use: the envelope may not take one.
    used = {}
    for path, schema in was.items():
        folder, name = path.rsplit("/", 1)
        if name != "envelope.schema.json":
            used.setdefault(folder, set()).update(names(schema))
    out = []
    for path in before:
        now = root / path
        if not now.is_file():
            out.append(f"{path}: schema removed")
            continue
        folder, name = path.rsplit("/", 1)
        shared = (used if name == "envelope.schema.json" else envelopes).get(folder, set())
        compare(was[path], json.loads(now.read_text()), path + "#", out, shared=shared)
    for line in out:
        print("FAIL " + line)
    print(f"{len(before)} schemas at {args.base}, {len(out)} changes that are no addition")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
