# How a file is named between services

A file is named by its volume and the path from the volume's top:

| Name | Is |
|---|---|
| `media:/movies/3f/3f0c…/versions/91ab…/original.mkv` | a title's original |
| `media:/movies/3f/3f0c…/versions/91ab…` | its package: a folder, which has no file name |
| `fast:/` | the top of the volume `fast` |

Each service has a mount table of its own and makes a full path only when it opens the file. The
rule is the specification's
([The library, How a file is named](https://github.com/zaentrum/zaentrum/blob/main/spec/catalog/library.md#how-a-file-is-named)).
This folder says how it is applied, to the letter. Nothing on the disk changes with it: what a
file and a folder are called there is the library format's
([The folder](https://github.com/zaentrum/zaentrum/blob/main/docs/library/record.md#the-folder)).

| File | Holds |
|---|---|
| `names.json` | the examples every implementation passes |
| `names.schema.json` | the form of `names.json` |
| `go/names.go` | the reference in Go, 1.23 or later, standard library alone |
| `python/names.py` | the reference in Python, 3.10 or later, standard library alone |

A service copies one of the two files as it is and names the commit it took it from.

```sh
(cd files/v1/go && go test ./...)
python -m unittest discover -s files/v1/python
```

## Text

- **Passed on as it is.** Names and paths are compared byte by byte. Capitals and accents are not
  made equal, and nothing is trimmed, decoded or cleaned up.
- **A volume's name** is `[a-z][a-z0-9-]{0,29}`, the whole of it. `media` is the first volume.
- **Exact full path:** begins with `/` and has no empty part, no `.` and no `..`, so no `/` at its
  end and not `/` alone.
- **Text that can't be carried** is `malformed` in a name and in a path: bytes that are not UTF-8,
  a zero byte, and U+FFFD. A file's name may hold any bytes, JSON holds text alone, and a JSON
  writer or reader may put U+FFFD where it could not keep what was there (Go's does, for such
  bytes and for half a surrogate pair). Such a name would open another file or none. So a file
  whose name is not UTF-8, or holds U+FFFD, has no name.
- **A name** is a volume's name, `:`, and `/` alone or an exact full path. A space, a line end, a
  backslash, `%` and a later `:` are part of the file's name.
- **A name or a full path:** what begins with `/` is a full path, and is not looked into here.
  Anything else is a name or `malformed`.

## The mount table

`MEDIA_VOLUMES=media=/var/lib/katalog,fast=/var/lib/katalog-volumes/fast`

Entries are split at `,`, each entry at its first `=`. The table is refused, and the service does
not start, when it has no entry, an entry without `=`, a volume twice, a name that is no volume's
name, a place that is not an exact full path or ends in a space, a tab or a line end, or two places
of which one is, or lies inside, the other (by whole parts). A table need not have `media`.

Without `MEDIA_VOLUMES`:

- katalog-manager: `media` at `/var/lib/katalog`, and what `LIBRARY_VOLUMES` names;
- every other service, the **default table**: `media` at `/var/lib/katalog`, every other volume's
  name at `/var/lib/katalog-volumes/<name>`.

Set but empty is not "without": it is refused.

## From a name to a path, and back

| Asked | Result | Or |
|---|---|---|
| a name's path | the volume's place, `/`, the path; the place alone for `volume:/` | `malformed`, `not-mounted` with the volume |
| a full path's name | the volume whose place is the path or holds it by whole parts, `:/`, the rest | `malformed` when the path is not exact; `outside` when no volume holds it |

With the default table, `/var/lib/katalog-volumes/<name>/…` is that volume's, `media` excepted;
the folder `/var/lib/katalog-volumes` itself is on no volume.

## On the disk

For a caller that may touch the disk. In this order; the first that applies is the answer.

1. The name's path, as above: `malformed`, `not-mounted`.
2. Default table only, a volume other than `media`: its place is no folder: `not-mounted`.
3. Several storages only: the storage's mark, looked for at this service's own place, is not
   there: `storage-away`. How a mark is read is the service's own; the references take a function
   for it. With one storage there is none, and no mark is read.
4. The volume's place is no folder: `storage-away`.
5. The path is followed, every link of it, one part at a time. A link that holds a full path is
   followed from this container's `/`. From the first part that is not there, or where more is to
   follow what is no folder, the rest is taken as written (`..` as the folder above). More than 40
   links: `outside`.
6. Where that leads lies in no root: `outside`. The roots are the folders this service may read,
   by default the places of its table (with the default table: `media`'s place and
   `/var/lib/katalog-volumes`); each is followed the same way. One that is not there, or is no
   full path, holds nothing. A list without a root is not "the default": nothing lies in it.
7. Nothing is there: `not-there`.

The result is where the links lead: what to open. Where a path is kept or compared, the text's
path is used.

`not-there` is the one answer that says something about the file. So a link that leads to a place
this container does not have is `outside`, never `not-there`. An error of the system (permission,
input or output, a stale handle) is passed on as it is and says nothing about the file either.

## The examples

`names.json` holds `cases`, each with a `case` (what it shows), an `op`, what goes in, and
`expect`.

| `op` | In | `expect` |
|---|---|---|
| `table` | `table` | `{"places": {volume: place}}` as the table lists them, or `{"refused": true}` |
| `kind` | `value` | `{"is": "name"}`, `{"is": "path"}` or an answer |
| `path` | `table`, a name in `value` | `{"path": …}` or an answer |
| `name` | `table`, a full path in `value` | `{"name": …}` or an answer |
| `check` | `table`, a name in `value`, `disk`; `roots` and `storages` where given | `{"path": …}` or an answer |

- **`table`** is a value of `MEDIA_VOLUMES` (a string), the places of a table (an object), or
  `null` for the default table, which lists `media` alone.
- **An answer** is `{"answer": "malformed" | "outside" | "not-there"}`, or
  `{"answer": "not-mounted" | "storage-away", "volume": …}`.
- **`valueHex`** stands for `value` where the bytes are no text: the bytes, in hex.
- **A lone surrogate** (`\udcff`) in a string is meant: a reader that keeps it and one that puts
  U+FFFD there both answer `malformed`.

For a `check`:

1. Make a new folder, follow its own links, and put its path in place of `{disk}` everywhere in
   the case.
2. Make `disk`, in its order, with the folders above each entry: `dir` a folder, `file` a file
   with `text` (empty without), `link` a symbolic link that holds `to`.
3. With `table: null`, the default table's two places are taken below `{disk}`.
4. `storages` names the volumes that are storages, each with its id: give the function for the
   mark. It says the mark is there when the volume is no storage, or when `.storage.json` at the
   place is JSON whose `storage` is that id. Without `storages`, give no function.
5. Without `roots`, give none.

On a volume that makes no difference between capitals, or between the two forms of an accent, the
system finds a file by either; the examples show both on text alone.
