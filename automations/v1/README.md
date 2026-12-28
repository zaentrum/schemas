# The code of an automation's definition, `flow: 1`

What a reader, a writer and a check of the code have to do, so that two of them agree. The
fields are in [`shape.json`](./shape.json), the signs that are not seen in
[`signs.json`](./signs.json), and [`texts.json`](./texts.json) holds texts with what has to come
of each. What the flow means is the
[specification's](https://github.com/zaentrum/zaentrum/blob/main/spec/portal/operations.md#automations).

## The table: shape.json

One entry for each type: `flow` (the whole definition), `runs`, `parameter`, `take`, `start`,
`step`, `case`, `branch`, `field` (a part of a model's answer), `retry`, `progress`. Each is a
list of fields, **in the order they are written**, as `[name, how, form, taken by, needed by]`.

*Taken by* and *needed by* are kinds, separated by spaces. An empty *taken by* is every kind, an
empty *needed by* none, `*` every one.

**how** a field stands in the code:

| how | Is |
|---|---|
| `scalar` | one value on the field's line, or a text of several lines below it |
| `scalars` | a list of values |
| `object:<type>` | the fields of that type, below |
| `list:<type>:<name>:<rule>` | a list of entries of that type, each beginning with its field `<name>`. The rule of the name: `id`, a name once among all starts and steps and no reserved word; `key`, a name once in its list; empty, any text once in its list |
| `map`, `map:<most>` | names with a value or a list of values each; `<most>` names at most |
| `layout` | names with two or four whole numbers each |

**form** is what a value has to be. A value of another form is a problem, not a fault: the text
is read all the same. The code of each problem stands in brackets.

| form | The value |
|---|---|
| empty | nothing is checked: the reader has held a name |
| `text:<n>` | a text, not empty, without a line break, which is U+000A, U+000B, U+000C, U+000D, U+0085, U+2028 or U+2029 (`form`); `<n>` code points at most (`range`) |
| `text:<n>:<kind>` | as `text:<n>`; in a step of `<kind>` the text is also checked as a `value`. An `answer`'s `reason` |
| `<form>+setting` | the form, for a text without `{`. Else one parameter alone, `{setting.<name>}`, which is checked as a value; a text that names another value: `fixed`; any other with a brace: `form`. An `adapter`: where data leaves the platform is written out or set by an admin |
| `long:<n>` | a text, not empty (`form`); `<n>` bytes of UTF-8 at most (`range`); no sign of `signs.json` (`hidden-sign`) |
| `word:a\|b` | one of these texts (`form`) |
| `bool`, `number` | `true` or `false`; a number (`form`) |
| `int:<least>:<most>` | a whole number (`form`) in these bounds (`range`) |
| `duration` | `^[1-9][0-9]{0,5}[smhd]$` (`form`) |
| `duration:<longest>:<kind>:<its longest>` | a duration (`form`), `<longest>` at most, and for a step of `<kind>` `<its longest>` (`range`) |
| `time` | `^([01][0-9]\|2[0-3]):[0-5][0-9]$` (`form`) |
| `schedule` | five parts with one space between: minute 0–59, hour 0–23, day 1–31, month 1–12, day of the week 0–6. A part is a comma list of `*`, `a` or `a-b` with `a` not over `b`; `/n` may stand behind `*` and `a-b` (`form`) |
| `command` | `^[a-z][a-z0-9-]*( [a-z][a-z0-9-]*){1,3}$` (`form`) |
| `fact` | `^(\*\|[a-z][a-z0-9-]*)(\.[a-z0-9-]+)+$` (`form`) |
| `automation` | `^[a-z0-9-]+\.[a-z0-9-]+$` (`form`) |
| `setting` | anything but `null` (`form`) |
| `step`, `first` | a text (`form`): a step of the level the field leads into |
| `value` | anything; the values in braces of a text are checked (below) |
| `fixed` | anything; a text must hold no value in braces |
| `<form>+` | the form, or, for a text with `{` in it, one value in braces alone (`form`), which is checked as a value |

## Reading

A source of more than 262,144 bytes of UTF-8 is not read: the fault `too-large` at line 1,
before anything else. A leading U+FEFF is dropped. CR LF and CR become LF. The text is cut at LF
into lines; a text that ends without a line end is read as one that ends with one. The reader
reads line by line, **one line ahead** of what it works on, and the first fault it meets is the
text's: a line and a code.

A name of a map's entry or of a list's entry is 200 code points at most (`name`).

### A line

The spaces in front are its column. Then:

- A line holds no U+0000–U+0008, U+000B–U+001F, U+007F–U+009F, U+2028, U+2029, U+FFFE, U+FFFF
  and is valid Unicode: `text`.
- **A quote opens a text only where a name, a value or an item begins**: first in the line; behind
  the `- ` of an entry; behind the `: ` of the line's name; first in an item of `[ ]`. Anywhere
  else `"` and `'` are signs like others. In `"…"` a `\` takes the next sign with it; in `'…'`
  two `''` are one. A quote that the line doesn't close: `open-quote`.
- **A remark** begins with `#` first in the line or behind a space, outside quotes. Its text is
  what follows, without one space in front and the spaces at the end. One with a sign of
  `signs.json`: `text`.
- A tab outside quotes and remarks: `tab`.

A line with nothing but spaces and a remark is not read further; its remark waits for the next
entry.

### The whole, a name, the fields

The first line stands in column 0 (`indent`). The fields of `flow` are read there; a line left
over: `key`. `flow` has to be `1`: `version`, at its line, or line 1.

A field's line is `name: rest`, `name:` alone or with one or more spaces and the rest. A name is
in double quotes, or begins with a letter and holds no `:`, `#` or `"`; spaces in front of the
colon are not its own. Another line: `key`. A name without quotes that is `true`, `True`, `TRUE`,
`false`, `False`, `FALSE`, `null`, `Null` or `NULL`: `quote`.

The fields of a type stand in one column, until a line in another column or one that begins with
`- ` or is `-`. A name the table doesn't have: `unknown-key`. One twice: `twice`. A line that
stands deeper behind them: `indent`.

What follows the name is read by the field's *how*:

- **scalar**: nothing: `no-value`. Beginning with `|`: a text of several lines. Beginning with
  `[`: `one-value`. Else a value.
- **object**: something on the line: `not-taken`. The next line has to stand deeper: `no-value`.
- **scalars**: `[ … ]` on the line, or nothing and then lines beginning with `- `, none less deep
  than the field's, **all in the first one's column**, each with a value behind the `- `. None:
  `no-value`. Something else on the line: `list`. A remark above or beside one of these lines
  stands above the list.
- **map** and **layout**: `{}` for none; anything else on the line: `not-taken`. The next line
  has to stand deeper: `no-value`. Every line in that column is `name: rest`, a name once
  (`twice`). In a map the rest is nothing or `[`, a list as above; `|`, a text of several lines;
  else a value. In the layout it is a list of two or four whole numbers: `position`. A deeper
  line: `indent`.
- **list** of entries: `[]` for none; anything else on the line: `not-taken`. The next line has
  to begin with `- ` and stand no less deep than the field: `no-value`. An entry is a line in
  the first one's column beginning with `- `, which holds its name field: `- id: fetch`.
  Another field there: `name-first`. The name is a text and not only spaces (`name`); with the
  rule `id` or `key` it fits `^[a-z0-9]([a-z0-9-]{0,38}[a-z0-9])?$` (`name`); with the rule `id`
  it is none of `start`, `setting`, `run`, `item`, `index`, `results` (`reserved`) and is once
  among all starts and steps (`twice`); else once in its list (`twice`). Its other fields are in
  the column of the name (`indent` for another one deeper than the dash). The name field a
  second time: `twice`, at the line behind the entry, or the last one. A deeper line behind the
  list: `indent`.

### A value

In this order:

1. Beginning with `"`: a JSON string, with YAML's `\U` and eight hex digits besides. Another, a
   half of a surrogate pair or a number past U+10FFFF: `text`. A whole pair of `\u` escapes is
   read as its one sign; the writer never writes one.
2. Beginning with `'`: it ends with `'`, and `'` inside is written `''` (`text`).
3. `true`, `false`, `null`.
4. A number, `^-?(0|[1-9][0-9]*)(\.[0-9]*[1-9])?$`. Its size is at most 2^53−1, zero is written
   `0`, another is not under 0.000001, and the shortest way to write it without an exponent is
   the one that stands there: `number`.
5. What YAML reads as a number or as nothing,
   `^(~|Null|NULL|True|TRUE|False|FALSE|[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?|0o[0-7]+|0x[0-9a-fA-F]+|[-+]?\.(inf|Inf|INF)|\.(nan|NaN|NAN))$`:
   `quote`.
6. Beginning with one of `` & * ! % @ ` | > { } [ ] , ? ``, or `-` alone or with a space behind:
   `not-taken`.
7. Holding `: ` or ending with `:`: `text`.
8. Else the text as it stands.

`[ … ]` ends with `]` (`list`). Nothing but spaces inside is no item. Items are cut at the commas
outside quotes. An empty one: `list`. One beginning with `[` or `{`: `not-taken`. One without
quotes holding `[ ] { }`: `list`. Each is then a value.

### A text of several lines

The rest of the line is `^\|([1-9])?([-+])?$`, else `not-taken`. Its depth is the column of the
field and the digit; without a digit, the column of the first line that is not only spaces, which
has to be deeper than the field's.

The lines that follow belong to it. A line of spaces and tabs with a tab in it: `tab`. A line of
spaces alone, no longer than the depth (any, while no depth is found), is an empty line. A tab
first behind the spaces while no depth is found: `tab`. A line less deep than the depth ends the
text where it stands no deeper than the field, else: `indent`. A line's signs are held as above
(`text`), but not those of `signs.json`. A line gives what stands behind the depth.

The empty lines at the end are taken off and counted; where the text ran to the end of the file,
one of them was the file's last line end and doesn't count. With `-` the text is what is left.
With `+` it is that, a line end where something is left, and one for each counted line. Without
either it is that and one line end, or nothing where nothing is left.

### What comes out

The definition as data: maps, lists, texts, numbers, booleans and `null`. An entry of a list
holds its name field like every other.

**Paths** name an entry: the field's name, `/` between the levels, an entry of a list by its name
and one of a map by its name; in a name `~` is written `~0` and `/` `~1`. So
`steps/pick/cases/a~1b/is`. For each path the reader keeps the first line it stood at.

**Remarks** are kept in `notes`, by path: `{"above": [ … ], "beside": "…"}`; what waits behind the
last entry is under `end`, as `above`. A place of the layout whose start or step is gone is
dropped, and its remarks, `beside` as the last of them, go above `layout`.

### The definition as JSON

A definition given as JSON is taken where it has a code: what is written of it reads back as the
very same data. Refused are so: `-0`; a number with an exponent; a whole number over 2^53−1 and
one under 0.000001 that is not zero; half of a surrogate pair; bytes that are not UTF-8; more
than 64 maps and lists in one another; more than 262,144 values, or a code of more than 262,144
bytes; and whatever the table has no place for.

## Writing

Fields in the order of the table, those that are there. Two spaces for each level. A blank line
before each top-level list and before `layout`, and between two steps of the top level. Every
line ends with a line end.

- **Remarks**: `above` in front of the entry, in its column; `beside` behind its line, after one
  space. `#` alone for an empty one, else `# ` and the text. Those of `end` last, in column 0.
- **The name of a `scalar` field and of a map's entry** is written in quotes where it is one of
  the words of the second pattern below, or doesn't fit `^[A-Za-z][A-Za-z0-9_.-]*$`: `"yes":`,
  `"no":`.
- **A value**: `null`, `true`, `false`; a number in its shortest form, without an exponent; a text
  plain where it fits
  `^\p{L}[\p{L}\p{N}_ .,/()*%+=-]*$|^[0-9]+( [0-9*,/-]+){4}$|^[1-9][0-9]*[smhd]$`, is not
  (in any case) `^(y|n|yes|no|on|off|true|false|null|~|\.inf|\.nan|-?\.inf)$`, has no space at
  either end and no sign of `signs.json`. Else in double quotes, with `\"`, `\\`, `\n`, `\t`;
  `\u` and four lower-case hex digits for every other sign under U+0020 or of `signs.json`, `\U`
  and eight past U+FFFF; every other sign as it is.
- **A list of values** is `[a, b]`; a text with a comma in it is quoted. A list of entries with
  none is `name: []`, a map with none `name: {}`.
- **A map's names** are written in the order of their code points, those of the layout in the
  order the starts and steps are written: the starts, then each step, followed by the steps of its
  frame or of its branches.
- **A text of several lines** is written with `|` for a field and a value of a map, where it has a
  line end, no sign of `signs.json`, is more than spaces and more than line ends, has no line of
  spaces or tabs alone, and doesn't end with two line ends. Else it is written in quotes. Behind
  `|` stands `2` where the text begins with a space, a tab or a line end, and `-` where it has no
  line end at its end. Its lines stand two spaces deeper than the field; an empty one is empty.
- A name of an entry and an item of a list are never written with `|`.

## Checking

Problems are listed in the order the check finds them, each with its path and code. `not-reached`
and `short-limit` are hints. The line of a problem is that of its path, or of the closest path in
front of it that has one, else 0.

**The size first.** More than 200 steps, frames deeper than four, or more than 262,144 bytes of
written code: the one problem `too-large` at `steps`, and nothing else is checked. A source over
that size is not read at all (above); one under it can be written longer.

### The walk

From `flow` down. For an entry of a type: its *kind* is known where it is a word of the table.
For each field of the table, in order:

1. Not there: where it is needed (`*`, or by its known kind), `no-start` for `starts`, `no-steps`
   for `steps`, else `missing`. Next field.
2. There, and the known kind doesn't take it: `not-here`. Next field. Where the kind is unknown,
   a field that only some kinds take is left alone.
3. By *how*:
   - **scalar**: the form. Then, held to the installation: a start's or step's `kind` that is not
     run yet (`not-yet`); a start's `point` nobody has, unless it is `*.<name>` (`no-point`); a
     step's `command` (below); a step's `flow`: unknown, `no-automation`, else one that lets
     something go in a flow with a `model` step, `lets-go`. Then the `outcome` and `reason` of an
     `answer` (below). Then an exit (`step`) and a `first`: a step of that level, else `level`
     where there is one elsewhere, else `no-step`.
   - **scalars**: the form of each; each of `calls` as a command; then, for `calls`, what the
     script is handed (below).
   - **object**: the walk. In `progress` the step may read its own answer.
   - **map**: more names than the table says, `range`. Then each name in the order of the code
     points: in a step's `with`, `null`, and for an `action` an empty text or list, `missing`,
     and nothing more for that name. A name of `texts:<n>` is a language,
     `^[a-z]{2,3}(-[A-Z]{2})?$`, with a `text:<n>`, else `form`. The form of the value, or of each
     item of a list, at the name's path. Then, in a step's `with`, the data rules, and in its
     `show`, what a model wrote.
   - **list**: none: `no-steps`, `no-start` or `missing`. `branches` outside 2 to 10: `range`.
     Then each entry.
4. Behind the fields, what they say to one another:
   - **parameter, take**: `least` and `most`: for a `text`, `most` alone is a whole number
     (`form`) of at least 1 (`range`); for `int`, `percent` and `duration` of the type (`form`);
     for the others `not-here`. `least` over `most`: `range` at `least`. `values` without
     `choice`: `not-here`; `choice` without: `missing`. `default` of the type, a `percent` from 0
     to 100 (`form`); within `least` and `most`, one of `values`, no longer than `most` (`range`).
   - **field**: called `reason`: `name`, since a step's `reason` is the runner's word. Then, of a
     known type: a `text`'s `most` under 1: `range`; `least` and `most` of a `choice` and `least`
     of a `text`: `not-here`; a `text`'s `most` that is not whole: `form`. A `number`'s `least`
     over `most`: `range` at `least`. `values` without `choice`: `not-here`; `choice` without:
     `missing`.
   - **case**: called `otherwise`: `name`. Of `is`, `not`, `set` and `least`/`most`, more than one:
     `several`, none: `missing`. `is` or `not` with no value: `missing`. `least` over `most`, both
     numbers: `range` at `least`.
   - **step**: a `wait` has one of `for`, `until`, `fact` (`several`, `missing`), and `where`,
     `limit`, `late` with `fact` alone (`not-here`). An `end`'s `outcome` is `done` or `failed`
     (`form`); `failed` needs a `reason` (`missing`) of the run log's codes (`form`); `done` takes
     none (`not-here`). An `answer` in a frame: `level`. For `action` and `flow`, with the
     declaration: a name of `with` it doesn't have, `no-such-input`; a required one left out,
     `missing`. For `action`, and `flow` with `retry`: a `limit` under the first pause
     (`retry.wait`, else `1m`): `short-limit`.
5. Behind a `flow`, a frame and a branch: a step that no start, or the `first`, leads to over
   exits: `not-reached`.

The run log's codes for an `end`: `refused`, `no-answer`, `no-adapter`, `not-approved`,
`command-changed`, `selection-changed`, `value-missing`, `answer-too-large`, `script-error`,
`over-limit`, `not-declared`, `ended-early`, `runner-stopped`.

### The installation

What a check is handed, each part where it is known. A part that is not there holds nothing to it.

```
commands:    name -> { inputs: {name: required}, changes, closed: "not-open" | "not-a-read",
                       letsGo, data: [title, file, log, person], secrets: [path] }
automations: name -> { takes: {name: required}, letsGo }
points:      name -> [outcome]
notYet:      { starts: [kind], steps: [kind] }
```

A command: not among them `not-offered`; `closed`, that code; one that lets something go in a flow
with a `model` step, `lets-go`. A command without `data` says nothing of what it holds; `data: []`
says it holds none of these.

### Values in braces

A text of the form `value`: `{{` and `}}` are braces; `{head.part.part}` is a value, `head` of
`[a-z0-9-]`, not beginning with `-`, a part of `[A-Za-z0-9_-]`. A brace that is neither:
`form`, and nothing more for that text. In a `fixed` text a value is `fixed`. For each value:

- `start`: anything. `setting`: one part, the name of a parameter (`no-setting`). `run`: `id` or
  `began` (`form`).
- `item`, `index`: in an `each` (`no-item`); `index` takes no part (`no-item`).
- A step's id: there is none (`no-step`). Inside its own `each`, `item` and `index` behind it are
  fine. An `each` read outside its frame answers `results`, `done`, `failed`, `left` and `reason`
  alone; anything else, the whole answer too, is `inside`. In `progress` a step reads its own.
- Else the step has to come before. The reader stands at its step and at each frame around it.
  Go from the named step `y` outwards, frame by frame, to the first level the reader stands on
  too, at a step `p`; an `each` left on the way: `inside`. There: if `y` is by now a frame and
  `p` is that frame itself, the two stand in branches beside each other: `later`. Else exits
  have to lead from `y` to `p`: `later`. `gives` is read behind all steps of its frame, so every
  step of it is before.
- Behind a step, `reason` is the runner's own word, one of the run log's codes, also in an
  `each`'s `results`, and nothing stands under it (`missing`). A part of a model's answer isn't
  called `reason`, and an `answer`'s own field of that name is kept by the run log: no later step
  reads it.
- A `flow` step answers `run`, the inner run's id, and `state`, besides its `reason`: nothing from
  inside the inner run, and anything else behind it is `missing`.
- A value that names a secret of an action's command, or something in it, `secret`; through an
  `each`'s item too, where its `in` is one value alone, and through as many such lists as stand
  in one another.

An `each` can name itself in its own `in`: that is `inside`, and two that name each other are the
same or `later`. A check follows the list of each `each` once, so such a circle ends it: an item
of it is of no command's answer.

### Where data comes from

A value's data is followed: an `action`'s answer is its command's; a `wait`'s is a fact's; an
`each`'s `item` is what its `in` holds, its `results` what `gives` holds; a `model`'s answer holds
what its `question` holds; a `script`'s what it is handed and what it `calls`. What a script is
handed is what started the run and the answers of the steps before it. A `flow`'s answer,
`reason`, `done`, `failed` and `left` hold nothing. Each step is followed once; values may name
each other in a circle.

Data **stays with its service**, the first word of its command, where the command says nothing of
its data or `person` is among it. A command the installation doesn't offer holds nothing here.

- in an `action`'s `with`, into a command of another service: `other-service`;
- in a `flow`'s `with`, into another automation: `other-service`;
- held by a `script`, handed to it or answered by one of its `calls`, where it `calls` a command
  of another service: `other-service` at `calls`;
- in an `answer`'s `reason`, to a decision point of another service: `other-service`. A point's
  service is its first word, of `*.<name>` those of every point of that name; where none is known,
  no data that stays goes there. An answer no `point` start leads to is held to no service.

**What a model wrote** is a `text` part of a model's answer, or the whole answer of a model with
such a part, and what an `each` or a `script` made of it (a `model` it went into is not
followed). It is `model-text` in the `with` of an `action` and of a `flow` (behind
`other-service`), in the `calls` of a `script` it is handed to, in the `show` of `tell` and
`ask`, and in an `answer`'s `outcome` or `reason`.

### An answer

An `outcome` that a decision point lacks: for each start of the kind `point` whose exits lead to
the step, the point's outcomes, for `*.<name>` those of every point of that name. Where they are
known and the outcome is not one, `no-outcome`, once.

The `reason` is a value. Written longer than 80 code points it is `range`; one that gets longer
through a value is cut at 80 by the runner. The `reason` of an `end` is a code, never a value.
