#!/usr/bin/env python3
"""Fail a change to the form of an automation's definition that does more than add.

usage: check-automations-additive.py <base-ref> [--root <repository>]

The schema is held by check-facts-additive.py --folder automations. This holds
the rest of the form, automations/*/shape.json, texts.json and signs.json,
against <base-ref>.

shape.json: no type and no field goes, fields keep their order, how a field is
written and what form its value has stay as they are, a list of words may only
grow. A field may be taken by more kinds and needed by fewer, never the other
way round; a new kind may need what it needs. A new field is not needed by a
kind that was there already.

texts.json: no text goes, none is changed or shortened, no code goes and no
problem becomes a hint. Every text that was read is still read, written the same
and read as the same data. A text that was refused is still refused, at the same
line with the same code, or comes to be read, as a new field is added by. A text
with problems keeps every one of them, at the same place with the same code, and
one that had none has none.

signs.json: the signs that are not seen are the same ones: none is seen again,
and a new one is reported, for what was read may be refused with it.
"""

import argparse
import json
import pathlib
import subprocess
import sys

HOW, FORM, TAKES, NEEDS = 1, 2, 3, 4


def kinds(fields):
    """The words of the field kind, empty where the type has none."""
    for field in fields:
        if field[0] == "kind" and field[FORM].startswith("word:"):
            return set(field[FORM][5:].split("|"))
    return set()


def compare_shape(old, new, path, out):
    for typ, fields in old.items():
        if typ not in new:
            out.append(f"{path}: type {typ} removed")
            continue
        there = {f[0]: f for f in new[typ]}
        had = kinds(fields)
        added = kinds(new[typ]) - had  # a new kind may need what it needs
        order = [f[0] for f in new[typ] if f[0] in {g[0] for g in fields}]
        kept = [f[0] for f in fields if f[0] in there]
        if order != kept:
            out.append(f"{path}: {typ}: the order of the fields changed")
        for field in fields:
            name = field[0]
            at = f"{path}: {typ}.{name}"
            if name not in there:
                out.append(f"{at}: removed")
                continue
            now = there[name]
            if now[HOW] != field[HOW]:
                out.append(f"{at}: written another way")
            was, form = field[FORM], now[FORM]
            if was.startswith("word:") and form.startswith("word:"):
                gone = set(was[5:].split("|")) - set(form[5:].split("|"))
                for word in sorted(gone):
                    out.append(f"{at}: word {word} removed")
            elif was != form:
                out.append(f"{at}: form changed from {was} to {form}")
            if now[TAKES] and (not field[TAKES] or set(field[TAKES].split()) - set(now[TAKES].split())):
                out.append(f"{at}: taken by fewer kinds")
            needed, needs = set(field[NEEDS].split()), set(now[NEEDS].split())
            if field[NEEDS] != "*" and needs - needed - added:
                out.append(f"{at}: needed where it was not")
        old_names = {f[0] for f in fields}
        for field in new[typ]:
            if field[0] in old_names or not field[NEEDS]:
                continue
            if field[NEEDS] == "*" or set(field[NEEDS].split()) & had:
                out.append(f"{path}: {typ}.{field[0]}: a new field that is needed")


def changed(old, new, fields):
    """The fields that are not what they were."""
    return [f for f in fields if json.dumps(new.get(f), sort_keys=True) != json.dumps(old.get(f), sort_keys=True)]


def compare_texts(old, new, path, out):
    codes, now_codes = old.get("codes", {}), new.get("codes", {})
    for group, listed in codes.items():
        for code in sorted(set(listed) - set(now_codes.get(group, []))):
            out.append(f"{path}: code {code} removed")
    for code in sorted(set(now_codes.get("hint", [])) - set(codes.get("hint", []))):
        if code in codes.get("problem", []):
            out.append(f"{path}: the problem {code} is now a hint")
    named = {group: {t["name"]: t for t in new.get(group, [])} for group in ("read", "refused", "problems")}
    read = {t["typed"] for t in new.get("read", [])}
    for group, gone, fields in (("read", "read", ("typed", "written", "as")),
                                ("refused", "refused", ("typed", "line", "code")),
                                ("problems", "checked", ("typed",))):
        for text in old.get(group, []):
            now = named[group].get(text["name"])
            if now is None:
                if group != "refused" or text["typed"] not in read:  # a refused text may come to be read
                    out.append(f"{path}: no longer {gone}: {text['name']}")
                continue
            for field in changed(text, now, fields):
                out.append(f"{path}: {field} changed: {text['name']}")
            if group != "problems":
                continue
            if not text["problems"] and now["problems"]:
                out.append(f"{path}: a text without problems has some: {text['name']}")
            elif text["problems"] and not now["problems"]:
                out.append(f"{path}: a text with problems has none: {text['name']}")
            else:
                for problem in text["problems"]:
                    if problem not in now["problems"]:
                        out.append(f"{path}: a problem is gone: {text['name']}: {problem}")


def signs(listed):
    out = set()
    for entry in listed["hidden"]:
        first, _, last = entry.partition("-")
        out.update(range(int(first, 16), int(last or first, 16) + 1))
    return out


def compare_signs(old, new, path, out):
    for sign in sorted(signs(old) - signs(new)):
        out.append(f"{path}: U+{sign:04X} is no longer a sign that is not seen")
    for sign in sorted(signs(new) - signs(old)):
        out.append(f"{path}: U+{sign:04X} is newly a sign that is not seen")


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("base", help="the git ref the change is measured against")
    parser.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    args = parser.parse_args(argv)
    root = pathlib.Path(args.root)
    try:
        commit = git(root, "rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").strip()
        listed = git(root, "ls-tree", "-r", "-z", "--name-only", commit, "--", "automations").split("\0")
    except subprocess.CalledProcessError as e:
        print(f"FAIL cannot read {args.base}: {e.stderr.strip()}")
        return 2
    held = {"shape.json": compare_shape, "texts.json": compare_texts, "signs.json": compare_signs}
    before = sorted(p for p in listed if p.rsplit("/", 1)[-1] in held)
    out = []
    for path in before:
        now = root / path
        if not now.is_file():
            out.append(f"{path}: removed")
            continue
        old = json.loads(git(root, "show", f"{commit}:{path}"))
        held[path.rsplit("/", 1)[-1]](old, json.loads(now.read_text()), path, out)
    for line in out:
        print("FAIL " + line)
    print(f"{len(before)} files at {args.base}, {len(out)} changes that are no addition")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
