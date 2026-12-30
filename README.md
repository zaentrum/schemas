# schemas

Published contracts for the zaentrum platform, in four families:

- **Automations** — the [form of an automation's definition](#automations), a flow as data and
  as code, served at <https://zaentrum.github.io/schemas/automations/v1/>.
- **Facts and item events** — [JSON Schemas](#facts-and-item-events) for what the catalog
  service and the pipeline publish as JSON, served at
  <https://zaentrum.github.io/schemas/facts/v1/>.
- **Event payloads** — Avro schemas for Kafka events, the single source of
  truth for event shapes, published to a shared Apicurio schema registry.
- **Library storage** — JSON Schemas for the on-storage library, served at
  <https://zaentrum.github.io/schemas/>, in two versions: [v1](#library-storage-schemas), where
  storage is the source of truth and every item is a `manifest.json` plus a
  `metadata/metadata.json`, and [v2](#library-storage-schemas--v2), where the database is the
  working copy and the tree is a written-once record that can rebuild it.

## Status

The Avro schemas cover five event domains: library item lifecycle, transcode
processing, playback sessions, the legacy adapters' completion events, and push-notification
fan-out. The library storage schemas are a draft; see their changelog below.

## Layout

```
stube/
  library/    item lifecycle events (created/updated/deleted)
  processing/ transcoder task + result events
  playback/   session lifecycle from chino-stream / tv-stream / musig-stream
  download/   completion events of the legacy adapters, kept for the published contract
  notify/     fan-out push notification requests
automations/v1/
  definition.schema.json   the form of a definition
  shape.json               the fields of its code
  texts.json               what a reader of the code reads, writes, refuses and finds
  signs.json               the signs that are not seen
  README.md                how the code is read, written and checked
  examples/                three flows as code
facts/v1/
  envelope.schema.json, catalog.*.schema.json
  examples/                one message for each schema, and variants
library/v1/
  manifest.schema.json, metadata.schema.json, defs.schema.json
  examples/                a movie and a series in the storage layout
library/v2/
  item.schema.json, metadata.schema.json, person.schema.json, source.schema.json,
  version.schema.json, package.schema.json, event.schema.json, extra.schema.json,
  defs.schema.json
  examples/                a movie, a series, a deletion, their extras and the people they credit
files/v1/                  how a file is named between services: examples, and the rule in Go and Python (its README)
tools/
  publish-to-apicurio.sh           publish Avro schemas to a registry
  validate-facts.py                hold the examples of the facts to their schemas
  check-facts-additive.py          fail a change to the facts' schemas that does more than add
  test-facts.py                    what the facts' schemas accept and reject, and what the check catches
  validate-automations.py          hold the schema, the table, the texts and the examples of an
                                   automation's definition together
  check-automations-additive.py    fail a change to the table or the texts that does more than add
  test-automations.py              what the definition's schema accepts and rejects, and what the checks catch
  validate-library.py              validate a v1 library tree
  test-validate-library.py         broken v1 trees the validator must reject
  library-migrate.py               reference migrator from a legacy catalog
  make-library-examples.py         regenerate library/v1/examples
  package-checksums.py             write or verify each package's checksums on storage
  validate-library-v2.py           validate a v2 library tree
  test-validate-library-v2.py      broken v2 trees the validator must reject
  make-library-v2-examples.py      regenerate library/v2/examples
  library-v2-from-catalog.py       write v2 records for a catalog's items
  library-v2-from-v1.py            convert v1 item folders into v2 records
  library-v2-rebuild.py            the catalog contents a v2 tree implies
  library-v2-media-check.py        check a v2 tree against the bytes, without jsonschema
  library-v2-upgrade.py            upgrade a v2 tree in place to the layout in which every record proves itself
  library-v2-sweep.py              find provable garbage in a v2 tree and, through a quarantine, remove it
  library-v2-fill-checksums.py     close the chains of the packages a migration adopted with their checksums pending
  libv2_records.py                 the record logic the packager vendors: source, version, package, extra records
  test-library-v2-tools.py         prove the v2 tools do what they say
  testdata/libv2_records/          probes and manifests, and the records libv2_records.py writes from them
```

The top-level `stube/` directory mirrors the Avro namespace and Kafka topic
prefix (`stube.<domain>`); it is an operational name and is kept as-is.

## Automations

`automations/v1/` has the form of an automation's definition: a flow that an admin draws in the
portal and reads as code, a strict part of YAML
([the specification](https://github.com/zaentrum/zaentrum/blob/main/spec/portal/operations.md#automations)).
The reader, the writer and the check for problems are in portal-api and in the portal's code;
both hold to these files. [`automations/v1/README.md`](automations/v1/README.md) says how the
code is read, written and checked.

| File | Holds |
|---|---|
| [`definition.schema.json`](https://zaentrum.github.io/schemas/automations/v1/definition.schema.json) | the definition as data, JSON Schema (draft 2020-12): every field with its form. `notes` holds the remarks, which in the code are comments |
| [`shape.json`](https://zaentrum.github.io/schemas/automations/v1/shape.json) | the fields of the code, in the order they are written: for each type a list of `[name, how, form, taken by, needed by]`, where an empty *taken by* is every kind, an empty *needed by* none and `*` every one |
| [`texts.json`](https://zaentrum.github.io/schemas/automations/v1/texts.json) | `read`: a text, what is written for it and what it is read as. `refused`: a text, its fault's line and code. `problems`: a text and its problems as `[line, path, code]`, in the order they are found, checked against `installation`, the commands, the automations and the decision points with their outcomes there are. `codes`: every code, each with a text |
| [`signs.json`](https://zaentrum.github.io/schemas/automations/v1/signs.json) | `hidden`: ranges of code points that are not seen or turn what stands around them. The writer writes one only as an escape in quotes; a remark can't hold one, and a script that has one has a problem |

What the schema can't say is a reader's to report as a problem: which fields a kind takes and
needs, the exits, where a value comes from, and what the installation offers. The schema holds a
flow that can be published; a draft with a problem need not match it.

The form is `flow: 1` and changes only by additions: new fields that are not needed, new kinds
and new words, new texts. No text goes, changes or gets shorter. A text that was read stays read
and written the same, one with problems keeps every one of them, one without stays so, no problem
becomes a hint, and the signs that are not seen stay the same ones.

```sh
pip install "jsonschema[format-nongpl]>=4.23" referencing pyyaml
python tools/validate-automations.py
python tools/test-automations.py
python tools/check-facts-additive.py origin/main --folder automations
python tools/check-automations-additive.py origin/main
```

## Facts and item events

`facts/v1/` holds a JSON Schema (draft 2020-12) for each message about the catalog, named by its
topic after the platform's prefix. A fact says what happened and starts nothing in the platform
([the specification](https://github.com/zaentrum/zaentrum/blob/main/spec/catalog/pipeline.md#facts)).

| Schema | Sent |
|---|---|
| [`envelope`](https://zaentrum.github.io/schemas/facts/v1/envelope.schema.json) | the fields they share |
| `catalog.item.discovered`, `.enriched`, `.analyzed`, `.transcoded`, `.packaged`, `.removed` | today, the six item events, as they are sent |
| `catalog.step.ended` | to come: a step of a title or an extra ended |
| `catalog.original.settled`, `catalog.version.verified`, `catalog.scan.finished`, `catalog.campaign.changed`, `catalog.point.asked`, `catalog.item.matched`, `catalog.file.wrong` | to come: the other facts |

A schema changes only by additions: new optional fields, new values of a list and new schemas.

**What a consumer does with a value it does not know.** It takes an unknown `reason` as `other`;
an unknown `outcome` it reads neither as done nor as failed, and leaves what it knows of the thing
as it was. It refuses no message for a field or a value its copy of a schema does not name, and
does not validate what it receives with these files: they say what a sender of their version sends.

```sh
pip install "jsonschema[format-nongpl]>=4.23" referencing
python tools/validate-facts.py                       # the examples against the schemas
python tools/test-facts.py                           # what is accepted and rejected, and what the check catches
python tools/check-facts-additive.py origin/main     # nothing but additions since main
```

The check reads schemas. It does not see what a service sends, so a sender that stops sending an
optional field, or a field that comes to mean something else, passes it. CI runs `main`'s copy of
the check where `main` has one.

## Naming convention

- Topic: `stube.<domain>.<event>` (e.g. `stube.library.item.created`).
- Avro namespace: `stube.<domain>` (mirrors directory).
- Avro record name: `PascalCase` (`ItemCreated`, `TaskTranscode`).
- Artifact id in the registry: dot-joined path without extension
  (e.g. `stube.library.item-created`).

## Local development

Validate every schema parses as JSON:

```bash
find stube -name '*.avsc' -print0 | xargs -0 -I{} python -c "import json,sys; json.load(open('{}'))"
```

Or, if you have `avro-tools`:

```bash
find stube -name '*.avsc' -exec avro-tools compile schema {} /tmp/avro-gen \;
```

## Publishing

`tools/publish-to-apicurio.sh` walks every `.avsc` and publishes it to an
Apicurio registry. Point it at your own registry via environment variables:

```bash
APICURIO_URL=https://apicurio.example/ GROUP_ID=zaentrum ./tools/publish-to-apicurio.sh
```

## Library storage schemas

`library/` holds JSON Schemas (draft 2020-12) for the platform's on-storage
library, where storage is the source of truth and databases would be caches
built by reading it. The format is ahead of the code: no platform service reads
or writes it yet. Every item is a folder with two documents:

| Document | What it holds |
|---|---|
| `manifest.json` | The entry point. What the item is (type, primary title, reference ids), the playback fields a streaming service reads (unchanged from the version 2 package manifest), and for every version of a movie or episode what the original file contained and what the package carries and lost. |
| `metadata/metadata.json` | Every text (localised titles, overviews, credits, dates, series and season details) and the list of images, which sit in the same `metadata/` folder. A re-sync from the reference database would rewrite only this file. |

Layout on storage:

```mermaid
flowchart LR
  M["movies/&lt;aa&gt;/&lt;movieId&gt;/"] --> MM["manifest.json"]
  M --> MD["metadata/ — metadata.json, poster.jpg, backdrop.jpg, logo.png"]
  M --> MO["Title (Year).mkv — the original, kept next to its package"]
  M --> MS["source/&lt;sourceId&gt;/ffprobe.json"]
  M --> MP["hls/ · subs/ · trickplay/ · .complete · checksums.sha256"]
  S["series/&lt;aa&gt;/&lt;seriesId&gt;/"] --> SM["manifest.json — seasons and their episodes"]
  S --> SD["metadata/ — series images, season-NN-poster.jpg"]
  S --> E["episodes/&lt;episodeId&gt;/ — same shape as a movie"]
```

`<aa>` is the first two hex characters of the id. Folders are keyed only by
stable ids, never by titles or numbers, so a rename, renumbering or alternate
episode order never moves a file. A second version of a movie or episode
(a director's cut, a black-and-white presentation) is stored in
`versions/<versionId>/` inside the item folder with its own playback block.

Validate a tree (schemas plus the cross-file rules: ids match folders, images
match their hashes, a series lists exactly its episode folders):

```sh
pip install "jsonschema[format-nongpl]>=4.23" referencing
python tools/validate-library.py <root-with-movies-and-series>
python tools/validate-library.py --check-media <root>    # also require every playback path to exist
python tools/test-validate-library.py                    # prove the validator rejects broken trees
```

`tools/library-migrate.py` is a reference migrator that builds item folders
from a legacy catalog export plus probe output. A value the export does not
hold stays empty rather than guessed, and where automation cannot decide it
records a `review` for a person. `tools/make-library-examples.py` regenerates
`library/v1/examples`.

### Library v1 changelog

v1 is a draft until a platform service adopts it. Every change is listed here;
rebuild a library with the current migrator after one.

- **2026-09-14 (e)** — the series category folder is `series/`, matching `type:
  series` and `seriesId` (was `shows/`). No views and no links: the migrator's
  plan moves files into place and `--check-media` rejects hard links.
- **2026-09-14 (d)** — a version's folder is the one destination of its media:
  the source record's `file.path` names the original file placed next to the
  package (null while it is still only in the source library, and after
  deletion). The validator checks its size and qh1 with `--check-media`, and the
  migrator plans to link or move originals into their version folders.
- **2026-09-14 (c)** — `chapters`, `chaptersFrom` and `segments` (intro, recap,
  credits) move from the source record to the version; the package loses
  `chapters` and the `chapters-dropped` loss, since the version keeps the marks;
  packages gain `checksums` (a `checksums.sha256` file per version folder,
  computed on storage by `tools/package-checksums.py`). The validator checks
  trickplay sprite sheets against the VTT and package files against their
  checksums.
- **2026-09-14 (b)** — behaviour is not library data: `package.decisions`
  (default audio and subtitle), audio `forcedSubtitle` and source
  `subtitleDecisions` are removed. Players and per-user settings derive them from
  `purpose` and language. The version 2 `default`, `forced` and `visible` fields
  stay as playback hints for existing readers.
- **2026-09-14 (a)** — no schema change; the migrator reports package audio titles
  that claim more than the rendition carries, and interchangeable or
  indistinguishable audio renditions, for building track menus.
- **2026-09-13 (e)** — renditions require `purpose` and `purposeFrom`;
  `purposeFrom` gains `content` (a forced track recognised by its small number of
  events); subtitle streams record `events`; audio streams and renditions gain
  `variant`; stream `dispositions` hold only the file's own flags; a
  `forcedSubtitle` must be in its audio's language, and a forced track may not be
  flagged default.
- **2026-09-13 (d)** — audio and subtitle tracks record their `purpose`
  (subtitles: `dialogue`, `sdh`, `forced`, `signs-songs`, `commentary`, `lyrics`;
  audio: `main`, `commentary`, `description`) and `purposeFrom`; audio renditions
  gain `original` and `forcedSubtitle`, the forced track shown while subtitles
  are off; subtitle renditions gain `variant`; video streams record
  `closedCaptions`; essence gains SDH and forced subtitle languages, commentary
  subtitles, audio description tracks and closed captions; losses gain
  `closed-captions-dropped`.
- **2026-09-13 (c)** — `package.peakBandwidthBps` replaces `package.bitrateBps`
  (the value is a playlist peak, not an average); timestamps require an
  upper-case `T` and `Z`; `version` must be the integer 3; `probe.at` may be
  null; an episode listing path must be `episodes/<id>/`.
- **2026-09-13 (b)** — source `labels.medium` replaces `releaseSource`,
  `proper` and `revision`; version paths must be `.` or `versions/<id>/`;
  rendition languages follow the language rule; `packagedAt` is a timestamp;
  a series carries no playback fields; packages gain `sizeBytes`; metadata gains
  `videos[]`, season `tmdbSeason` and the `folder-name` origin.
- **2026-09-13 (a)** — `manifest.json` and `metadata/metadata.json` replace the
  four-document layout (`work`, `version`, `source`, `package`).

The format is documented in the
[zaentrum wiki](https://github.com/zaentrum/zaentrum/wiki/library).

## Library storage schemas — v2

v2 turns v1 around. The **database is the working copy**: services read and write it at runtime,
and nothing walks the tree to answer a request. **Storage is the record**: every item folder holds
the facts about itself as they were when they were made — its identity, each original that entered
it, each version and package produced from it, and the texts and images the database held — which
is enough to rebuild the database and nothing more. There is no crawler; the tree is read on two
occasions only, a deliberate rebuild and a deliberate verification.

That makes every file single-writer and one-directional, which is why there is no `manifest.json`
any more and no `rev`, `updatedAt` or `review` anywhere. A file is either a record of something
that cannot change — `item.json`, `sources/<id>/source.json`, `versions/<id>/version.json`,
`versions/<id>/package.json`, `events/<…>/event.json`, `extras/<id>/extra.json` — written once when
the thing it describes is made and never touched again, or a projection of the database
(`metadata.json`, and `person.json` for a person), replaced whole by the service that owns it. **A
fact about the bytes is a record; a decision the database holds is a projection**, so what an
original contained and what a package lost are written once, while which version plays by default,
what a viewer's version picker says, how far to trust the reference ids, how the episodes are
ordered and how the extras are shown live in `metadata.json` under `library`. Behaviour is neither:
which track a viewer gets — the player's rule, or a subtitle default a person chose — is the
database's alone, so a rebuild restores no such choice. Nothing is merged, so there is no conflict
to resolve. The few facts that arise later get their own folder under `events/` instead of a
rewrite: an original deleted, a version removed, a package superseded. Every version is a folder, so
a re-package is a new folder rather than an edit, and a record always sits next to the bytes it
describes.

A source record has one exception. A writer that finds a subtitle file beside the original of which
the record keeps no copy may add that copy. It adds the file under the next free number, never over
a file, then `source.json` with the entry appended to `sidecars` and nothing else changed, then
`checksums.sha256`, last. Until the checksums are written the folder does not verify, and nothing
may be deleted on its word.

```
movies/<aa>/<itemId>/
  item.json                        identity, written once
  checksums.sha256                 covers item.json, written with it
  metadata.json                    the database's texts, projected
  metadata/<sha256>.jpg            images named by their own content hash
  sources/<sourceId>/
    source.json                    one original as it was found, written once (one exception)
    ffprobe.json                   its probe, and beside it a copy of each subtitle file that came with
                                   it: subtitle-1.de.srt, subtitle-2.en.forced.srt
    checksums.sha256               covers the files above, written with them
  versions/<versionId>/
    version.json                   edition, presentation, marks, sources — written once
    original.mkv                   the original, from the moment it is taken in until it is deleted
    hls/  subs/  trickplay/        the package; subs/ holds a styled subtitle's ASS beside its WebVTT
                                   copy, and in subs/fonts/ the fonts the original carried
    checksums.sha256               version.json and every package file, sha256sum -c format
    package.json                   renditions, losses, and the hash of checksums.sha256
    .complete                      the hash of package.json: the version is finished
    subs/attached-<sha256>.<lang>[.forced][.sdh].vtt
                                   a subtitle attached after the package completed — or while the
                                   version is taken in, before anything packaged it — named by its
                                   bytes: no file of a package, and outside any chain
  events/<timestamp>-<eventId8>-<kind>/
    event.json                     a fact that arose later, written once
    checksums.sha256               covers event.json, written with it
  extras/<extraId>/
    extra.json                     a piece of bonus material, written once
    original.mkv                   the extra itself, when it is kept
    hls/  subs/  trickplay/        its package, when it has one
    checksums.sha256               extra.json and every file above, the original included
    package.json  .complete        as a version's, when it is packaged
series/<aa>/<seriesId>/            item.json, checksums.sha256, metadata.json, metadata/, extras/,
                                   episodes/<episodeId>/ (no extras/ in an episode; one that another
                                   episode's file covers holds item.json, checksums.sha256,
                                   metadata.json and metadata/ alone)
people/<aa>/<personId>/
  person.json                      the database's person, projected
  <sha256>.jpg                     the portraits it lists, named by their own content hash
.work/                             beside the record, not part of it: what the platform keeps meanwhile
```

**A version folder is the one place its media lives**: its original, the package made from it, or
both. On the platform an original arrives among the arrivals, `.work/incoming/` beside `movies/`,
`series/` and `people/` at the share's root, and waits there only until the first record of its title
is made: then it is renamed into its version folder, with the package when one was made, or alone — a
version taken in before anything packaged it holds `version.json` and its original, and its package is
added to it later. It stays there until its package is recorded and verified, and is deleted from there
then: an `original-deleted` event records the deletion and what the package does not carry of it, and
`version.json` keeps naming the file. A re-package is a new version folder that keeps no original
(`originalFiles: []`), its package canonical; the original stays in the version that holds it, and a
version folder that still holds an original is never removed. The source folder keeps what describes
the original after it is gone — its record, its probe, copies of the subtitle files that came with it.
An extra the platform takes in keeps only its package, and `packagedFrom` says what it was made from.
Every tool reads past `.work/` and any other entry at the root whose name begins with a dot: the
arrivals, the workers' handoffs, the trash and a sweep's quarantine are not the record.

**No file is named as it arrived, and no record names one so**: a file name, a folder or a container
title can tell where a file came from, and a name the library gives holds no character but
`[a-z0-9.-]`. An original is `original.<ext>` — `original-1.<ext>`, `original-2.<ext>` … for the parts
of a version split into several — in its version folder, in its source record's `file.name`, in
`originalFiles` and in an extra's `packagedFrom`, `<ext>` the extension it arrived with, lower-cased,
or `bin`. The copy a source keeps of a subtitle file that came with the original is
`subtitle-<n>.<lang>[.forced][.sdh].<ext>`, `n` from 1 in the order the catalog lists them (a copy
added later takes the next free number) and `lang` the language's primary subtag, or `und`; nothing
else that sat beside an original is kept, as NFO text routinely names where a file came from. A
source record says nothing of where its original came from — no `origin` — and keeps what the name it
arrived under and its folder claimed only as the values parsed from them, `labels` and `naming`; no
record keeps a container's title tag, and the probe
a source keeps is the tool's output with two edits, `format.filename` the library's name and no title
tag. `libv2_records.py` makes every one of these names, so the packager and the migration agree on them,
and `library-v2-neutral-names.py` gives them to a tree written before 2026-10-08.

**One file, several episodes.** A file that holds two episodes or more — two episodes cut as one, which
have no clean boundary between them — is never split: it is packaged once, and serves every episode it
holds. It is its holder's, the first episode it covers. The holder's folder keeps its source and its
versions, as any episode's, and the source's `covers` lists the episodes the file holds in episode
order, the holder first. Every other episode it covers is an item of its own — `item.json` and a
`metadata.json` with its own title, overview and images — and keeps no source and no version: its
projection names the holder (`library.coveredBy`) and plays a version of the holder made from that
source (`library.primaryVersionId`), and the holder's numbering ends where the last of them sits
(`library.numbering`'s `episodeEnd`, in each ordering). One package, one pipeline run and one retire
serve them all, the holder's. An episode with a file of its own is never covered: its own file wins.
The source is written once, so an episode the database no longer counts as covered stays listed in it,
and its own projection no longer names the holder.

**People are a category of their own.** A credit names a person by `personId`, and people are
shared by every item that credits them, so a person's biography, dates, the department they are
known for, reference ids and portraits live once, in `people/<aa>/<personId>/person.json` beside
`movies/` and `series/`, with the same id-based folder and shard. Like `metadata.json` it is a
projection, replaced whole by the one service that owns people, so a rebuild restores every person
as the last projection left them. It lists no credits — those are the items' own, by `personId` —
and a credit whose person has no folder yet is a note, not an error: the person may simply not have
been projected. A credit's `name` is the name as recorded for that title, which may be the one the
person went by then; the person's current name lives in `person.json`, and a reader prefers it
whenever the person has a record.

**A credit says what the person did.** Each credit is one person in one role. `role` is a token of
an open vocabulary, `^[a-z][a-z0-9-]{0,39}$`, whose well-known roles, in the order a reader lists
them, are `actor`, `creator`, `director`, `writer`, `producer`, `composer`, `cinematographer` and
`editor`; any other token is valid too, and a reader shows a role it does not know generically, under
the token, after the ones it knows. `job` is what the person did in the source's own words —
`Screenplay`, `Original Music Composer` — several jobs of one person in one role joined with `", "`;
`character` is whom an actor plays, a series' characters joined with `" / "`; `order` is the billing
order within the role; and `episodeCount` is how many of a series' episodes credit the person in that
role. Each is null where the source says nothing.

**A projection says how fresh it is.** The database refreshes from the reference source first and
rewrites a projection after, and a person changes more than a title does — a new role, a death, a
new photo — so a verification has to tell a projection that went stale from one that is current.
Both projections carry, from the same definitions in `defs`, `databaseUpdatedAt` — the modification
time of the database row the projection reflects, the row's own `modifiedAt` on the database's clock,
where `asOf` says when the projection was written — and `sources`, per reference source (`tmdb` for
now), when the database last fetched the entity from it (`fetchedAt`) and the day the source last
reported a change to it (`changedAt`). A projection whose row was modified since is stale, and is
fixed by projecting again, never by editing the file. Each image says whether it is the `primary`
one of its kind — at most one of a kind in a projection, in a series one per kind for the series and
one for each season — and where its bytes came from, in an `origin` of `source` (`tmdb`, `manual`,
`file`, `legacy-catalog`), `ref` (the source's own name for it, such as TMDB's file path) and
`fetchedAt`, so a refresh can tell the source replacing a photo from a person picking another, which
it leaves as it is. A projection written before names the origin's source alone, as a string; that
stays valid, a reader takes it as `{source: <it>}`, and the next projection writes the object.

**Bonus material lives beside its movie or series.** A featurette, a making-of, a deleted scene or a
trailer that is a file of its own is never an item: it sits in `extras/<extraId>/` inside the
folder of the movie or series it belongs to — never an episode's; a series' extra may name the
season it belongs to, which must be one the series' `metadata.json` lists. `extra.json` records
what it is — `kind` (`featurette`, `behind-the-scenes`, `making-of`, `deleted-scene`, `interview`,
`trailer`, `teaser`, `gag-reel`, `short`, `other`), the `title` it came with and `localizedTitles`,
`language`, `runtimeMs`, `seasonNumber`, the `originalFiles` kept in its folder and, in `originals`,
each one's size and fixity (`qh1`, and the `sha256` when known) the way a source record describes
its file, and, when the original was probed, the `container`, `streams`, `fidelity` and `essence` a
source record carries, with the `probe` that found them. An `origin` says where the file came from
when that can be named: `kind: link` with the `site`, `externalId`, `url` and `fetchedAt` of a video
published online that was downloaded. The folder is written once, like a version's: the original
and/or a package (`hls/ subs/ trickplay/` and a `package.json` that is the same record a version's
package is), with a `checksums.sha256` over `extra.json` and every file beside it; an extra is
retired by an `extra-removed` event, as a version is by `version-removed`. How a viewer sees the
extras is a decision, so it is projected: `metadata.json`'s `library.extras` holds, per extraId, the
`order`, a `hidden` flag and a `label` instead of the title; an extra nobody decided anything about
is shown after the ordered ones, in the order the extras were taken in. `metadata.json`'s `videos[]`
stays the place for videos published online, by reference, and a package's `trailers` stay the
playback layout v1 had; a trailer that exists as a local file of its own is an extra of kind
`trailer`, whose `origin` names its link.

| Schema | Document | `schema` field |
|---|---|---|
| [`item.schema.json`](https://zaentrum.github.io/schemas/library/v2/item.schema.json) | `item.json` | `zaentrum.library.item/2` |
| [`metadata.schema.json`](https://zaentrum.github.io/schemas/library/v2/metadata.schema.json) | `metadata.json` | `zaentrum.library.metadata/2` |
| [`person.schema.json`](https://zaentrum.github.io/schemas/library/v2/person.schema.json) | `people/<aa>/<personId>/person.json` | `zaentrum.library.person/2` |
| [`source.schema.json`](https://zaentrum.github.io/schemas/library/v2/source.schema.json) | `sources/<sourceId>/source.json` | `zaentrum.library.source/2` |
| [`version.schema.json`](https://zaentrum.github.io/schemas/library/v2/version.schema.json) | `versions/<versionId>/version.json` | `zaentrum.library.version/2` |
| [`package.schema.json`](https://zaentrum.github.io/schemas/library/v2/package.schema.json) | `versions/<versionId>/package.json`, `extras/<extraId>/package.json` | `zaentrum.library.package/2` |
| [`event.schema.json`](https://zaentrum.github.io/schemas/library/v2/event.schema.json) | `events/<timestamp>-<eventId8>-<kind>/event.json` | `zaentrum.library.event/2` |
| [`extra.schema.json`](https://zaentrum.github.io/schemas/library/v2/extra.schema.json) | `extras/<extraId>/extra.json` | `zaentrum.library.extra/2` |
| [`defs.schema.json`](https://zaentrum.github.io/schemas/library/v2/defs.schema.json) | shared definitions | — |

### A record proves itself

The records a rebuild trusts are covered by checksums written with them, in the folder they sit in,
so `sha256sum -c checksums.sha256` in any folder written once proves its records are the bytes that
were written — with no database and no network:

| Folder | Its `checksums.sha256` lists | Written |
|---|---|---|
| `movies/<aa>/<itemId>/`, `series/…`, `episodes/<id>/` | exactly `item.json` | with `item.json`, once |
| `sources/<sourceId>/` | exactly `source.json`, the probe and the sidecars | with them, once; again, last, when a subtitle copy is added |
| `events/<…>/` | exactly `event.json` | with it, once |
| `versions/<versionId>/` | `version.json` and every package file | by the packager, when the package completes |
| `extras/<extraId>/` | `extra.json`, the originals and every package file | after every file it lists, once; when packaged, before `package.json` and `.complete` |

A version is the one folder written in two steps: the analyzer writes `version.json`, and the
packager closes the chain when the package completes — the checksums over `version.json` and every
package file, then `package.json` with the hash of the checksums file, then `.complete` holding
`sha256:<hex>` of `package.json`, and nothing else. One hash then proves the whole version:

```mermaid
flowchart LR
  DONE[".complete"] -->|"sha256 of"| PKG["package.json"]
  PKG -->|"checksums.sha256 field"| SUMS["checksums.sha256"]
  SUMS -->|"sha256 of each"| FILES["version.json · hls/ · subs/ · trickplay/ · trailers/"]
```

One exception leaves the chain open for a while. A package a migration adopts from a store too large
to read through while its service is paused is recorded with its checksums **pending**: its
`package.json` counts the files the checksums file will list and their bytes (`checksums.files`,
`checksums.bytes`) and carries `"pending": true` in place of the file's hash, there is no
`checksums.sha256`, and `.complete` names that `package.json`. Such a version plays as any other;
what it cannot do is prove a byte, so it is not verified, and its original is not deleted, until
`library-v2-fill-checksums.py` has hashed its files — then the checksums file is written,
`package.json` again with the file's hash in place of `pending` and nothing else of it changed, and
`.complete` again over that. Only a migration writes a pending record; a packager closes the chain
as it completes a package, and an extra's checksums are never pending.

A `package.json` is written again in one other case: a finished package that doesn't say where it starts, how many pictures and
how many lines it has gets these numbers, measured in its own files, and nothing else of the record changes ("What a package
says of itself" below).

The checksums file therefore never lists `.complete`, `package.json` or itself — each holds the hash
of the link below it — and it never lists the originals, which their source records' fixity covers
and which may be deleted later. A version that has no package yet has no checksums file, and its
`version.json` is covered from the moment its package completes. **Projections are not covered, on
purpose**: `metadata.json` and `person.json` are replaced whole, so a checksum written with one would
be wrong after the next, and every image is named by the hash of its own bytes, so its name is its
check.

**A subtitle attached later is no file of the package.** A subtitle made for a title after its
package completed — from its audio, from another of its subtitles, or found elsewhere — is attached
to the version that plays (katalog-manager's `POST /api/library/items/{id}/subtitles`): its file goes
into that version's `subs/` beside the package's own, as `attached-<sha256>.<lang>[.forced][.sdh].vtt`,
`<sha256>` the hex sha256 of its bytes and `<lang>` its BCP 47 tag in lower case (`de`, `zh-hans`),
and a new version of the same file gets a copy. The package's records are never written again for it:
`checksums.sha256` does not list it, and `package.json` neither counts nor names it, so a version's
chain holds with it beside the package, pending or closed, and its name is its check, as an image's is
— a full verification holds its bytes to the hash it names. How it was made, who attached it and when,
no record holds: its row in the catalog does. A file so named anywhere else — deeper in `subs/`, in
another folder of the package, in an extra — is any other file, and one the checksums list is a file
of the chain. A title whose file was taken in before anything packaged it — its version holds its
original alone, and the title plays from it — takes a subtitle the same way: it goes into the `subs/`
of the version taken in, which then holds the attached subtitles and nothing else, no package and
nothing unfinished, and the package added to the version later goes in beside them.

An extra is written whole, in one step, and keeps its original for as long as it exists — no event
deletes part of one — so its checksums list the originals too, unlike a version's. A packaged extra
closes the same chain a version does, `.complete` → `package.json` → `checksums.sha256` →
`extra.json`, the originals and every package file, and the checksums never list the two links
above them. Whether an extra is finished is told by its folder alone:

| The folder holds | It is |
|---|---|
| `.complete`, naming its `package.json` | finished, packaged |
| `checksums.sha256`, and no `package.json`, no `.complete`, no `hls/ subs/ trickplay/` | finished, the original only: the checksums file is written last, after the record and the originals, so it is the completion signal |
| `hls/ subs/ trickplay/` but no `.complete` | a package that never finished, which the sweep collects |
| no `checksums.sha256` and no package | an extra whose writer has not finished it: neither the database nor a rebuild uses it, and the sweep leaves it to the writer |

Because the checksums are written once, an extra kept only as its original is never packaged in
place. **Packaging it later is a new extra folder and an `extra-removed` event for the old one**:
every reader ignores the old folder from then on, and the sweep collects it once the removal is
older than its grace period. The example movie's trailer came to have its package that way.

### Applying events

The records describe things that cannot change, so a reader — a rebuild, a verify, a player's
catalog — reads an item's records first and then applies its `events/` in order of `at`, earliest
first. Five kinds, and what each one changes:

| Kind | Effect |
|---|---|
| `original-deleted` | The originals it names are gone from the version folder: the source it names, or all of them when it names none (one dated 2026-11-16 or later names its source: below). Once none is left, that version's package is the only copy of it — canonical, whatever `role` its record was written with — and everything the package failed to carry is permanent. A source's original is gone whichever version folder kept it, so a re-package's subtitles made from the source's copies stand for the catalog's rows from then on. For a version that never kept the original in its folder — as a platform wrote every version before 2026-10-08 — the original was deleted outside the record, and the event always names its source. |
| `version-removed` | The version is no longer part of the item. Ignore its folder even when it is still on storage: its package is not playable, and nothing but the item's events may point at it. The events that name it — the deletion of its original, the supersession of its package — are its history and stay as they were once its folder is gone, naming it by its `versionId`, or its package by the `packageId` an event of the item names beside it: this event is the record of where it went. One among another item's events removes nothing. |
| `package-superseded` | The package it names is no longer the one to use; the package under `supersededBy` is authoritative for its version from that moment. The superseded folder stays exactly as it was. |
| `extra-removed` | The extra its `extraId` names is no longer part of the item. Ignore its folder even when it is still on storage: it is not listed, not played, and nothing may point at it. The sweep collects a folder still there. |
| `note` | Nothing. It is something a person recorded that no other record holds; it may name an extra by its `extraId`. |

The **deletion gate** — what deleting a version's originals would cost — is not recorded anywhere.
A reader computes it (`version_gate` of `libv2_records.py`) as what the version's sources are minus what
its package carries: the first from the source records' streams and the probes kept beside them, the
second from the package's renditions, subtitles and fonts. The `essence` either record states is held
to that and never taken for it. So the gate stays right however often the version is re-packaged, and
a version with an original and nothing packaged can still answer it. The only fact is a person's
answer: `accepted` on an `original-deleted` event, named in essence terms (`surround`,
`maxAudioChannels`, `subtitleLanguages:en`). It is a subset of the gate, and from 2026-12-23 on it names
every loss, or the original stays. Some names are nobody's to accept: `closedCaptions` and `interlaced`
(ADR-0015), `package` — no package that is whole, current and hashed stands for the original —,
`records` — a record can't be read, or contradicts its probe or itself —, `duration` — the package
is not as long as the original, or doesn't say so —, `copiedPicture` — its picture is no encode of a
known encoder, and nothing proves a copy whole —, `sources` — it is not known to be made of every
original of its version, or its picture not of their film —, `soundStart` — a sound is not known to
start where the original has it — and `pictures` — it is not known to have every picture.

What the original has is the probe's word, so the gate asks whether the probe can say it (`probe_unsure`), and holds the
original on `records` where it can't: it holds an error; it lists other than as many streams as it counts (`nb_streams`);
or its record doesn't say that an ffprobe of 7.1 or later wrote it (`probe.version`), as an older one has no word for
object sound or a second view and lists neither. What the probe doesn't tell is lost by the name of what it may be: HDR10
metadata of a picture in PQ (`hdr10Metadata`), which may lie in the stream alone, until every rendition in PQ says that it has
it; whether a sound is lossless, of a codec on neither list (`losslessAudio`); the range of a picture that names no
transfer, and primaries or a matrix of another range than SDR (`videoRange`). And what it tells and no package keeps has a
name too: `pictureMetadata`, side data of the picture that is on no list (`PICTURE_SIDE_DATA`), as a crop, a sphere or another
maker's metadata of its light; `alpha`, a transparent picture; `programs`, a file of more than one programme; and `chroma`,
more colour detail than 4:2:0 holds (4:2:2, 4:4:4, 4:1:1, 4:4:0, RGB), by the original's `pix_fmt`, or a `pix_fmt` that
doesn't say (`CHROMA_HELD`). No record of a package states the sampling of its rendition, and every encode is 4:2:0, so such
an original is named whatever its package says. Grey has no colour to lose.

The picture's rate is held to the original's (`frameRate`, `top_step_of`). Where the probe's `avg_frame_rate` and
`r_frame_rate` agree within one part in 10,000, the top rendition has the average, within as much. Where `r_frame_rate` is
above the average by more, the original's rate varies, and a package at the average may have fewer pictures than its fastest
part: the top rendition has `r_frame_rate` then, and a faster one is named too. Where `r_frame_rate` is below the average by
more, the pictures come faster somewhere than `ffprobe` saw at the start, and no rate is known that keeps them: `frameRate` is
named whatever the package has. Such a file is of one rate all the same where the average holds no more than one picture more
than `r_frame_rate` does in the length of the stream (its `duration`): a last picture that lasts shorter than the others, and
times rounded to milliseconds, leave that much in a short file. A probe that says no `r_frame_rate` doesn't tell that the rate
is one, and `frameRate` is named. MPEG-1 alone has an `r_frame_rate` of twice its rate in a transport and a program stream,
the rate of its fields: exactly twice the average is one rate there, and for no other codec. So a contrived MPEG-1 stream
whose times run at twice its header's rate and later below it, at that rate on average, passes for one of one rate.

Two things a scan of the packets tells beside the probe. A probe may give the colours a container writes, and the stream may say
others, so the scan keeps what the first decoded frame says of its colours and its side data (`firstFrame`): the wider range of
the two counts. A range one of them leaves open, as above, is not known (`videoRange`), unless the other names PQ or HLG. A
transfer on no list in either, PQ in one and HLG in the other, or no `firstFrame` at all is not known, whatever else is said.
Which of the two a probe gives goes by ffprobe's release (of H.264 in Matroska 9.0 gives the container's, 8.0 the stream's);
where it gives the stream's, nothing tells that the container says another range. HDR10 metadata, Dolby Vision, HDR10+, a
second view and side data on no list (`FRAME_SIDE_DATA`) are lost by their names where the frame alone has them. And a Matroska file may hold more chapters than its probe lists: those of a second edition, those in a chapter, the
second of two at one time. The scan counts them (`chapters`), and another number than the probe's, or none, is a loss by the name
`chapters`, which a person may accept.

A package of the right length may still have its sound out of step, a hole in its picture or a subtitle without its lines.
So it says three numbers of itself (how each is measured: "What a package says of itself" below), and the gate holds each to
what is known of the original. A package that doesn't say one keeps its original, and the reason names the number:

| Number | Held to | Left to it, and why |
|---|---|---|
| `startMs` of the top picture and of every rendition of a sound: `soundStart` | The sound starts as long after the picture as in the original, by the scan of its packets (`starts`), never by its probe. It is held to that twice, with the samples the original's codec put in front of the sound (`priming`) and without them, and has to be in step both times | 50 ms, either way, each time. Whether a package was made with those samples or without goes by the release of ffmpeg that read the original, so a right one is off by all of them in one of the two (AAC 21 ms at 48 kHz, 43 at 24 kHz, HE-AAC 44 at 48 kHz), and each side is rounded; 50 ms is just above that. How far off a sound may be is told below the table. 50 ms is about one picture of a film (42 ms). A start that counts the delay of B pictures on one side alone is two pictures off as a rule, so whether it is seen goes by the rate: 83 ms at 24 a second, 80 at 25 and 67 at 29.97 are named, 40 at 50 and 33 at 60 are not. A film that starts late as a whole is one in step: only the distance counts, and where the package's clock starts doesn't |
| `pictures` of the top picture: `pictures` | Not fewer than the packets a read-through of the original counted (`scan.verified`), less its `leading` ones, which no decoder gives, times the package's rate over the original's where that is lower (an accepted `frameRate`). Not more than those, or than the original's length and the plan's end tolerance hold at the package's rate | 2 for each original, either way: a picture at its first or last end that one decoder gives and another doesn't. More are allowed up to the length, as a gap is filled with held pictures, a last picture is held, and a varying rate is made even |
| `cues` and `emptyCues` of a subtitle: `subtitleCues:<index>` | `cues` is not under the events the scan counted in the stream (`subtitles`); pictures as pictures, clear events counted on both sides; of a styled stream its script (`styled.cues`, `styled.emptyCues`), not the WebVTT copy. Of several renditions of a stream one is enough | None fewer. More are none lost: a conversion may split a line. Of text, a script too, 2 cues or 2 % may have nothing left (a tag or a space alone is a line of the original too), and never all of them. A stream without an event asks for nothing |

`soundStart` and `pictures` are nobody's to accept, as `duration` isn't: a film out of step or with a hole is no whole one. The lines of
a subtitle are a loss a person may accept, as the subtitle itself is. Where the scan can't count the lines (a transport
stream has several packets for one picture, teletext sends its pages over and over, a container other than Matroska and MP4 is
not known to have one line in a packet), they are not known and named. A
subtitle made from a file beside the original is of no stream, and isn't asked. Of several originals in one package, a later
one's sound starts at a place no record says, so `soundStart` keeps such originals.

**How far out of step a sound may be** goes by how long the samples are that its codec put in front of it in the original. Both
readings are held to 50 ms, so what they are apart is taken from what is left, on the late side:

| The original's sound | The samples in front of it | What goes, against its place behind them |
|---|---|---|
| none | 0 ms | -50 to 50 ms |
| AC-3 and E-AC-3 48 kHz | 5 ms | -50 to 45 ms |
| AAC 48 kHz | 21 ms | -50 to 29 ms |
| AAC 24 kHz | 43 ms | -50 to 7 ms |
| HE-AAC 48 kHz | 44 ms | -50 to 6 ms |
| HE-AAC 24 kHz | 88 ms | -50 to -38 ms |

A right package starts the sound at 0 of that column, or as many ms before it as the samples last. Where more than 50 ms of them lie in
front of a sound, **a right package always keeps its original**. Those are

- HE-AAC at 24 kHz (88 ms), 32 kHz (66 ms) and 22.05 kHz (96 ms), and HE-AAC at 48 kHz in an MP4 whose writer put 88 ms there, as macOS's own does;
- AAC-LC at 16 kHz (64 ms) and MP3 at 16 kHz (69 ms);
- the sound of an MP4 that was cut without an encode, where the edit list hides more than 50 ms of it: what it hides counts as such samples.

A transport stream, an AVI and an MP4 without an edit list have no word for them, so they count as none, and what goes there is 50 ms either way of
the first packet: of AAC at 48 kHz, 21 ms of which are no sound yet, -71 to 29 ms against the sound's place behind them.

A probe's `start_time` says nothing of where a sound starts. One release of `ffprobe` takes the samples in front of a Matroska file's
sound off it and another doesn't (9.0 does, 7.1 and 8.0 don't), and it reads the first few MB of a file (or its first seconds), and
gives a stream it met no packet of there the start of the file: a sound 0.5 s behind a picture of 80 Mbit/s, or 7 s behind any, has the
picture's own in a Matroska file and a transport stream, in 7.1 as in 9.0. So the scan of the packets takes the starts (`starts`) from the listing that
goes through the whole file. A start it can't tell, and a stream it leaves out, is not known: `soundStart`, and the original stays. A scan of an older
form has neither the starts nor the lines and counts as no scan: `closedCaptions` keeps the original until a new one is made.

An original in fields, one whose frames were telecined and one whose clock jumps are kept before any of this
(`interlaced`), so the pictures an inverse telecine drops or a deinterlacer adds are never compared. Where no read-through
proves an original's frames whole, there is no number to hold `pictures` to, and `interlaced` keeps it.

The gate is only as true as the numbers of the streams. The packager finds a rendition's stream by its place among those
of its kind and codec in the encode it packages, which keeps the original's order, and writes that stream's index in the
original (`sourceStreamIndex`); nothing in a record proves that the sound or the text in it is that stream's.

The gate reads no file, and what it went by may be hours old. Whoever deletes an original asks
`deletion_problems` right before it, and deletes only where it answers with nothing:

- the original, opened, is still the file that was read: every byte of it, read again, makes the `sha256` of
  the scan the gate went by (`still_the_file`). It is always read: a file written over in its place whose time
  was set back has the same inode, size and time;
- the package that stands for it is still there and whole: `package.json` is the record the gate was asked
  with, and every file its checksums list is in the folder with the bytes it was hashed with
  (`chain_problems` with `full`). A segment lost since then would be lost with the original. An original the
  version keeps in its own folder is none of these files, as its checksums don't list it, and that is no
  reason to keep it; where they do list one, it is held to them;
- the file to delete is an original's: a file of the version's folder is refused, by whatever name it is given
  (`of_package`), but one at its top that `version.json` names among its `originalFiles`;
- the checksums list what `package.json` names (`files_lacking`), as they are whole round a package without its
  sound, too: the file of every subtitle, of a VobSub both, its script; every font; the master playlist, the
  thumbnails and each trailer's manifest; and what each rendition's folder (`dir`, a subtitle's `hls`) is made of. No
  two of them are one folder or one file. A subtitle's file alone may be empty, as one of a stream without a cue is;
- each rendition's `playlist.m3u8` is that of a whole one (`playlist_lacks`): it begins with `#EXTM3U` and ends with
  `#EXT-X-ENDLIST`, has a duration above 0 before each segment, names none twice, and every file it names, an init
  too, lies in its own folder, is listed and is not empty. Of a picture and of a sound it has as many segments as the
  record says, and an init before the first, and each of those is boxes of an MP4 from its first byte to its last. A
  line that is none of these, no comment and none of `PLAYLIST_LINE` keeps the original: a range of bytes, a segment
  missing or skipped, a key, a list of key frames or of renditions. The packager's muxer writes none of them.
  Whatever else lies in the folder stands for none of them;
- the durations of that playlist's segments come together to the length the record gives the rendition (`durationMs`), of
  every picture and every sound, the lower qualities too (`playlist_short`). A package that stopped half way
  through its film and says it is whole passes everything else. A sum may be shorter by 0.5 s (the plan's `endTolerance`) and
  half a millisecond for each segment, as each duration is written to the millisecond. A shorter one, and a rendition whose record gives no length above 0, keep the original, and
  both lengths are named. A sum that is longer keeps nothing, and a subtitle is not asked, as its record gives no length: its
  cues may end long before or behind the film. A list of key frames (`iframes.m3u8`) is no rendition's playlist and is not
  read. The durations are the playlist's word: how long the pictures in a segment really are is not read. A writer takes
  `durationMs` from the playlist too: the first segment of a sound may hold some of before the film, which its init's edit list hides
  and the playlist doesn't count;
- nothing in the folder is a symbolic link, and neither is the folder (`links_in`): what one leads to is read
  and hashed as any file, and may be the original that goes. Links above the folder are the library's own
  business, and a hard link keeps its bytes.

**What the gate does not compare**, on purpose, and so never names. Everything else a package has less of is a key of
its own, or keeps the original:

| Left out | Why |
|---|---|
| how good the picture and the sound are, their codec and bitrate | A package is an encode, and smaller than its original by design. That it is one, of a known encoder, is asked (`copiedPicture`) |
| colours, but for range, depth and sampling | The primaries and the matrix are the encoder's to keep, and no record of a rendition states them |
| the colour sampling of a rendition | No record states it. An original of more than 4:2:0 is named whatever the package holds (`chroma`) |
| a variable rate that the probe doesn't show | `frameRate` asks how the probe's `avg_frame_rate` and `r_frame_rate` stand to each other. An MP4 that gets slower or faster later is named where the two differ by more than one part in 10,000. It passes where faster pictures leave the average within that of `r_frame_rate` (about 1.08 s of 50 a second in 3 hours of 25), where they are no more than one picture more (which is more than that only in a file of under 10,000 pictures), and where faster and slower stretches cancel out in the average. A Matroska file's header gives one rate as both, and a transport stream may give both alike (one of 50 a second and then 25 does). What holds such a file is the count of its pictures against its length, within a frame and 0.5 s (`interlaced`: no read-through proves it); a faster stretch that adds no more pictures than a frame and 0.5 s hold at that rate is not seen |
| metadata of a scene's light behind the first frame, but for HDR10+ | No probe lists it, and one frame is decoded. What the probe or that frame has is asked (`pictureMetadata`) |
| what a picture's HDR10 metadata says | Only that the package has it is asked (`hdr10Metadata`). No record of a rendition states its values, so other ones than the original's are not seen |
| a range that changes behind the first frame | One frame is decoded, and it stands for the picture |
| a picture turned by its display matrix | A package may have turned the picture or lost the mark; no field tells which |
| a rung below the top one | Nothing is lost with it that the top one has |
| a track's title and flags | The source record keeps them, and the probe beside it |
| the times and titles of the chapters | They are in the version's record; that it has as many as the originals is asked (`chapters`) |
| whether the numbers a package says of itself are right | `startMs`, `pictures`, `cues` and `emptyCues` are its writer's word, as `durationMs` is; no segment is counted again before a deletion |
| a sound behind its start | One that drifts out of step later, and one that has a hole which its segments' durations cover, start and end where they should. No scan counts the sound's packets |
| a sound that is out of step by 50 ms or less | It can't be told from the samples a codec puts in front of it. The 50 ms count from the sound's place behind those samples, and late by less, where the original's container states them; where it has no word for them (a transport stream, an AVI, an MP4 without an edit list) they count from its first packet, so a sound may be early by as much more as they last ("The deletion gate"). At 50 pictures a second and more, that is a sound off by the delay of two B pictures too |
| which pictures are there | Their number is asked. A picture held in place of one that is lost, up to 2 lost ones, and the leading ones (16 at most) are not seen |
| where a rung below the top one starts, and how many pictures it has | The top one stands for the picture. Each rung has its length held to the playlist |
| what a subtitle's lines say, and when | Their number is asked, and that they aren't empty. A text cut short, in a wrong alphabet or at a wrong time is not seen |
| the lines of a subtitle's HLS copy, and of the WebVTT copy of a styled one | The first is made from the subtitle's file, and the second is a stand-in for the script, which is asked |
| the lines of a subtitle made from a file beside the original | The source folder keeps that file |
| whether a sound's own tag of its length is out of date | It is what the file says; a sound that says nothing is as long as the file |
| what lies in a stream, or in a cluster or an AVI's list of data, and no probe tells | A reader skips it, so nothing says what it was. What lies outside of them is asked (`contents_end`) |
| a picture of 10 bits of which neither the probe nor the first frame names a transfer, primaries or a matrix | Most of them are SDR, and nothing in the file says otherwise |
| a void in a cluster, of whatever size it states | It is in the cluster, so nothing says what it was: a film of any size there goes |
| null packets of an MPEG transport stream | They fill it up to its rate, and there may be as many as packets of the film. What lies in them is not read |
| ffprobe's stream groups | They say how streams belong together, as the tiles of one picture or the parts of one sound. Each stream is asked by itself |
| what lies beside the samples of an IMA ADPCM sound in QuickTime | Its table of sizes may give another size than its description, and so name more of the data than the sound has. Those bytes count as the sound's |
| an alpha layer of HEVC, to an ffprobe of 7.1 | It has no word for one, and the picture's `pix_fmt` is that of the layer below. A later one may list it |
| side data of a sound | Its loudness and the samples to skip at its ends: the encode has its own |
| whether `segments` and `targetDuration` make `durationMs` | The gate reads no file. Right before a deletion the playlist is held to both the number and the length (`playlist_lacks`) |
| whether another package has taken the version's place | Whoever deletes asks with the package that stands for the version now |

Validate a tree (the schemas plus the rules that span files: ids match their folders, no media
outside a version or extra folder, every write-once folder's checksums cover exactly its records and
each version's chain holds, a subtitle attached to a version later lies beside its package and
outside the chain, its bytes with `--check-checksums` the ones its name says, `package.json` exists
exactly when `.complete` does — a version taken in holds its original alone, and the subtitles
attached to it since — images are named by their own hash, events reference records that exist —
or a version a `version-removed` event of the same item removed, and its package — and a deletion
accepts no more than the gate its records compute, episodes do not contradict their own numbering, a
source's `covers` lists its holder first and the episodes after it in episode order — a movie's file
covers none — and an episode whose projection names a holder follows it in its season, keeps no source
or version of its own, is listed by a source of the holder and plays and labels only the holder's
versions, the one it plays made from a source that covers it, while the holder's `episodeEnd` is where
the last episode it covers sits — a covers entry no projection agrees with, an `episodeEnd` no covered
episode explains and a holder whose file has no source yet are notes — a
person folder holds its record and the images it lists, at most one image of a kind is primary — in
a series one per kind and season — extras sit under a movie or a series and never an episode, an
extra's checksums list `extra.json` and every file beside it and its `originals` describe exactly
its `originalFiles` — with `--check-media` at the size and `qh1` they record — its package carries
no trailers, only a series' extra names a season and only one the series lists, `library.extras`
names extras that are there, and the folder of an extra an `extra-removed` event retired is ignored,
gone or not; a 5.1 companion says what its track is for, an audio rendition is in a group the HLS
layout names and a subtitle made from a sidecar names one its version's source keeps; `packagedFrom`
is only on a packaged extra that keeps no original; a deletion of an original a version never kept
names its source; a source record without its file's fixity says why, and no version keeps such an
original; no record names a file as it arrived — a source's `file.name`, every `originalFiles` and
every `packagedFrom` name is `original.<ext>` or `original-<n>.<ext>`, a source's sidecars are
subtitle copies named `subtitle-<n>.<lang>[.forced][.sdh].<ext>` without `originalName`, no source
has an `origin`, no record keeps a container title tag, and a probe names its file as its record
does and keeps no title tag either; the projection's reference ids are of its type; `.work/` and
every dot-entry at the root are not looked at, and the folders of the store before the library —
`media/`, `packages/`, `extras/`, `incoming/` — are a note until the migration's cleanup moves them
aside):

```sh
pip install "jsonschema[format-nongpl]>=4.23" referencing
python tools/validate-library-v2.py <root-with-movies-and-series>
python tools/validate-library-v2.py --check-media <root>      # also the bytes the records name
python tools/validate-library-v2.py --check-checksums <root>  # also hash every package file
python tools/test-validate-library-v2.py                      # prove it rejects broken trees
python tools/make-library-v2-examples.py                      # regenerate library/v2/examples
```

### What a package says of itself

`startMs`, `pictures`, `cues` and `emptyCues` are optional in `package.schema.json`, and a record without them is as valid as it
was. A packager writes them into its manifest under the same names, on the same entries, and `libv2_records.py` takes them over
into `package.json`. Each is **measured in the files the package lists**, after they are written: never computed from the
original, from its probe or from what the encoder was asked to do, as the gate would then hold the original to itself.

| Field, in `package.json` | What it is | Measured |
|---|---|---|
| `renditions.video[].startMs` | When the first shown picture is presented | The lowest presentation time of a sample of the first segment that the edit list doesn't hide: the `tfdt` base time and the sample's composition offset, less the edit's `media_time`, over the track's timescale, plus the length of an empty edit before it. A sample the edit begins inside starts with the edit: below |
| `renditions.audio[].startMs`, `renditions.audioSurround[].startMs` | When the first sample of the original's sound is heard | The same, and behind it the samples the encoder put in front of the sound, where no edit list hides them: 1024 of ffmpeg's AAC-LC, 256 of its AC-3 and E-AC-3, 0 of a sound that was copied. Another encoder's own number, or none and the field left out |
| `renditions.video[].pictures` | How many pictures it shows | The samples of every segment its playlist lists (the `trun` counts of the video track), less those the edit list hides whole |
| `subtitles[].cues` | How many lines or pictures its file has | WebVTT: its timing lines. PGS: its display sets, the ones that clear the screen too. VobSub: the entries of its `.idx` |
| `subtitles[].emptyCues` | How many of a text's cues show nothing | Those with nothing left once the tags and all white space, a no-break space (`&nbsp;`) too, are taken away. Left out of pictures |
| `subtitles[].styled.cues` | How many events the script has | Its `Dialogue:` lines. `Comment:` lines don't count |
| `subtitles[].styled.emptyCues` | How many of those events show nothing | Those whose text, the last field of the line, has nothing left once every override block (`{...}`), `\N`, `\n` and `\h`, and all white space are taken away. A drawing's commands are something |

- **A sample the edit begins inside** is shown from there on, so it **starts with the edit**, not at its own time and not where the
  next whole one does. The edit list hides a sample only where the sample ends at the edit's `media_time` or before it. Example, a
  sound of AC-3 or E-AC-3 at 48 kHz whose `tfdt` is 0: an edit of 256 samples and frames of 1536 samples give a `startMs` of 0, not
  27 (the next frame, 1280 samples on) and not -5 (the frame's own time, 256 samples before). Behind an empty edit of 500 ms it is 500. The 256 samples are
  the encoder's own, and the edit hides them, so nothing is added for them. A picture the edit begins inside is one of `pictures`.
- **Rounding**: times to the nearest whole millisecond, once, at the end; reckoned in the timescale until then. A time before
  the clock's 0 is written as it is, below 0, and never set to 0.
- **One clock**: a picture and its sounds are measured the same way. A packager that moves all of them by one offset moves both
  numbers, and nothing changes for the gate.
- **What can't be measured is left out**: a box that can't be read, a segment missing, an encoder whose priming isn't known, a
  form of subtitle not named here. Never 0, never a guess, never the original's number: 0 cues says that the file was read and
  has none. The original stays then, with the number named.
- **Every rendition**, the lower rungs and each sound of a language too. The gate asks the top picture and every rendition of a sound.
- `durationMs` stays as it is.

**A finished package gets the numbers without an encode.** All of them are in the files it has, so a writer reads those and
writes the record once more. This and the pending checksums above are the only cases in which a `package.json` is written again:

1. Take only a package that is whole and current: `.complete` names the hash of its `package.json`, that names the hash of its
   `checksums.sha256`, its `state` is `complete`, and its checksums aren't pending. Anything else is left alone.
2. Read what the numbers are measured in - each rendition's playlist, its init, the boxes of its segments (`moof`; the media
   data isn't needed), each subtitle's file and script. A file read whole is held to its line in `checksums.sha256`, and one
   that differs ends it: the package is damaged, and it gets no numbers. A segment of which only the boxes were read isn't proven
   by that; `deletion_problems` holds every byte to its hash before an original goes.
3. Write `package.json` again with the fields of the table added, and nothing else changed: not a key, not a value, not
   `createdAt`, not the checksums' hash. A field that is there already stays; where the measured number is another one, stop and
   report it.
4. Write it as a new file beside it, flush it, rename it over `package.json`, and then do the same with `.complete`, holding the
   hash of the new one. `checksums.sha256` is not touched: it lists neither.

A run that stops between the two renames leaves a `.complete` that doesn't name its `package.json`: the chain doesn't hold, so the
original stays, and the validator names it. The next run finishes it, but only by a journal of its own that says which
`package.json` it wrote, as `library-v2-fill-checksums.py` does; without one it can't tell its own write from a damaged record. A
second run over a finished package changes nothing. A reader that keeps a verdict by the hash of `package.json` asks again.

The original's side needs nothing from the packager: the pictures were counted by the read-through (`scan.verified`), and the scan that is
made when a deletion is considered says the rest.

### What a scan says of the streams

A complete scan of form 5 has two lists beside what it said before, **always both**, `[]` where the file has no such stream:

| Key | One entry for | What it says |
|---|---|---|
| `starts`: `[{index, at, priming}]` | the film's picture and every sound of the probe | `at`: when it starts, in seconds on the file's own timeline, rounded to a thousandth, `null` where no packet tells it. `priming`: how long the samples are that a sound's codec put in front of it, in seconds, rounded to a thousandth, not counted in `at`; 0 of the picture; `null` where it can't be told |
| `subtitles`: `[{index, events}]` | every subtitle stream of the probe | How many of its packets hold a line or a picture, `null` where packets are no lines: any container but Matroska and MP4, and teletext |

- **The picture** starts at the presentation time of its first keyframe, as no decoder gives what lies before it. **A sound** starts at the
  presentation time of its first packet, which every release of ffprobe says alike. First is first in the file, not the lowest time. Where the
  container keeps no presentation time (an AVI's picture) the decoding time counts; neither, or no packet at all, is `null`.
- **The samples in front of a sound** are read in one place for each container, the one where the releases 7.1.5, 8.0.1 and 9.0.2 give the same
  number, and each place counts in a unit of its own:
  - a Matroska file's: the stream's `initial_padding` in the probe, over its `sample_rate` (its packet's `skip_samples` are there in 9.0 and not in 7.1 and 8.0);
  - an MP4's: the `skip_samples` of its first packet, none being 0, times the stream's `time_base`, the whole fraction and not only its lower
    number (its `initial_padding` is 0 in 7.1 and 8.0 and not in 9.0). They count in **the track's timescale, not in the `sample_rate`**: an HE-AAC sound of
    48 kHz may count in 1/24000, and 2112 of them are 88 ms then, not 44;
  - any other container has no word for them: 0.

  Compared on files of AAC, HE-AAC, AC-3, E-AC-3, Opus, MP3 and FLAC. A Matroska sound whose probe has no `initial_padding` or no `sample_rate`, and an MP4's
  samples without a `time_base` that is a fraction above 0, are `null`.
- **One listing gives all of it**, that of the second reader (`packets_again`): `ffprobe -show_entries
  packet=stream_index,pts_time,dts_time,size,pos,flags` over every stream, where it listed the picture alone of a file without
  a subtitle. The file isn't read once more: a Matroska file's and a transport stream's demuxer goes through every block anyway. What it costs is lines: a
  sound of AC-3 has 112,500 packets an hour, one of TrueHD 4.3 million, about 30 s of a processor for `ffprobe` to write.
- **Of an MP4** that listing passes over the edit lists, as the scan reads what they hide too, and so gives the times before them. Its starts are read apart
  (`first_shown`), a few packets of each stream by the sample tables: a sound's first one, and of the picture as many as `firstFrame` names (48, then 480) until one is there
  that the edit list doesn't hide (no `D` in its flags) and 16 more behind it, or the file has no more; the lowest time of those is meant. A keyframe that is
  shown is enough by itself. Where 480 packets don't have 16 behind it, `at` is `null`: a picture shown before that one may follow. Such a read that fails leaves the scan not complete.
- A line of the listing that is no packet, of whichever stream, leaves the scan not complete, as before.

### Writing and reading a tree

These tools put the record on storage, read it back and keep it. They are plain standard-library
Python 3.11 and need no network, so they run where the share is mounted — piped into a pod if that
is the only place it is reachable (`oc exec -i deploy/packager -- python3 - <args> < tool.py`). The
database export they read is produced on the client side, so nothing needs a driver or a credential.
`library-v2-from-catalog.py` writes its source, version, package and extra records with
`libv2_records.py`, the module the packager vendors byte for byte so that both write the same
records and give files the same names, and `library-v2-neutral-names.py` takes the names from it;
each finds the module beside it, and is piped behind it:
`cat tools/libv2_records.py tools/library-v2-from-catalog.py | oc exec -i deploy/packager -- python3 - <args>`.

```sh
# a catalog's rows, its package store and its originals become item folders, and its people folders
python tools/library-v2-from-catalog.py --export catalog.json --packages /…/packages \
       --media /…/media --out /…/library [--items id,id] [--media-mode copy|move|none] [--dry-run]

# only the people, into a tree written earlier: no item record is touched
python tools/library-v2-from-catalog.py --export catalog.json --out /…/library --people-only [--dry-run]

# only the projections of what the tree holds, after the database changed: no record is touched
python tools/library-v2-from-catalog.py --export catalog.json --out /…/library --projections-only [--dry-run]

# the platform's library staged from the store before it, for katalog-manager to adopt: nothing else is written
python tools/library-v2-from-catalog.py --platform --export catalog.json --root /var/lib/katalog --run 2026-10-07a \
       [--shard aa] [--dry-run]

# v1 item folders (manifest.json + metadata/) become v2 records, in place or into a new tree
python tools/library-v2-from-v1.py --in /…/library --in-place [--dry-run]

# the catalog contents a tree implies, with its events applied, and both directions against an export
python tools/library-v2-rebuild.py /…/library --out rows.json [--compare catalog.json [--subset] [--arrivals-root /…/.work]]

# the checks that must run where the files are: they need no jsonschema
python tools/library-v2-media-check.py /…/library [--checksums]

# a tree written before 2026-10-02 (b), brought to the layout in which every record proves itself
python tools/library-v2-upgrade.py /…/library [--dry-run] [--verbose]

# a tree written before 2026-10-08, given the names the library gives its files: listed, and with --apply made
python tools/library-v2-neutral-names.py /…/library [--apply] [--run neutral-names] [--verbose]

# what a writer left behind that the records prove is garbage: listed, and with --apply removed
python tools/library-v2-sweep.py /…/library [--export catalog.json] [--grace 24h] [--apply] [--quarantine DIR] [--verbose]

python tools/test-library-v2-tools.py   # prove every one of them does what it says
```

`library-v2-upgrade.py` moves each `sources/<id>.json` and `events/<…>.json` into a folder of its own,
writes every write-once folder's checksums, and closes each finished version's chain; it changes no
record's content, reads no media — a package file's digest is carried forward from the checksums the
packager wrote, so a file that changed since stays caught — and leaves anything that contradicts its
records exactly as it was, as a conflict it reports. A run stopped anywhere is finished by the next,
and a second run changes nothing. It writes no `people/`: `library-v2-from-catalog.py --people-only`
adds those to an upgraded tree. It leaves every `extras/` folder as it is: there is nothing to
migrate, because an extra was only ever written in the layout in which it proves itself.

`library-v2-neutral-names.py` gives a tree written before 2026-10-08 the names the library gives its
files, and changes nothing else. It renames each original a version or an extra keeps to
`original.<ext>` and each subtitle copy a source keeps to `subtitle-<n>.<lang>[.forced][.sdh].<ext>`,
and takes every other copy — NFO text, an image — out of the record into the run's folder; it rewrites
the records that name them: a source's `file.name`, without `origin`, `originalName` or a container
title tag, its probe without the path it read and without the title tag, `originalFiles`, `originals`
and `packagedFrom`, edition evidence that held a file or folder name, and the `fromSidecar` of a
subtitle made from a renamed copy; and it closes every chain again over the records that changed — a
package file's digest is carried forward, never computed again, and an original is renamed, never
read. A folder whose records contradict it is a conflict it reports and leaves, its whole item with
it. A dry run, the default, lists every change; `--apply` journals them under
`.work/migration/<run>/` — the item's plan before anything moves, each step as it is done, the bytes
of every file it rewrote as they were and as they are — so a run stopped anywhere is finished by the
next, and a second run changes nothing. It does not take an original that waits in `.work/incoming/`
into its version folder, nor change the database: a row that names a renamed file by its old path is
pointed at the new one by its owner, from the journal.

The catalog export carries, beside its items, a top-level `people` list, and
`library-v2-from-catalog.py` maps every field of it into `person.json`, `--people-only` included:

```json
{ "people": [ { "id": "…", "name": "…", "sortName": "…", "alsoKnownAs": ["…"],
                "birthDate": "…", "deathDate": "…", "birthPlace": "…", "biography": { "<lang>": "…" },
                "externalIds": { "tmdbPerson": "…", "imdb": "nm…" }, "knownForDepartment": "…",
                "metadataLocked": false, "lockedFields": ["…"], "fieldOrigins": { "<field>": "tmdb" },
                "tmdbFetchedAt": "…", "tmdbChangedAt": "…", "modifiedAt": "…",
                "artwork": [ { "kind": "profile", "contentType": "…", "base64": "…", "sha256": "…",
                               "width": 0, "height": 0, "isPrimary": true, "sourcePath": "/….jpg",
                               "fetchedAt": "…" } ] } ] }
```

`modifiedAt` becomes `databaseUpdatedAt`, `tmdbFetchedAt` and `tmdbChangedAt` become `sources.tmdb`
(only with a `tmdbFetchedAt`: a source entry says when it was fetched), `lockedFields` joins
`metadataLocked` in `curation`, and `fieldOrigins` is the database's own record, in place of the
catalog's. Each portrait is named by its own content, whose bytes decide its type and size whatever
the row says; it is `primary` where `isPrimary` says so — at most one, the first the export lists —
and its `origin` is TMDB with the `sourcePath` it was fetched from, or the catalog when the row names
no path. An item's images are mapped the same way. An item row's `modifiedAt`
becomes its `metadata.json`'s `databaseUpdatedAt`, and `sources.tmdb` is written when the row carries
`tmdbFetchedAt`, which items do not yet. A person the list holds by id and name alone — or whom only
a credit names, in a catalog without the list — is a valid record with nothing else in it, and what
the export does not carry, or holds wrongly, is left out with a note rather than guessed.

An item row's `people` are its credits, and become the credits of its `metadata.json`:

```json
{ "people": [ { "personId": "…", "name": "…", "role": "writer", "job": "Story, Teleplay",
                "character": null, "order": 0, "episodeCount": 3 } ] }
```

Each field is null where the catalog does not know it, and an export from before credits were
general, whose entries carry only `personId`, `name` and `role`, works as it is: the other fields
stay null. The export lists an item's credits in no particular order, so `library-v2-from-catalog.py`
writes them in the order a reader shows them — by role, the well-known ones in their order and any
other after them alphabetically, then by `order`, a credit without one last, then by name and
`personId` — and the same credits always make the same file. A credit whose role is not a token is
left out with a note, and so is an `order` or an `episodeCount` that is not a whole number, or a
count below nothing.

**`--projections-only` projects a tree again** after the database changed, which is what a stale
projection asks for. It rewrites the projections of what the tree already holds and nothing else:
every item's `metadata.json` and the images it lists in `metadata/`, every person's `person.json`
and their portraits, each replaced whole from the export through a temporary file and a rename. It
never writes, rewrites or touches a record written once — `item.json`, a source, a version, a
package, an extra, an event, any `checksums.sha256` — and an item or a person the export holds and
the tree does not is skipped with a note: creating one stays the full build's job, or
`--people-only`'s. An image is written once, under the name of its content, so one already there is
left as it is, and one a new projection no longer lists is left for the sweep, past its grace, where
the full build and `--people-only` remove it at once. What it writes is what the full build writes
from the same export, byte for byte; the one decision the build takes from the versions it creates —
which plays when the viewer does not choose — stays the one the projection on storage names while
that version is there, and is otherwise derived from the export's packaged assets as the build
derives it, with or without `--packages`.

A rebuilt catalog is only as complete as the record: the tree holds no per-user state, of a row's
modification times only the one its projection reflects, the paths it hands back are the version
folders the bytes moved into, and what a source record could not be told (an original that is
already gone, a file nothing probed) stays empty rather than guessed. An episode another episode's
file covers is a row with no playback rows of its own, linked to its holder (`coveredBy`) by the source
that covers it — its own projection decides only where nothing records the holder's file yet — and
`--compare` compares the link where the export carries one.

A subtitle attached to a title after its package completed is a subtitle row of its own, rebuilt from
its file's name and folder: its language, cased as the catalog spells a BCP 47 tag (`zh-Hans`), its
format, `webvtt`, whether it is SDH (`isSdh`), the version it follows (`versionId`) and its hash
(`sha256`), never the default. What no record holds stays empty — how it was made (`origin`), the
label it was given, who attached it and when (`attachedBy`, `attachedAt`) — so a database rebuilt from
the tree tells an attached subtitle by its `versionId` and `sha256` and has lost the rest; every other
subtitle row says what the catalog says of a title's own, `isSdh` false and none of the others. A
title whose file was taken in before anything packaged it has its subtitles attached to the version
taken in, and their rows are rebuilt the same way while no package of the title plays; once one does,
the catalog's attached subtitles are that package's version's, and what a version taken in holds in
its `subs/` is no row. An
export's subtitle row carries those fields under the same names (`sha256` as its hex hash or as
`sha256:<hex>`). `--compare` compares the attached rows apart, as `attachedSubtitles` — an export's row
is one when its file is named and placed as one, or it has an `origin` — matched by version and file
name, in their format and language and, where the export carries them, `isSdh`, `versionId` and
`sha256`, never in what no record holds: an attached subtitle is never a difference of
`subtitleAssets`, and the other subtitle rows are compared as they were, the fields the catalog gained
with attached subtitles only where the export carries them.

A styled subtitle's row says the script its package keeps beside the subtitle's file, as
katalog-manager keeps it (its migration 053): `styledPath`, the script's file, and `styledFormat`,
`ass`; null for every other subtitle row, and for a script whose path leaves the package. An item row
gains `fontAssets`, the fonts of the package that plays, in their order: each its `id` — the
name-based id katalog-manager gives it, of the title, the version and its place — its `versionId`,
`path`, `format` (null for bytes that are none of the formats), the `names` a script asks for it by,
its place (`ordinal`, from 0) and the attachment it was taken from (`sourceStreamIndex`); a font whose
path leaves the package keeps its place empty, as katalog-manager keeps no row of it. `--compare`
compares them only where the export carries them — an export from before 053 makes no tree differ —
the script's path only where paths are compared (a `path` that `--ignore-fields` ignores ignores
`styledPath` too), and a font by its place.

Bonus material becomes rows of its own, under `extras` in the rows JSON: what `extra.json` records,
the `order`, `hidden` and `label` the projection decided, and its original and package as playback
rows, in the order a viewer sees them; an extra that never finished is left out with a note. The
catalog keeps extras since katalog-manager's migration 039 (`com_nalet_katalog_itemextras`), but
`--compare` doesn't read that table yet, so these rows exist in the JSON only and `--compare` counts
them without comparing them. `library-v2-from-catalog.py` writes a trailer the catalog downloaded — a link
whose `localPath` is a file on the share — as an extra of kind `trailer` beside its movie or series,
copied or moved in as `--media-mode` says under the name the library gives an original, titled by
its link, keeps the link in `videos[]` and names it in the extra's `origin`; an episode's stays a
link, and so does every trailer with `--media-mode none`. The rebuild gives a link of `videos[]` the
original an extra with that origin keeps as its `localPath`, and `--compare` compares only whether a
trailer has its local copy — the file moved into its extra's folder under the library's name for it,
the reason `path` is not compared at all — so a migrated tree agrees with the export it came from,
downloaded trailers included. A removed extra has no row.

### Staging the platform's library

`library-v2-from-catalog.py --platform` stages the library of a platform from the store it kept
before — originals under `media/`, packages under `packages/`, extras under `extras/`, all at the
share's root — for katalog-manager to adopt. It reads that store and writes nothing outside
`.work/migration/<run>/`: the package files are hashed where they are and the originals probed where
they are, and the only files written are records, the images the database holds and copies of the
subtitle files that came with the originals. Every item gets `staged/<itemId>/item/`, the folder as
the library will hold it — its version folders carry `version.json`, `checksums.sha256`, `package.json`
and `.complete`, the checksums listing the package files where the adopt puts them — and
`units/<itemId>.json`, the plan of what the adopt moves where and what it changes in the database;
the people the items credit are staged under `staged-people/`, and `report.json` says what is ready,
every problem by its class, how many titles are taken in, and what deleting every original would
cost. A plan's moves are renames, in order — the package folders into the staged records, the item
folder into place, the original into its version folder as `original.<ext>`, the subtitle files that
came with it and the extras' originals to the arrivals, what is left of an old package folder aside —
and its guards are the old package's `manifest.json` hash, its `.complete` time and a listing of the
package folders, checked again before the first move. The tool's docstring is the plan's reference.

The records are the platform's, and name no file as it arrived. Every original goes into its version
folder at once, packaged or not: a packaged title's version keeps it beside its package, which is
derived, and a title nothing packaged yet is taken in — its version holds `version.json` and the
original alone, and the plan records it with no package (`takenIn`). The database is told the
library's name and place of each original, and no path it arrived under. An original that was gone
before the library recorded it has a source record without fixity whose `probe.note` says so, and no
version keeps it. Extras are the catalog's own rows, named by their ids; ids are UUIDv5 of the item and
a stable name, so staging again writes the same records, and an item the library already holds is not
staged again. `--dry-run` writes only `report.json` and hashes nothing; `--shard aa` stages the items
whose folder is in one shard, from an export of that shard.

A file that holds several episodes is staged in its holder's folder. Which episodes it covers, the
export says where its rows link a covered episode to its holder (an episode row's `coveredBy`), and
otherwise the numbering of the name the original arrived under, read as the catalog's scanner reads a
name — `S05E15-E16`, `S05E15E16` or `S05E15-16`, each episode after the one before and at most ten,
never a resolution such as `-720p` — when it numbers the holder's own season and episode; an episode
with a file of its own, any playback row but a trailer's, is never covered. The holder's source covers
them, the holder first, and so does its row in the plan's `db.sources` (`covers`, `[]` for a file of
one episode), from which the adopt links each to the holder; its numbering's `episodeEnd` is the last
of them. Each episode it covers is staged as its record and its projection alone, naming the holder and
the version the holder is staged with, and its unit is its publish and nothing else. An episode the
name numbers and the export does not hold is the problem *covered episode missing*, and no id is made
up for it. A disc image (`.iso`, `.img`) is no original the library holds: an item whose original is
one is the problem *disc image*, left out of the plan — with every episode its file covers — and listed
in the report until its owner converts it to a single file. The report counts the files of several
episodes it staged (`covering`) and the episodes they cover (`covered`).

A store that cannot be moved in one step is staged beside itself. `--originals link` plans a hard
link in place of each rename of an original and of a subtitle file that came with it (move kind
`link`): the file stays where the library before this one plays it and gets a second name for the
same bytes — the original in its version folder, the subtitle file among the arrivals — so nothing
is copied, the records and the database are exactly what a move leaves, and the old name shows
nowhere in the new library. The package folders are still renamed: there is one copy of a package,
and it is the new library's from the adopt on. `--checksums pending` stages each package without
reading its files: the record counts them and their bytes, no `checksums.sha256` is staged, and the
plan's version is not verified (`verifiedAt`, `verifiedLevel` null). The report counts both
(`linked`, `pending`). A hard link needs both names on one filesystem where it is made, and two
exports of one disk are two filesystems to the service that adopts: for such a store `--originals
prelinked` puts no link in a plan. The run writes `links.tsv` — a line per second name, `<file,
relative to the media folder><TAB><its second name, relative to the library's root>`, each among the
arrivals, where a move of before put an original — for whoever sees both as one filesystem, the
storage host itself, to make before the adopt, a hard link a line; and each plan moves its original
from the arrivals into its version folder, a rename within the library's share. What the adopt
leaves is the same. Afterwards `library-v2-fill-checksums.py <root> --apply` hashes the pending
packages folder by folder and closes each chain — `--until HH:MM` and `--max-bytes` keep the reading
out of the hours the library is watched, `--jobs N` reads N files at a time (a package is thousands
of small files, and on a share it is the wait for each that costs), `--items` narrows it, and a folder that no longer holds the
files and the bytes its record counted is a conflict, reported and left as it was — a subtitle
attached to the version meanwhile is none of them: it is not counted, read or listed, and the folder
is filled as it would be without it. Its journal,
`.work/migration/<run>/checksums.jsonl`, lists each version it closed (`filled`): what the catalog
may now call verified in full. While the old names are there, a library check takes
`--shared-originals` — a version's original, and nothing else, may be a hard link shared with another
path — and says how many are; `--no-pending` makes a pending package a problem once every one is
said to be filled. When the library before is removed, the originals are this library's alone, and
it passes with neither.

Once adopted, the library is verified where it is: `validate-library-v2.py --check-media` and the
media check on the share's root — `.work/` beside the record is not looked at — and
`library-v2-rebuild.py --compare` of a fresh export with `--arrivals-root <root>/.work`: an original
in its version folder is compared like every other row, the rows of files waiting at the arrivals —
the subtitle files that came with the originals, the extras' originals — and of an original retired
since are no part of the record, and a subtitle the package made from a sidecar has no row of its
own until its original is deleted — the catalog's row of the sidecar stands for it. A subtitle row's
`isDefault` is never compared: the adopt keeps a default a person chose, and no record holds one. A
covered episode's row is linked to the holder whose source covers it, compared where the export
carries `coveredBy`, and an item the plan left out — a disc image — is a record storage does not hold.

### Telling an orphan from a loss

Deleting an item deletes its folder — that is the writer's obligation, and a writer that misses it
leaves a record the database does not know. Seen from the tree alone, such a folder could be an item
the database **deleted** (remove the folder) or one it **lost** (restore it), and only the database
can say which. So the catalog export carries the database's deletion log, beside its rows:

```json
{ "exportedAt": "…", "items": [ … ],
  "deletedItems": [ { "id": "<itemId>", "type": "movie", "deletedAt": "<RFC 3339>", "deletedBy": "<who>" },
                    { "id": "<personId>", "type": "person", "deletedAt": "<RFC 3339>", "deletedBy": "<who>" } ] }
```

An entry's `type` says what it deleted: an item, by its own type (`movie`, `series`, `episode`), or
a person — the catalog deletes a person no title credits any more and logs them as one. An entry
without a type is an item's, as every entry of an export from before people were logged is, and an
entry of a type the format does not know proves nothing.

`library-v2-rebuild.py --compare` sorts every item that exists on one side only into one of three
classes, each listed with its ids:

| Class | What it means | Fails the compare |
|---|---|---|
| orphan | On storage, not in the database, in the deletion log, and nothing in its folder is newer than that deletion: the database deleted it, and the folder is safe to remove. An episode whose series was deleted is an orphan with it. | no |
| lost | On storage and not in the database, but not in the log either — or in the log while a record in the folder is newer than the deletion, because the id was created again since: the database lost what the record still knows, a restore candidate. | yes |
| missing record | In the database, not on storage: the tree cannot restore it. Not counted with `--subset`. | yes |

*Nothing newer* is the newest moment any record in the folder states — `item.json`'s `createdAt` and
`migratedAt`, `metadata.json`'s `asOf`, its `databaseUpdatedAt` (on the database's clock, the one
`deletedAt` is on) and its TMDB `fetchedAt`, every source's `takenAt`, version's and package's
`createdAt`, event's `at` and extra's `createdAt`, and for a series its episodes' as well — and a
record that states none counts with its file's modification time, so a folder never looks older than
what is in it. An id that is in the log and in the database is present: the item that exists wins,
and the log entry describes an earlier life. When `deletedItems` is `null` — a catalog that keeps no
log yet — or absent, nothing can be called deleted, and every item only on storage is lost. `[]` is
a log that says nothing was deleted. A field that disagrees between two rows both sides hold fails
the compare too.

People are compared as well. The database's people are the export's top-level `people` list when it
carries one, and otherwise everyone its items credit — a `personId` and a name, which is all a catalog
without person records knows — and only the fields the export carries are compared: every field of
the people list, and each portrait by its bytes, kind, type, size, dimensions, primary flag, TMDB
path and fetch time. A person only on storage is an **orphan** when the deletion log names them as a
person and nothing in their folder is newer than that deletion — `person.json`'s `asOf`, its
`databaseUpdatedAt` and TMDB `fetchedAt`, each image's `fetchedAt`, and the modification time of a
file that states none — like an item's, not a failure. An item record on storage that still credits
them is a note: that projection is stale, and the sweep keeps the person's folder until no item
record credits them. Any other person only on storage is *lost* when an item on storage that is
lost, or that the database holds, credits them, and *unreferenced* — listed, kept, not a failure,
never swept — when nothing the database holds credits them; so is a person an untyped entry of an
older export names, which is an item's. A person the database holds is present, whatever the log
says.

### Telling a stale projection from a current one

A projection says which state of its database row it reflects, so `--compare` judges every item and
every person both sides hold by it: the projection's `databaseUpdatedAt` against the export's
`modifiedAt` for that row, to the second, the precision an export prints.

| Class | What it means | Fails the compare |
|---|---|---|
| stale projection | The row was modified after the state its projection reflects: the database changed since. It is fixed by projecting again — `library-v2-from-catalog.py --projections-only` does, for items and people, and touches no record — never by editing the file. | yes |
| projection ahead of the database | The projection reflects a later state of the row than the export holds: an export older than the tree, or a database restored from before it. | yes |

The field differences of a stale projection are listed as well, marked as its, so a verification can
tell the rows that only need projecting again from the current ones that really disagree. A text is
compared as a record keeps it — on one line where it is a line, without the whitespace around it,
none when empty — and an item's chapters and ranges are the projection's `marks` where it has them,
the version's otherwise: a change of them that the row's `modifiedAt` does not say reads as a field
difference until the item is projected again. A
projection that does not say which state it reflects — one written before 2026-10-02 (f) — is
counted as of unknown freshness and fails nothing, a row the export gives no `modifiedAt` is not
judged, and `--ignore-fields modifiedAt` judges none. The fields that came with freshness — an item
row's `tmdbFetchedAt` and `tmdbChangedAt`, an image row's dimensions, primary flag and TMDB path — are
compared where the export carries them, so an export from before them makes no tree that has them
differ.

A credit is matched by its person and role, so a credited name or a job that changed is that credit
changed, never one credit lost and another gained, and two namesakes in one role stay two credits.
Its `job`, `character`, `order` and `episodeCount` are compared as those fields are: where the export
carries them, so an export from before credits were general makes no tree differ. A tree from before
them is compared, against an export that has them, in every field the export carries, as a field a
tree lacks always is: it cannot give back what it does not hold, so each difference reads
`storage None` — or names a credit storage has nothing of — the database knowing more, and the
compare fails until `--projections-only` projects the tree again. A value the database does not know
either is no difference.

### Sweeping what a writer missed

Nothing walks the tree on its own, so garbage a writer leaves stays until someone collects it.
`library-v2-sweep.py` finds what the records and the database prove is garbage, lists it with the
reason, and with `--apply` removes it:

| What | Proved by |
|---|---|
| a deleted item's folder | the export's deletion log names the id as an item's, the database does not hold it again, no record in the folder — episodes included — is newer than the deletion, the deletion is older than the grace, and no version in it holds a subtitle attached to its title |
| a deleted person's folder | the export's deletion log names the id as a person's (`type: person`), the database does not hold them again — not in its people list, not credited by any of its items — nothing in the folder is newer than the deletion, the deletion is older than the grace, and no item record on storage still credits them: one that does keeps the folder until it is projected again (`--projections-only`), unless the same sweep removes that item's folder as a deleted item. It is checked last in the quarantine, against the credits on storage once every other target is settled |
| an unfinished version | no `.complete`, and either no `version.json` (nothing can have known it), or no original kept and nothing names it — not `metadata.json`, the item's or an episode's its file covers, not an event other than its removal, not the export; a version that keeps an original loses only the unfinished package beside it, and one that holds its original and no package — taken in — is no garbage at all, nor is one that holds a subtitle attached to its title |
| an extra's unfinished package | package files (`hls/ subs/ trickplay/`, `package.json`) and no `.complete`, and then the same proof as a version's: the whole folder without `extra.json`, or with no original kept and nothing naming it — not `library.extras`, not another event, not the export — and beside a kept original only the package and the checksums over it. An extra that holds no package is never swept: it is finished by its checksums, or its writer's to finish |
| a removed version's folder | a `version-removed` event names it and is older than the grace, and nothing names the version but its history — not `metadata.json`, the item's or an episode's its file covers, not the export: the whole folder, whatever it holds but an original or a subtitle attached to its title. The catalog deletes it itself after the grace a superseded version keeps, once its original is retired; this collects one that delete missed, and leaves a folder that still holds an original, which may be the only copy, or an attached subtitle, which no record holds |
| a removed extra's folder | an `extra-removed` event names it and is older than the grace, and nothing else names the extra — not `library.extras`, not another event, not the export: the whole folder, whatever it holds |
| a dropped image | named by the hash of its own bytes, in an item's `metadata/` or beside a `person.json`, and not listed by a projection that is itself older than the grace |

Everything must be older than the grace period (`--grace 24h` by default), because a write in flight
looks exactly like garbage: a record is written before its database row, and an image before the
projection that lists it. It never touches anything referenced, anything younger than the grace,
anything it cannot classify, a person's folder the deletion log does not name as a person's, or a
subtitle attached to a title after its package completed, which no record holds — in a version
folder, `subs/attached-<sha256>.<lang>[.forced][.sdh].vtt`: a deleted item's folder, a removed
version's or an unfinished one that holds one is left alone, and a target one was written into while
it was quarantined is put back. It lists what it left alone and why. Without `--export`, or with a
`deletedItems` that is `null`, no item or person folder is swept at all, and with a log none of whose
entries carries a type — an export from before people were logged — no person's.

`--apply` renames every target into a quarantine in the work tree, `.work/quarantine/<YYYYMMDDTHHMMSSZ>/`
(`--quarantine` names another folder on the same share), with a `sweep.json` that says where each came
from — a rename on the same filesystem, never a copy. It then reads the export, the projections and
the events again, puts back anything referenced by then, and only after that deletes the quarantine. A
quarantine an interrupted `--apply` left behind is finished by the next one — and so is one a sweep
from before 2026-10-06 left in `_swept/` at the library root, which the validator names until then. A file the validator would otherwise
call unlisted — an image a projection dropped — is a note for the sweep, not an error, and so is a
package that never finished, a version's or an extra's, and an extra its writer has not finished.

### Library v2 changelog

v2 is a draft until a platform service adopts it. v1 stays published and unchanged; nothing
migrates automatically. Every change is listed here; regenerate the examples after one.

- **2026-12-24** — the deletion gate asks where a package's sounds start, how many pictures it has and how many lines its
  subtitles have (record logic 20). Until now an original went with a package whose sound starts half a second early, whose
  picture lacks a thousand frames in the middle, or whose subtitle has not one line.
  - *The fields*, all optional: `startMs` of a video and an audio rendition, `pictures` of a video one, `cues` and `emptyCues` of
    a subtitle and of its script. How each is measured, and how a finished package gets them without an encode, is told in
    "What a package says of itself".
  - *The gate*: `soundStart` and `pictures`, which no deletion accepts, and `subtitleCues:<index>` (`subtitleCues:<sourceId>:<index>` of
    several originals), which a person may accept. "The deletion gate" above says how much is left to each, and why, and what is still not compared.
  - *The scan* of an original's packets counts the events of its subtitle streams (`subtitles`) and says when its picture and its sounds
    start, and how long the samples are that a codec put in front of a sound (`starts`), in the listing it made anyway: "What a scan says of the streams" above. **The plan's form is 5**, and a complete scan of it has both.
    One of form 4 has neither, so it counts as no scan and the original stays until a new one is made; a captions finding stays one. A reader whose
    plan is of form 4 takes a scan of form 5 for one of a form to come: not known, and the original stays.

  **A package written before says none of the numbers, so its original stays until it does.** Every record on disk stays valid: an
  `original-deleted` event dated before 2027-01-01 that lacks the new names is a note, and one from then on is an error. The same holds for one whose
  read carries a scan of form 4 that found no captions: what the gate names for its older form alone is a note before that day and an error from it on, and
  anything else it names, or that scan shows, is held as it was. That is said of deletions done; a new one with such a scan is refused by the gate. The plan
  changed (`library/v2/caption-windows.json`), and with it its hash: a reader that keeps a copy takes both.

- **2026-12-24** — the deletion gate names a lost frame rate of an original whose rate varies, and lost colour detail (record
  logic 19). In each an original went with nothing named. Both are told in "The deletion gate" above, and both are read from
  the probe that is kept, so no original is read again.
  - *A variable rate*: the package was held to the average, so an original with 50 pictures a second in one half and 25 in the
    other went with a package at 37.6, or at 25. Where `r_frame_rate` is above the average, the top rendition has
    `r_frame_rate`, or `frameRate` is named; a package at that rate is no longer named as faster than the original. `ffprobe`
    takes `r_frame_rate` from the pictures at the start, so one that gets faster later has it below the average (25 a second
    for 60 s, then 50): `frameRate` is named there, unless the average holds no more than one picture more than
    `r_frame_rate` in the length of the stream. A probe that says no `r_frame_rate` is named too.
  - *Colour detail*: an original in 4:4:4 or 4:2:2 went with a package in 4:2:0. It is a loss by a name of its own, `chroma`,
    which a person may accept; so is a `pix_fmt` that is unknown or missing.

  An original of one rate in 4:2:0 or grey goes as it did. One whose average lies under its `r_frame_rate` by more than one part
  in 10,000 is held now: an MP4 of a short film with one picture dropped is one, and so is one whose last picture lasts longer
  than the others. **Nothing else changes**: not what the module writes, not the plan, not the shape of a scan. A record written
  before stays valid, and a scan made before counts as it did. `LIBV2_RECORDS` is 19 all the same: a reader that keeps a
  verdict under this number asks it again.

  A deletion event written before this can be refused now, while its version's records are there: one dated 2026-12-23 or
  later that doesn't accept `chroma` or `frameRate` where the gate names it, and one of any date that accepted `frameRate` for
  a package at the `r_frame_rate` of an original whose rate varies, which is more than the gate names now.

- **2026-12-24** — right before a deletion, each playlist is held to the length its record says (`playlist_short`). A package of
  half a film whose record gave the full length let its original go: the check of the records took the length as stated, and
  the check of the files asked only for as many segments as the record says. Now the durations of the segments of every picture and
  every sound are added up; where they come to less, or the record gives no length, the original is kept. A duration of so many digits that it is
  infinite is none.

  The record logic stays 18: that number is the version of what the module writes, and no record, scan or plan is another than
  before. The gate answers as it did. Only `deletion_problems` keeps more, and no original goes that was kept before.
- **2026-12-23** — a scan of every packet is complete only where its reads of the file bear each other out (record logic 18).
  Two faults of a storage let a scan say "no captions" of a file whose last pictures have some.

  A scan reads its file several times: ffmpeg copies the packets, ffprobe decodes the first frame, and the file is hashed. A disk
  that says "end of file" too early ends such a read without an error, and ffprobe ends one so on an error of the disk too. Now a scan is `complete`, of all it asked before, only where
  - *two readers saw the same packets* (`packets_again`). After ffmpeg, ffprobe lists the packets of the picture in a read of its
    own, none decoded. As many packets, of as many bytes in sum, have to come of both. What has to agree is what two readers of
    one demuxer hand on of one stream, with an MP4's edit list ignored by both. No other count has to: healthy files differ in
    them. An AVI may say one picture more than it has packets, ffprobe's own count of an MP4 leaves out whole groups its edit list hides, and
    ffprobe writes lines on stderr of a file ffmpeg copies in silence, which count for nothing here;
  - *a transport stream carries nothing of the picture behind the last packet listed* (`TransportPackets.to_the_last`). One bad
    place on a disk may end both readers at the same byte, and their counts agree. The read for the hash comes by there: from the place
    of the last packet ffprobe lists on, the stream has to carry exactly the bytes of the packets listed from there on. Bytes, and not the place where the last unit
    starts: MPEG-2 field pictures come in a unit each, and both readers make one packet of the two. Where that can't be counted, the
    scan is not complete: in a file that doesn't begin at a packet of the stream, and in one whose last unit begins in the middle of a picture, as some muxers cut them.
    Nor is it where the last unit has one zero byte more before its start code: a demuxer gives that byte to the picture before,
    and the stream carries one more than the last packet has. Such a file tells no "none" and its original is kept; the same zero
    in any other unit changes nothing;
  - *each read of the walk through the file gave what it asked for* (`WholeReads`). Where the packets end in a Matroska file, an MP4 or an
    AVI and how many chapters a Matroska file holds is read from its boxes and elements (`contents_end`, `chapters_in`), and a read that
    ended early was taken for the end of one: 200 KiB in a tag, or chapters behind the clusters, were not told of;
  - *the read of the first frame was whole* (`first_frame`). It got as many packets as it asked for (48, or 480), or all there are,
    and each of them is one of the second reader's, of its size and at its place in the file. A read that ended early, an error, no
    answer: the scan is not complete. Before, it was, without a `firstFrame` or with one that lacked its side data. A file
    read whole whose first 480 packets give no frame is as before: complete, and no `firstFrame`. An MP4 of fewer packets than were
    asked for, whose edit list hides whole groups of them, is not told from one that ended early, and is not complete;
  - *the file was hashed to its size*;
  - *its change time is the same after as before* (`file_identity`, `ctime`). A file written over in its place, of the same size
    and the same two ends, its time set back, was the same file to a scan, which then named the new one's `sha256`. The windows of
    a read ask it too. A new name, link, mode or owner moves the change time as well: such a file is read again, without need.

  A scan that is not complete tells nothing, and the original is kept. **It reads every byte three times now**, not twice, within the
  bounds it had. `ffprobe` has to be there beside `ffmpeg`.

  **Nothing else changes**: not the plan (`caption-windows.json`, its bytes and its `form` 4), not the shape of a scan, not the
  gate. A record can't say which logic made its scan, so a complete scan of form 4 counts as it did, whoever made it: a writer makes
  none for a deletion before it has these checks. No original goes that was kept before.

  What it does not see:
  - a disk that gives other bytes, of the same sizes, without an error;
  - a change that a mounted share tells its reader late, as its attributes are cached;
  - an end both ffmpeg and ffprobe are told at the same place of an MP4 or an AVI: the scan may be complete with fewer packets than
    the file has. It tells no "none" then, since the container says how many pictures it holds (`scan_tells_none`); an AVI whose head
    says too few is not held by that. Of a Matroska file ffmpeg says an error, and an MPEG programme stream has no `endsAt` and tells no "none";
    nor does a Matroska file of unknown length, as one written to a pipe or of a live recording is: its segment, or a cluster, gives
    no length, so where it ends is not told (`elements`). Its scan is complete, without an `endsAt`, and its original is
    kept. Where it is the segment that gives none, the scan's `chapters` is 0, whatever the file holds;
  - an end that ffmpeg alone is told while it reads an AVI's index: it hands on every packet, and the times of some are others. `span`
    is wrong then, `captions` is not.

  The file is read again, whole, right before it is deleted (`deletion_problems`).
- **2026-12-22** — ten more gaps of the deletion gate (record logic 17). In each an original went whose package was less than
  it, or whose probe did not say so, with nothing named.

  **In what the scan reads** (`contents_end`, form 4 of the plan's scan):
  - *an MP4's data is what its tracks name, each byte once* (`track_tables`, `bytes_named`). The sizes of all tracks were
    summed, so two tracks of the same bytes made room for as many that no table names. A place outside the data names none;
  - *a table is as long as it says*, and says no more entries than the track has samples. What stands behind them, and any box
    among the tables that is none, counts towards the 64 KiB no reader looks at. A film in a free box there went as a table;
  - *an AVI's index is entries of its data* (`no_index`), each behind the one before; it could be of any size, and anything;
  - *an MP4's lists of chunks end at their count*: an entry behind the last one named data no reader reads;
  - *a Matroska file has as many tracks as the probe lists streams* that are neither an attached file nor a cover, over all its
    lists of tracks, or where it ends can't be told: a track of a kind no reader knows is in no probe. And a tag's binary, a font
    perhaps, counts towards the 64 KiB.

  **In what the scan says beside** (`captionScan`, two new fields of form 4):
  - *how many chapters a Matroska file holds* (`chapters`, `chapters_in`), those of every edition and those in a chapter counted.
    Another number than its probe lists is a loss by the name `chapters`;
  - *what the first frame says of its light* (`firstFrame`, `first_frame`). A picture in PQ whose container says BT.709 went with a
    package in SDR. The wider range of the two counts, and what one of them leaves open keeps the original (`videoRange`), unless
    the other names PQ or HLG.

  **In what the probe says**, all told in "The deletion gate" above:
  - *a probe that can't say it* (`probe_unsure`): an error, streams it counts and doesn't list, an ffprobe before 7.1. `records`;
  - *HDR10 metadata it doesn't list*, of a picture in PQ: `hdr10Metadata`;
  - *sound that is lossless*: every `pcm_*` but alaw and mulaw, `s302m`, `wmalossless`, `mp4als`, `tak`; and sound that is on no
    list, which may be: `losslessAudio`;
  - *the range of a picture that names no transfer* is SDR only where its primaries and its matrix are SDR's, or untold, and it
    has no HDR10 metadata;
  - *Dolby Vision by a transport stream's tag* (`DOVI`), two views by the numbers its codec lists (`view_ids_available`), by a
    Stereo 3D entry without a type and by a `stereo_mode` tag in any case;
  - *the shape of a picture of square samples*, which was held to its width alone, and of one whose probe says it is shown in
    another than its size makes (`display_aspect_ratio`): `maxVideoWidth`;
  - *what no package keeps*: `pictureMetadata`, `alpha` and `programs`, new names a person may accept.

  **Right before a deletion** (`deletion_problems`): *the file to delete is an original's*. A file of the package itself was
  hashed, was the one it was said to be, and could go.

  Every record stays valid. A source record whose sound, second view or Dolby Vision is told now and was
  not is held on `records` until it is written again from its probe, and so is one of an older ffprobe until its original is
  probed again. A scan of form 3 that found no captions counts as no scan. An original in PQ goes only where the packager says
  `hdr10Metadata` of every rendition in PQ; one that has none can't be told from one whose metadata nobody read, and stays until a
  person accepts it.

- **2026-12-22** — gaps of the deletion gate, and three kinds of ordinary originals it kept for ever (record logic
  16). Each let an original go whose package was less than it, with nothing named.

  **Right before a deletion** (`deletion_problems`):
  - *the folder holds what `package.json` names* (`files_lacking`): checksums that are whole round a package without its
    sound or its subtitles proved it whole. Every subtitle, script, font, thumbnail list and trailer has its file, and every
    rendition a folder with all its playlist names, as many whole segments as the record says among it (`playlist_lacks`);
  - *no link* in the package's folder, nor in its place (`links_in`): it may lead to the original;
  - *the original is hashed, always*: the same inode, size and time were enough, and a time can be set back;
  - *an original in its version's own folder can go*. It was kept for ever, for not being in `checksums.sha256`, which lists
    a version's record and its package and never an original.

  **In what the scan reads** (`contents_end`, form 3 of the plan's scan; it is given the probe now):
  - *a Matroska file's attachments and cues are looked into*. It has as many attached files as the probe lists, so one that
    lies behind the clusters and in no index is found; what is none of them, or lies beside the data in one, counts towards
    the 64 KiB, and more than 1 MiB of cues can't be told;
  - *room kept for an index*, a void before the first cluster, is nothing where every byte of it was read and is zero, up to
    16 MiB in all. Such a file was kept for ever;
  - *zeros behind an MP4's last box*, the same, up to 16 MiB, where nothing in the file says that a part of it lies there: its
    tables name no more data than it has and no place behind that box (`chunks_end`), and it has no fragments, no items and
    no box but those of a plain movie (`zeros_are_nothing`). A file cut short and filled up with zeros stays. So does one with
    an uncompressed sound, or any track not known to lie in packets (`PACKET_SOUNDS` and its neighbours): its table of sizes
    may give one channel's, and readers go by the sound's description. And so does one size for all samples in a QuickTime file.

  **In what is compared** (`compared`):
  - *several originals*: a sound and a subtitle say which of them they are of (`sourceIds` of an audio rendition and of a
    subtitle, new), as a script and a font do, or stand for none. Two originals each with a subtitle of the same index
    went with one of the two. Of one original nothing changes;
  - *samples that are not square*: the top rendition states its `sampleAspectRatio`, `1:1` where they were made square, and is
    no wider than its height allows, or the original stays (`maxVideoWidth`). A square original needs none stated;
  - *Dolby Vision by the codec's tag alone* (`dvh1`, `dvhe`, `dva1`, `dvav`, `dav1`; `dolby_vision`): some files list no
    configuration record. The source record says so too (`hdr.format`), its `dolbyVision` null;
  - *the picture's stream*: the top rendition's `sourceStreamIndex` is the original's film, or `sources`. Originals of one
    version whose films have different indexes stay, as a rendition names one;
  - *a frame rate above the original's*, not only below it: `frameRate`.

  A record written before stays valid. A scan of form 2 that found no captions counts as no scan, and its original is scanned
  again when its deletion is considered. The source record of a file with Dolby Vision by its tag alone is held on
  `records`, and is written again from its probe first. No record gets a new required field; an original whose samples are
  not square, and one of several, stay until the packager states the ratio and the sources.

- **2026-12-22** — two kinds of ordinary files the gate kept for ever, and three it still keeps (record logic 15).

  **Let go now:**
  - *a Matroska file whose sound runs on after the picture*, by up to 10 s (`soundTail` in `caption-windows.json`).
    Matroska gives a stream no duration, so the plan took the file's, and no read reached it. The picture ends where its own
    `DURATION` tag says (`picture_ends`) where every such tag of it can be read, it says more than a frame step and 0.5 s
    before the file's end, and a sound's own tag says that the sound ends with the file. The windows and the read-through
    of every frame are held to that end as they were to the other, and the scan of every packet more closely, to within one
    frame step, as the package may be a frame step and 0.5 s short of it too. So a tag that is wrong keeps the original, and
    so does a file cut off or with a hole in it, which holds less than its tags say. The package is held to the sound's end
    as before, and where several originals follow each other in one, each starts behind the sound of the one before. The two
    steps add up to one picture more than before: nothing to see at 24 a second (0.58 s in place of 0.54), and at one
    picture a second, the slowest a plan takes, 2.5 s in place of 1.5 s.
  - *H.264 in a transport stream*, where a window's seek lands between two keyframes and the decoder gives nothing before
    the next. Such a window is read once more, a gop further (`again`), and the start's from the file's first packet. The
    gate asks the same of it as before: 24 frames, at its place, none with captions, none interlaced.

  **Kept still**, as nothing in the file or the reads of it makes up for what is missing:
  - *HEVC without a field order*, as `mkvmerge` writes it. It drops the word also of a file that said it was in fields, and
    the picture's own headers call such a picture progressive. That leaves the read-through alone to tell, and slow video in
    fields, coded as whole frames at a very low quality, can look whole to it (see the entry of record logic 13);
  - *a variable frame rate*: nothing says how many frames there should be, so a hole in the file would not show, nor whether
    a package of a fixed rate has them all;
  - *25 pictures a second coded as fields*: its decoder marks every frame as interlaced, as it does of a picture that is.

  **Kept now, and not before:** a Matroska file whose picture does reach the end of the file, and whose own tag says that it
  ends 0.6 to 10 s earlier. Its scan ends where the tag doesn't, and nothing says which of the two is right. So stays
  one whose picture starts more than half a second after its sound, where the tags count from the picture's own start, as
  `mkvmerge` writes them, with a sound that runs on or without.

  A record written before stays as it is. A window that failed so is read again when a deletion of the original is
  considered, and its read is the deletion's. A record of logic 14 of a Matroska file whose sound runs on, and that keeps
  its scan, is held on `records`: it says of its captions that they aren't known, and by the new end they are. It is
  written again from its probe and its reads first.

- **2026-12-22** — the deletion gate computes what it compares (record logic 14). It took both essences as the records
  state them: a source record that forgot a sound its own probe lists, or a package that claimed a surround it has no
  rendition of, let the original go with nothing named. And only the validator's own rules asked whether there is a
  package at all.

  **One gate for every reader** (`version_gate`): the source records of a version, the probe kept beside each, the reads
  of its deletions, its package and the packages of the whole title go in, `{key: why}` comes out. What the original is
  comes from its record's streams and its probe, what the package carries from its renditions, subtitles and fonts. The
  validator, the rebuild (`permanentLoss`) and `library-v2-from-catalog.py` ask it, so they name the same losses.

  **`records`, new, accepted by nobody**: a source record or a probe that can't be read; a stream one of them has and the
  other hasn't, or of another kind, codec, language, size, channel count, colour or HDR (`record_against_probe`); a stated
  essence, of a source or of the package, that is not what its record makes, one left empty among them.

  **`package`, new, accepted by nobody**: no package, one without the `.complete` that names its record, one whose `state`
  is not `complete`, one whose checksums are pending or whose checksums file is not the one it names
  (`package_standing`).

  **What is compared**, beside what the essences name: a loss the gate's list did not name went without a word. It is
  named now, and what either side doesn't say is lost (`compared`):
  - *length*: the package's `durationMs`, and `durationMs` of its top video rendition and of every rendition of a sound,
    new, where the last segment ends. Each is as long as the original's picture or that sound, within a frame and 0.5 s,
    or the original stays: `duration`, accepted by nobody;
  - *the picture*: `frameRate`, at least the original's; `maxVideoWidth`, the width as shown, a rendition's
    `sampleAspectRatio`, new, read with it; `videoRange`, PQ, HLG or SDR, by the original's transfer;
  - *each stream by itself*: `audioTrack:<index>` and `audioChannels:<index>`, `subtitleTrack:<index>`, by the
    `sourceStreamIndex` a rendition gives, in the same language, a subtitle of pictures as pictures. A subtitle made from a
    file beside the original, or attached, stands for no stream. `font:<index>` for a font no file is kept of,
    `styledSubtitle:<index>` for a styled subtitle whose script isn't kept. `attachment:<index>` for a cover and an
    attachment that is no font, `dataStream:<index>` for data but an MP4's chapter track. Of a version of several originals
    each key names the original too, `audioTrack:<sourceId>:<index>`, as each has a stream of that index;
  - *what lies beside the film in its file*: a film joined behind another, of the same container or a different one, or put
    into a part no reader looks at, is seen by no probe, and a scan ends before it without an error. So a scan says where
    what it read ends (`captionScan.endsAt`, new, `contents_end`), and tells none only where that is the file's size:
    a Matroska file's one segment, an MP4's one movie, an AVI's chunks, a transport stream's packets to the last byte. More
    than 64 KiB in free boxes, void elements, junk, data that no table of the MP4 names, or streams of the transport stream
    the probe doesn't list, or more than 1 MiB of metadata around the tables, and it can't be told: the original stays. So
    do an MPEG programme stream, a Matroska file written live (no known lengths) and an MP4 in fragments, always, and an MP4
    whose tables count its samples otherwise than in bytes, as QuickTime's do of uncompressed sound;

  **Four more losses that went without a word**, and two places where a record and its file could part:
  - *a copied picture*: `copiedPicture`, accepted by nobody, where the top video rendition's `encoder` is none of
    `hevc_nvenc`, `h264_nvenc`, `libx265` and `libx264`. The read-through is of the original, and nothing proves that a
    copy of it is whole;
  - *HDR10+*: `hdr10Plus`, where a probe, the record (`hdr.format` `hdr10plus`, which the record logic writes now) or a scan
    says so, and for every original in PQ no scan has looked at. It lies in the packets, so the scan of them looks for it
    (`hdr10plus`);
  - *several files*: `sources`, accepted by nobody. The package of a version of more than one original names them all, in
    their order (`sourceIds`, new), and is as long as all of them together, each behind the whole of the one before, its
    longest stream: the picture to where the last file's ends, a sound to where it ends in the last file that has it. A
    script or a font says which of them it is of (`sourceIds` of `styled` and of a font, new), or stands for none.
    A package of one source names it, or its own scan names the file it read; one that says neither may be made of any
    file, and keeps the original;
  - *chapters*: `chapters`, where the version keeps fewer marks than the originals have, marks at one time counted once;
  - *a file changed in its middle* has the same size and `qh1`. The scan of the packets and the read-through each give the
    `sha256` of every byte they read, both new, and the two are one, and `file.fixity.sha256` where a record gives it;
  - *a `qh1` beside a record's `fixity`* is not read any more.

  The scan of the packets is of form 2 for it (`caption-windows.json`). One of form 1 that found no captions counts as no
  scan, and its original is scanned again when its deletion is considered; one that found some still says so.

  **A count that was not made is left out**, never 0: the schema says it of `seen` and `blindRun` too, which only a title of
  whole frames has.

  **What is not compared**, and nothing names, is one list now: "What the gate does not compare", above.

  **A flag is true or false.** Of an original anything else may be there, of a package anything else is not. A count or a
  list of languages that is none can't be told kept, and is lost.

  **The validator** holds an `original-deleted` event dated 2026-12-23 or later to all of it: it names every loss. One
  dated before is a note, as is a contradicting record written before then; from then on such a record is an error. No
  record gets a new required field.

- **2026-12-22** — what each value of a read-through means, and which of them prove that an original has no fields
  (record logic 13). `ok` and `complete` were enough before, with `chunksInFields: 0`: a scan whose own counts said that
  every frame combs, that nobody judged 2600 of them, or that the picture had been deinterlaced let an original go. This
  replaces what the entry below says of the proof.

  **One meaning each.** `package.schema.json` says of every value of `scan`, `idet` and `verified` what it counts, in
  which unit, and after "The proof:" what a proof needs it to be, or that it is no part of one. The number of those
  meanings is `verified.form`, 1: a read-through that measures otherwise is of another form and proves nothing. The gate
  takes the limits from one place (`FIELDS_PROOF`), and the tests hold the schema's words to it.

  **The proof** (`frames_proven`) needs every value given and right (`proof_values`):
  - *what was read*: `verified.sizeBytes` and `verified.qh1` are the source record's; `verified.streamIndex` and
    `verified.codec`, new, the probe's film's; `packets - leading <= frames <= packets`, at most 16 leading, the one range
    a caption read of the whole picture has too (`frames_complete`); packets as many as the container says it holds
    pictures, and at the frame rate as long as the plan's span, neither shorter nor longer than its tolerance;
  - *what it saw*: `chunksInFields`, `otherOrder`, `matchedUnsure`, `seen`, `droppedDistinct`, `uncertainCycles` and the new
    `interlacedFrames`, the frames the decoder itself marks, are 0; `blindRun`, a stretch nobody judged, is at most 49
    frames; `determined`, new, is half of the frames at least; `combedOut` is at most 2 or 0.2 % of those, never two in a
    row (`combedOutRun`); `repeats` at most 0.5 % of the frames;
  - *what was done*: nothing. `sampleFound` is `progressive`, `sampleDone` is `done`, `why` is null, `judgedBy` is
    `pictures`, `fieldOrder` is `progressive`, `order` and `orderBy` are null, `orderSeen` is false, `filter` is null or
    `setfield=prog`, and `frameRate` is the original's;
  - *the sample*, `idet`, is there, adds up, has 1 to 5 whole windows and no other, at most 1000 frames, and counts no more
    combed or repeated frames than the read-through of them all did, but for two at the edges of each window. And at most
    45 of its frames comb, 45 comb after the field matching every sample gets (`matchedCombed`), and 45 repeat a field:
    fewer than 10 in each of five windows, the limit by which a window is whole. A share of the title is no limit for the
    sample: 0.2 % of a long title is more than half of the sample.

  **What is no part of it**, as it says nothing of whole frames: `offCadence` and the sample's blocks - a block of moving
  whole frames keeps no 3:2 cadence, so nearly every block of an ordinary film is counted there - and `matchedDetermined`
  and `matchedRun`. A sample of more blocks on the cadence than frames that repeat a field contradicts itself, and keeps
  the title.

  **What no proof sees**, a known limit: slow interlaced video coded as whole frames at a very low quality (x264 at a crf
  of 42, say) can lose its combing to the coding, and look whole in every count. `interlacedFrames` sees it where it is
  coded as fields; where it is not, nothing does. And the values are the writer's word: the gate holds them to each other
  and to the original's record, not to the film.

  **Missing is not wrong.** A value that is left out, or a word that is null where one is meant, is no proof, and another
  package's proof stands beside it. So is one that says another thing was read: `form`, `streamIndex`, `codec`,
  `sizeBytes`, `qh1`, `frameRate`, or packets too few or too many for the original. Any other value that says otherwise,
  or that can't be read - a count that is null, a text or no whole number -, keeps the title's originals whatever another
  package proves (`scan_against`). A manifest's value that can't be read is not left out in silence: `scan_block`, which
  can't keep it, writes the read-through's `ok` as null, and one whose `scan` is no object, or says neither what was done
  nor what was found, gives a record that found `unknown`; both keep the title.

  **Records that exist** stay valid: the new values are optional, no value got a new limit in the schema, and a scan
  without them proves nothing, as before. The package's record (`scan_block`) keeps the new values where the manifest gives
  them, and leaves `form` out where the manifest leaves out a word that would read as null, nothing done. A deletion dated
  before 2026-12-23 stays the note it was.

  **What is let go that was kept**: a read-through whose decoder gave out some or all of the leading pictures too. That
  range was a caption read's already. It leaves room for as many damaged packets, 16 at most, as there are leading
  pictures: a decoder can swallow one without a frame, and the counts don't show which. So a read in which the decoder
  reports any error is not `complete`, which the writer has to see to.

  **No writer gives a proof yet**, so the gate keeps every original for `interlaced`: the transcoder has to write the
  values above, and `complete: false` for any error of the decoder, and the packager to keep its scan as it is.

- **2026-12-22** — "no closed captions" is said of the whole picture, or not at all (record logic 12, plan
  `zaentrum.library.caption-windows/2`). The six windows are samples: captions only past the last one, or only
  between two, were in none of them, and the record said the picture had none, known; and a decoded read, a
  whole one too, shows only what its decoder exports. This replaces what the entry of 2026-11-16 below says of
  windows telling none, and of an HEVC picture's packets, whose read it calls deferred.

  **The scan.** The plan's `scan` reads every packet of the picture, none decoded, from the file's first to its
  last - those before the first keyframe and those an MP4's edit list hides among them -, and searches it for the
  caption signatures of its codec. For MPEG-1 and MPEG-2 those are user data: A53, DVD, SCTE-20 and Dish Network's,
  every form a release of ffmpeg's decoder reads, ReplayTV's two, Divicom's, DirecTV's and a GXF file's line 21
  packets. For H.264, HEVC and AV1 they are A53 in a T.35 message, and for H.264 and HEVC DirecTV's message at its
  place in an SEI. A signature is hex, `..` a byte of any value.

  A record's picture keeps what the scan said as `captionScan`, a deletion's read as `captionsRead.scan`: `{form,
  codec, complete, packets, span, captions, sizeBytes, qh1}`. `captions: true` is enough however far it came. It
  tells none only where it is complete - it ended without an error, a line on stderr or a bound hit, on a file
  unchanged under it -, of the plan's form and with no key it doesn't know, and (`scan_tells_none`):
  - `sizeBytes` and `qh1`, taken from the open file it read, never from its path, are both the source record's: a
    scan speaks for the file it read and for no other;
  - its codec is the one the stored probe gives the picture, and the plan knows its signatures;
  - its packets are as many as the container says it holds pictures, where it says so, and they and its span cover
    the plan's within its tolerance.

  `captionSignature` says the same in one word: `true`, `false` of a complete scan alone, absent otherwise.

  A source record keeps a scan only where it is complete or found a signature: one that was cut short and found none
  says nothing, so the record logic leaves it out, the schema and the validator refuse it there, and a later scan can
  tell what it didn't. A scan of an older `form` that found none is read as no scan (`scan_outdated`): it was made for
  fewer signatures, and holds nothing for good. A deletion's own read may carry a scan that was cut short: it was
  asked and got no answer.

  **The windows** name the file they were read of too, by its `sizeBytes` and its `qh1` - `captionSizeBytes` and
  `captionQh1` beside a record's `captionWindows`, `sizeBytes` and `qh1` beside those of a deletion's
  `captionsRead` -, taken from the open file before the first window and again after the last; and each window counts
  its interlaced frames (`interlacedFrames`). Windows that name no file, or leave a count out, tell nothing, as if
  they had not been read (`windows_tell`); windows that name another file than the record's keep the original for
  both of the gate's own keys (`windows_of_another`).

  **What no scan sees**, and no "none" speaks of: a T.35 message of another country, provider or identifier than the
  plan's, DirecTV's of 255 bytes or more, or one in an SEI message of another payload type, an unregistered one among
  them; MPEG user data that begins otherwise than the plan's; captions in the picture itself, line 21 in its first
  lines or burnt in; what a container keeps beside a packet, as a Matroska block's additions; a part of the file its
  demuxer does not hand on, as a second file joined to an MP4; an encrypted stream. The plan names them too
  (`scan.words.notSeen`).

  **What is known.** A window, a scan or a caption stream that shows captions says them, as before; and windows
  still say what they say of fields. None is known only where the windows, or the whole decoded read, tell none
  by the plan AND a scan of every packet tells none, of a file on the closed lists (`read_tells_none`). A read
  without `captionScan` or `scan` is one of windows alone: a sample, not known. A deletion's read that was made and
  does not say none clearly - its windows failed, its scan was cut short or is not of this file - takes "known" away,
  whatever the record and every other read say; and so does such a scan the record keeps.

  **When.** The scan reads every byte of an original, so it is asked for only when its deletion is considered,
  never for every analysis. Its bounds are its own: one thread, 1280 MiB, two hours of CPU, 120 s without a byte
  and six hours at most; one that is hit means not known.

  **The gate** keeps an original whose captions are not known, in all three copies: windows alone, whatever
  the record's essence says; a scan cut short, of too few packets, off the span, of another file, form or codec, or
  that can't be read; a codec without a signature. A deletion's read with such a scan stands for the one its record
  lacks, where that record's own windows tell none and it is the version's only source. Any field that says there are
  closed captions keeps the original, whatever the rest says: `closedCaptions` of any stream or essence of the
  record, the probe's `closed_captions`, a stream marked captions, caption side data, a package of the title
  (`captions_said`). A probe that is of another file than its record - by `format.size`, by its container, by its
  bytes against `probe.sha256` - lets nothing go (`probe_of_another`).

  **Fields** are asked of every frame, or not known. A field order of `progressive`, windows without an interlaced
  frame and a package without a scan prove nothing of the frames between two windows. An original goes only where a
  package of its title carries the scan of a read-through of that very file, every frame of it, that found it
  progressive (`frames_proven`): `found` is `progressive` and `done` is `none` or `progressive`; `verified` is `ok`
  and `complete` with `frames = packets - leading`, at most 16 leading; it counted no chunk in fields and says so
  (`chunksInFields: 0`, not left out); it read as many packets as the container says it holds pictures, and enough to
  cover the plan's span; and `verified.sizeBytes` and `verified.qh1`, new, are the source record's. A scan of the
  package itself, of another original, of an earlier package of another file, or of a source that was converted
  (`done` any other word) proves nothing of this one. **No writer gives `verified.sizeBytes` and `verified.qh1` yet**,
  so today the gate keeps every original for `interlaced`, one that was copied without a read-through among them,
  until the transcoder reads the whole original through and names it, and the packager keeps what it says.

  A count is a whole number to 2^63 - 1, and one
  above it is not stated; a record, a probe, a package or a read of a shape no writer gives keeps the original, and
  ends none of the tools: the rebuild makes no row of an item whose record can't be read, and says it lost both keys.

  **Records that exist** stay valid as they are. One whose essence knows its picture has no captions by windows
  alone, by windows that name no file, or by an HEVC picture's `captionSignature: false`, is a note to the validator,
  and its original is kept until it was read again and a scan was made. So is a deletion dated before 2026-12-23 that
  windows alone allowed, no scan of a package proving its frames; one dated then or later is an error.

- **2026-11-16** — closed captions as an original's frames, packets and tracks carry them; what a package's
  video shows of them; what a package's picture is as far as fields go; and the deletion gate, computed by
  every reader with the same code, that keeps an original with closed captions or whose captions are not
  known, and one in fields (ADR-0015). Closed captions (EIA/CEA-608/708) are in a video stream itself, an
  A53 `cc_data` with each picture, and nothing in a container says so: ffprobe gives a stream's
  `closed_captions` (7.1) only once it has decoded a frame of it, and (9.0) not at all, so a source
  record, made from a probe that decodes no frame, said none of an original that had them. An encoder may
  write caption data only where there is text, so the first frames of a programme whose captions start
  late carry none either.

  **The plan.** Every reader reads an original's captions by one plan, `library/v2/caption-windows.json`:
  data the code checks itself against, not configuration. The record logic carries the file's bytes in its
  code (`CAPTION_PLAN_JSON`) and its tests hold them to the file and to its pinned sha256; every other
  reader vendors the file, pinned, and a copy that differs fails its build; nothing reads it from a path a
  setting could change. The plan's picture is the stored probe's film (`film_of`): its one video stream
  that is no cover by the closed lists' rule (`attached_picture`: marked by the attached_pic disposition or
  by both a filename and a mimetype tag, of a cover's codec - mjpeg, png, bmp -, of at most one frame and no
  DURATION tag), wherever a cover lies; where two streams could each be it there is no plan. The plan's span is what the gate knows without reading
  (`plan_of`): the stored probe's picture `start_time` (the format's where the picture gives none) to that plus its `duration`
  (where the picture gives none, the record's `container.durationMs`, and the format's duration only where
  the record gives none; of a Matroska file whose sound runs on for up to 10 s, the end the picture's own tag gives,
  `picture_ends`); its frame step (`frameStep`) is one over the probe's picture `avg_frame_rate`,
  or its `r_frame_rate` only where `avg_frame_rate` is exactly `"0/0"`, each a ratio of digits alone, which
  the gate knows without reading too; an `avg_frame_rate` that is missing or no such ratio gives no plan,
  with no fallback, and so does a stated rate below one frame a second (0/1 included); without a plan the
  read is not known - no reader measures a frame step of its own, which the gate could not check. Six windows on it (`plan_places`): the start, at the start itself and never capped
  by the tail, then 10, 30, 50, 70 and 90 % of the span, each at most 30 s short of its end - never half
  the span or any other share of it -, each the 48 packets decoded from the keyframe its seek lands on, at
  least half of them and 24 frames (`packetsShare`, `minFrames`); one that decodes fewer is read once more, a gop
  further (`again`). A reader measures the first frame
  of its start and the end of the picture's last video packet, and reports that span beside the file's
  length: a read whose measured span does not lie with both its start and its end within one frame step
  and 0.5 s (`endTolerance`) of the plan's start and end fails and tells nothing. It reports its gop too: the longest run
  between two keyframes among the picture's first 1200 packets, 0 where they list fewer than two. A
  window counts only where its first frame lies at its place by the plan's slack (`placeSlack`,
  `window_lands`): within max(10 s, gop + 0.5 s) of it, before or after, or up to 30 s before it where the
  packets from its seek show no keyframe between its first frame and its place (`keyframeBefore`); of a
  gop of 0 only at its own place, within the tolerance, so a file whose gop is 0 never tells none of
  windows that overlap or don't start at their places. Where two places lie closer than a window reaches -
  48 frame steps, the gop and 0.5 s (`shortReach`, `plan_short`), as on a span too short for six disjoint
  windows at most 30 s short of its end -, the picture is read whole, every packet counted and decoded:
  one window at 0 with `whole: true`, its `packets` and its `leading` pictures, which stands for the six. Every read - a window's,
  the keyframe listings, the end's and the short picture's whole read - runs under the same bounds, on
  every side: one thread, 1280 MiB of address space, 600 s of CPU time and 180 s of wall time a read; a
  bound that is hit means not known, never none. The read of every packet of an HEVC picture for a
  caption signature, which is deferred, is not bound by them: it gets a bound of its own once its form is
  fixed. A record keeps
  each window as `{at, start, end, frames, captions, interlacedFrames, repeatFrames, keyframeBefore}` (a whole read with
  `whole` and `packets`), beside the span the read measured (`captionSpan`) and its gop (`captionGop`); a
  deletion's `captionsRead` carries `span` and `gop` the same way. A window that decoded none
  (`frames: 0`) failed, the record logic writes it with `captions: false`, a reader may write `null`, and
  an entry that is no window is kept as a failed one, never dropped.

  Windows tell that a picture carries no captions only by the plan (`windows_tell_none`), over the plan's
  span of the record's probe: a read whose span is the plan's within the tolerance; all six windows, one
  at each place as above, on frames of their own (their spans disjoint and rising), each of at least half
  its 48 packets and 24 frames, none showing captions, of a picture whose places are not too close; or
  the whole read, complete (`wholeComplete`, `whole_complete`): it decoded every packet but the stream's
  own leading pictures - the packets before its first keyframe in decode order and the first gop's
  packets timed before that keyframe, at most 16, which the read reports as `leading` beside `packets`
  and `frames` -, or those too (packets - leading <= frames <= packets), its first frame and its end
  within the same tolerance of the plan's start and end; one that gives no leading is not complete. A whole read of a
  picture long enough for six windows is accepted too: it is the stronger proof. Anything else - five
  windows without the start, as reads made before the plan have them, four windows of a short title,
  six of a picture whose places are too close, windows on one another's frames or off their places, one
  of fewer frames than that, a span that is not the probe's, a probe without a start, a length or
  a frame rate, a whole read one packet short of its leading pictures or without them - is not known.

  **What says captions.** A window that shows them; `caption_signature`, which reads every packet of the
  picture as ffmpeg copies it for a caption signature (of an MPEG-2 picture, user data with A53, DVD or
  SCTE-20 captions; of any other, A53 in an SEI) and says so in `captionSignature`; and a subtitle or data
  stream that is closed captions of its own (`eia_608`, a `c608` or `c708` track), which says
  `closedCaptions: true`. The essence knows its captions (`closedCaptionsKnown`) where one of them says
  them, or where the windows tell none of a file on the closed lists; HEVC carries A53 in a suffix SEI its
  decoder does not export, so its windows - six or the whole picture - tell none only where its packets
  were read whole and carry no signature (`captionSignature: false`).

  **The closed lists**, the same as the analyzer's, by its names: the containers (`CONTAINERS`), the
  codecs of the film's picture (`VIDEO_CODECS`), one film beside attached pictures (`COVER_CODECS`),
  streams of captions of their own (`CAPTION_CODECS`, `CAPTION_TAGS`), the subtitle and data streams that
  carry none (`SUBTITLE_CODECS`, `DATA_CODECS`, `DATA_TAGS`), no picture of an analog capture's height
  (`VBI_HEIGHTS`), and an MP4's chapter track: a data stream is the file's chapter track, and on the list,
  only where all of these hold in the stored probe: the container is the MP4 family; the stream is
  codec_type data, codec_name bin_data, codec_tag_string text; the file has chapters; the stream's sample
  count equals the number of chapters; and it is the file's only such stream. A probe that lacks the tag
  or the count leaves it off the list. That is safe: a package's chapters come from the catalog's marks,
  read from the original's record or header, handed to the packager by the build, and kept by the
  version, so retiring an original loses none. A source record keeps what of its file is off the lists
  (`offList`, in the analyzer's names; `off_list`); a record written before says it by its container and
  streams (`record_off_list`), and can't tell a timecode or a chapter track from another data stream, so it
  stays off. A file off the lists never knows it has no captions, and the gate keeps it for both.

  **The scan.** A manifest's `scan` - what the transcoder made of the picture as far as fields go - is the
  package's, as the contract says it (`scan_block`): `done` and `found` in the transcoder's words, a word
  not known here kept as it is, how it was judged and done, the examination's counts (`idet`) and the
  read-through of the whole title (`verified`, with its `leading` pictures and its `packets`). The essence
  carries what was done (`scan`).

  **The gate** (`deletion_gate(sources, package, held)`, `held` required) is one block of code, the same
  text byte for byte in `libv2_records.py`, `validate-library-v2.py` and `library-v2-rebuild.py`, held
  equal by the tests. An original is kept - `closedCaptions` - where its closed captions are carried or
  not known (not exactly false and known), whatever its package carries: the gate does not use the
  package's captions. An original in fields is kept - `interlaced` - whatever was done to make its package
  progressive: no word of `done` lets it go. Fields are read widely (`in_fields`): the record's mark; a
  field order of its record or its kept probe that is not exactly `progressive` (none given is unknown);
  a window of its picture, or of a deletion's read, that counted interlaced frames or a count that can't
  be read; and the scan of any package of the title, of other sources too, that does not let it go
  (`scan_holds`): a scan keeps it unless its `found` is exactly `progressive`, its read-through is ok and
  complete with `packets - leading <= frames <= packets` (`read_through`; one without `leading`, from before that
  rule, never is), its `done` is `progressive` or `none`, and no value of it says otherwise. A package without a scan
  proves nothing: since the entries of 2026-12-22 an original goes only where one proves every frame of it.
  `gate_holds` reads what an essence may not say: no source, a record or a probe that can't be read, a
  record whose streams are no list, one off the lists (both keys); a caption stream, a record's picture
  that carries captions (a window that shows them, a signature found) whatever its essence says, an
  essence that says it knows its captions where its record's streams don't bear that out, an HEVC picture
  whose packets were not read whole (`closedCaptions`); and in fields (`interlaced`). An original-deleted event may carry the read that
  allowed it (`captionsRead: {windows, at}`, by the plan); every read of a source is kept and the worst
  decides (`essence_as_read`).

  **The rule from 2026-11-16 on** (ADR-0015): an original-deleted event dated then or later deletes no
  original the gate keeps - closed captions carried or not known, in fields, off the lists, a record or a
  probe that can't be read; the validator refuses one that does, and notes one before that date with
  what it lost. The date is the event's `at` in UTC. An event that records an original the library never
  held - its source record keeps no fixity, it accepted nothing and carries no read, as the adopt writes
  for an original gone before the library was recorded - is history, not a deletion: a note at any date;
  a source without fixity whose original a version lists, deleted since or not, is refused, so no
  original the library held is one. From that date on an original-deleted event that names no source is
  refused: every writer names its source from then, one event a source, so the error shows when the event
  is written, and a tree's validity never changes by a later removal; an older one that names none is
  held to all of its version's sources while its folder is there, and once its version is gone it can no
  longer be held to its gate: a note. No event accepts `closedCaptions` or `interlaced` (the event schema
  refuses them too, at any date, as a schema holds no date): no deletion may give them up, and a tree
  that holds one holds an original deleted with the captions its record said it carried; the examples
  hold none. A
  read that does not tell the captions by the plan - one of five windows made before it among them - is a
  note: it tells nothing, and the deletion is held to what the records tell. The example episode whose
  picture carries captions keeps its original.

  `library-v2-rebuild.py` computes the loss of every version one of whose sources was deleted, whichever
  version's event says so, with every read of the source in the item, whichever version's event carries it
  - a removed version's too -; a deleted source whose record is gone or can't be read loses
  both, and its original counts as deleted; and a source a version is made of whose original no version
  folder lists, and no event says was deleted - a folder removed by hand - counts as deleted, its loss as
  the gate says, with a note; an event or a record that gives a key twice can't be read - the event's
  deletion stands, its read does not -, so both. The validator notes such a tree (the original is gone
  outside the record), and refuses a key given twice in a record, a
  read dated after the deletion it allowed, a read whose span is not its record's within one frame step and
  0.5 s, a kept probe that is no probe, a record whose container
  format, picture field order or offList is not its probe's, a whole read beside other windows or
  without its packets, a window that counts more frames than it decoded, a kept probe that gives a key
  twice, any record that gives NaN or Infinity (the rebuild can't read one either), and a record whose
  picture is not its probe's film or not of its codec. It holds every original-deleted event to the gate
  of the source it names, whatever became of its version: one of a version a version-removed event
  removed gets the date rule and its read the checks all the same.

  A record's picture is its first video stream not marked `attachedPic`; the record logic marks
  `attachedPic` on what the closed lists' rule calls a cover, one its filename and mimetype tags alone
  mark among them, and nothing else - not a stream the attached_pic disposition marks that is no cover -,
  so a record's picture is its probe's film. The gate holds both keys where a probe gives no one film or its film is not the record's picture, and
  closedCaptions where the film is HEVC whose packets were not read for a signature; field order is read
  off every video stream of the probe that is no cover. A number that is not finite (NaN, Infinity), or a
  whole number too large for a float, is no number to it: it counts as not stated; the loaders refuse
  1e999 as they refuse Infinity. A
  gop above 1200 packets at the frame step tells nothing, a stated rate below one frame a second gives no
  plan, a whole read needs packets enough at the frame step to cover the span - packets x frame step >=
  span - (frame step + 0.5 s) - and every picture it decoded placed in time, and a scan whose own counts say fields - chunks in fields in its read-through, or more
  top- and bottom-field pictures than whole frames in its examination - is not progressive. A cover needs
  its attached_pic mark as the number 1 or true (or both a filename and a mimetype tag), a cover's codec, a
  frame count in digits alone of at most one (a NUMBER_OF_FRAMES tag read by its start) and no DURATION
  tag, its tags read without case (two keys that differ only by it and disagree make no cover); an MP4's chapter track needs its tag exactly `text` and its count in digits alone. A read records
  the ffprobe release it ran (`captionFfprobe`, `captionsRead.ffprobe`). The fields are new and
  optional, the `$id`s are the published ones, and every record and tree written before validates as it
  is, but an original-deleted event that accepts `closedCaptions` or `interlaced`; a deletion before
  2026-11-16 of an original the gate keeps today is a note.

- **2026-11-02** — styled subtitles as they are, with their fonts. A package carried every ASS/SSA
  subtitle as a WebVTT copy alone and none of the fonts the original carried, so its essence had no
  `styledSubtitles` and no `fonts`, and the deletion gate kept every original that had them. The
  packager now keeps each styled subtitle's script beside its WebVTT copy, its text and styles as the
  stream or the file beside the original had them, and takes each font attachment out of the original
  into the package's `subs/fonts/`, its bytes as they were. A subtitle of `package.json` gains `styled`
  — `{path, format: "ass"}`, the script in `subs/` — and the package gains `fonts`, one entry per font
  file: its `path`, the `format` its bytes are (`ttf`, `otf`, `ttc`, `woff`, `woff2`, or null), the
  `names` a style or an override tag asks for it by (its family, full and PostScript names) and the
  original's stream it was taken from (`sourceStreamIndex`); both are left out where there are none, so
  a reader that shows the WebVTT copy sees the package as before. An attachment is a font by a MIME type in
  any of the words a font's carries — `font`, `opentype`, `truetype`, `sfnt`, so
  `application/vnd.ms-opentype` and `application/font-sfnt` too, not only `font/*` and
  `application/x-truetype-font` — by a font's file name (`.ttf`, `.otf`, `.ttc`, `.woff`, `.woff2`), or,
  where neither says so and no picture's MIME type makes it a cover, by its first bytes, a font's
  signature (`attachment_role`; `attachment_heads` reads them from the original through a pipe, and the
  writers pass them to `source_record` and `extra_record` as `heads`): the stream of such a font says what
  they are (`signature`, new and optional in `source.schema.json`), and the validator holds a stream's role
  to its MIME type, its name and its signature. `attachment_heads` waits for those bytes no longer than
  `HEAD_TIMEOUT` (120 s), killing an ffmpeg that gives none, and raises `AttachmentTimeout`: what the
  attachment is can't be told then, so `library-v2-from-catalog.py` records such a file as not probed,
  with a note, and the packager records none of it that time. A source counts every font so, and the packager carries
  every font a source counts. `libv2_records.py` (10) keeps them in
  the record (`styled_original`, `font_file`), and `package_essence` gives the package styled subtitles
  and fonts when it carries them for every stream of its source that has them — each styled subtitle
  stream by a subtitle made from it that keeps its original, each font attachment by a font file taken
  from it, by `sourceStreamIndex` — so a styled track kept as WebVTT alone, or a font left out, is still
  named by the deletion gate. A styled original or a font file the manifest names counts only when it
  is one of the package's own files, those its checksums list; one that is none is left out of the
  record, with a note. The validator refuses a styled original or a font file outside `subs/` or that
  the package's checksums don't list, and an essence that has styled subtitles or fonts the package
  doesn't carry for every stream of its source that has them, by the stream each was made from (of a
  source whose streams can't be told, an essence that has them while the package lists none); it and
  the media check
  find every one the package names there. `library-v2-rebuild.py` gives a subtitle row the script
  beside it (`styledPath`, `styledFormat`) and an item row the fonts of the package that plays
  (`fontAssets`), as katalog-manager's migration 053 keeps them, and `--compare` compares them where the
  export carries them. The fields are new and optional, the `$id`s are the published ones, and every
  record and tree written before validates as it is.

- **2026-11-01 (b)** — a title that says its track is no commentary. A source's audio or subtitle stream
  titled "No commentary", "without the director's commentary", "Kommentarlos", "ohne Kommentar",
  "sans commentaire" or the like was a `commentary` by its title, counted in `commentaryTracks` or
  `commentarySubtitles`, and so was the package's rendition made from it. `libv2_records.py` (9)
  reads such a title as none (`says_commentary`): a commentary word right after a negation, or past an
  article or a possessive alone ("without the director's commentary"), or a word that says it itself
  (`kommentarlos`, `commentary-free`), as the forced flag of a title such as "Non-forced" already was;
  a negation of anything else ("No Mercy commentary", "Sin City commentary") leaves it a commentary.
  A source recorded before keeps the essence it was written
  with; one that counted such a track keeps counting it, and the deletion gate names it for the
  version until the source is recorded again. The schemas are unchanged, and every record and tree
  written before validates as it is.
- **2026-11-01 (a)** — HDR10 static metadata in a package's init segments, and a commentary or an audio
  description by its disposition alone. A package's essence had the HDR10 metadata its source had
  only when the top rendition is the original's own stream, copied, in PQ, which keeps it in its
  bitstream; an encoded rendition was taken to have lost it. The packager now writes the original's
  mastering display colour volume and content light level into the init segment of every HEVC
  rendition in PQ — the sample entry's `mdcv` and `clli` boxes, where a player reads them — and says
  so: a video rendition of `package.json` gains `hdr10Metadata` (`true`; left out otherwise, and
  refused by the validator on a rendition that does not say it is in PQ), and `package_essence` gives
  the package the HDR10 metadata a source had when its top rendition is that copy or every rendition in
  PQ, the top one among them, says so — one in PQ that says nothing of it lacks it, and so does the
  package. A source's audio or subtitle stream flagged `comment` is a `commentary` by its disposition
  (`commentaryTracks`, `commentarySubtitles`), and an audio stream flagged `visual_impaired` or
  `descriptions` a `description` (`audioDescriptionTracks`), but the package's renditions made from
  them were read by their titles alone, so the deletion gate named them as lost. `libv2_records.py`
  (8) reads a manifest entry's `commentary` (audio and subtitles) and `visualImpaired` (audio), which
  the packager writes for a rendition made from such a stream, as those dispositions, in the order a
  stream is read: a subtitle forced, then for the hard of hearing, then a commentary
  (`subtitle_purpose`); an audio track a commentary, then a description (`audio_purpose`); then the
  title. It keeps a video entry's `hdr10Metadata` in the record (`video_rendition`). A manifest
  without them gives the record it gave. The field is new and optional, the `$id`s are the published
  ones, and every record and tree written before validates as it is; the episode example's platform
  package says its two rungs carry the metadata.
- **2026-10-27** — a subtitle for the hard of hearing by its disposition alone. A source's stream
  flagged `hearing_impaired` or `captions` is `sdh` by its disposition, its language one of the
  source's `sdhSubtitleLanguages`; the package's subtitle made from it was read by its forced flag and
  its title alone — `dialogue`, `assumed` for a track with no title — so the deletion gate named its
  language as lost, and packaging the title again kept it so. `libv2_records.py` (7) reads
  `hearingImpaired` in a manifest's subtitle entry, which the packager writes for a subtitle made from
  such a stream, as that disposition: the subtitle is `sdh` by `disposition`, after `forced` as a
  stream is (`subtitle_purpose`), and the package's essence names its language. A manifest without it
  gives the record it gave. The schemas are unchanged, and every record and tree written before
  validates as it is.
- **2026-10-22** — subtitles attached to a version taken in. katalog-manager attaches a subtitle to a
  title whose file was taken in before anything packaged it, in the `subs/` of that version, which has
  no package and no chain; the package added to the version later goes in beside it. The validator
  finds nothing unfinished in a version taken in whose `subs/` holds attached subtitles alone — one that
  holds anything else, or nothing, is a package that never finished, as before — and with
  `--check-media` counts them (`attached`) and with `--check-checksums` reports one whose bytes are not
  its name's, as beside a package; so does the media check, with `--checksums`.
  `library-v2-rebuild.py` gives each the row it gives one beside a package while no package of the
  title plays, so `--compare` finds the catalog's rows of them; beside a package that plays, what a
  version taken in holds is no row. `version.schema.json` says so — text, its `$id` the published
  one — every record and tree written before validates as it is, and `libv2_records.py` is unchanged.
- **2026-10-22** — the marks follow the database. A movie's or an episode's `metadata.json` carries
  `marks`: its chapters, each with the ordinal the database gives it, and its intro, recap and
  credits ranges, each with its detector, as the database holds them, in the order of the timeline.
  A version's `version.json` keeps the marks the version was made with, written once; a detector run
  again, or a person, changes them after that, and only a projection can follow. The field is new and
  optional — every record and tree written before validates as it is, a series carries none, and the
  `$id`s are the published ones. `library-v2-from-catalog.py` writes it from the export's `chapters`
  and `segments` (`marks_of()`), and `library-v2-rebuild.py` restores the database's marks from it,
  and from the version that plays only for a projection that has none, so `--projections-only`
  writes a change of them into a tree. `--compare` compares a text as a record keeps it: the writers
  of records take the whitespace around a text and a line break out of one that is a line, and keep
  no empty one, so a database's " Chapter 1", an overview followed by a tab, a label or a credited
  name with a space after it and a trailer's empty title agree with the tree made from them
  (`one_line()`, `paragraphs()`); a text that is another still differs. `libv2_records.py` is
  unchanged.

- **2026-10-20** — subtitles attached after the package completed. katalog-manager attaches a subtitle
  to a title after its package completed (its migration 048): the file goes into the `subs/` of the
  version that plays, as `attached-<sha256>.<lang>[.forced][.sdh].vtt`, named by the hash of its
  bytes, and a new version of the same file gets a copy; `checksums.sha256` and `package.json` never
  list it and are never written again for it. Every change of the schemas is text —
  `package.schema.json` and `version.schema.json` say so — the `$id`s are the published ones, and
  every record and tree written before validates as it is. `libv2_records.py` (6) gains
  `ATTACHED_SUBTITLE_RE` and `attached_subtitle()`: `chain_problems()` leaves a version's attached
  subtitle out of what it holds against the checksums — or, pending, against what the record counted
  — and with `full` holds its bytes to its name; `fill_checksums()` neither reads nor lists one
  (`package_files()` takes `outside`), so a folder with one is filled byte for byte as it would be
  without it, and one without is filled as before; every record it writes is the one before.
  `library-v2-fill-checksums.py` needs the module at 6. The validator (`--check-media`) and the media
  check count attached subtitles apart from the package's files (`attached`), and with
  `--check-checksums` and `--checksums` report one whose bytes are not its name's as a problem of its
  own; a file so named anywhere else is as unexpected as before. The sweep never removes one: a
  deleted item's folder, a removed version's or an unfinished one that holds one is left alone, and a
  target one was written into while it was quarantined is put back. `library-v2-rebuild.py` gives
  every subtitle row what the catalog keeps since that migration — `isSdh`, `origin`, `versionId`,
  `sha256`, `attachedBy`, `attachedAt` — an attached subtitle's from its name and folder, leaving
  empty what no record holds (`origin`, its label, `attachedBy`, `attachedAt`), and `--compare`
  compares attached rows apart, as `attachedSubtitles`, never in what no record holds, and the new
  fields of every other subtitle row only where the export carries them.
- **2026-10-13** — a library adopted beside the one before it. `package.json`'s `checksums` may say
  `"pending": true` in place of `sha256`: a package adopted before anything hashed its files has no
  `checksums.sha256` yet, and its record counts the files that file will list and their bytes. The
  form is new and optional — every record written before validates as it is, and the `$id`s are the
  published ones. `libv2_records.py` (4) takes `pending` in `checksums()` and `package_record()`,
  gains `package_listing()` (a package's files and sizes, nothing read), `checksums_pending()` and
  `fill_checksums()`, and `chain_problems()` holds a pending folder to what its record counted; a
  record written without `pending` is byte for byte the one before. `library-v2-from-catalog.py
  --platform` gains `--checksums pending` and `--originals link`, whose plans carry the move kind
  `link` — a hard link in place of the rename of an original and of a subtitle file that came with
  it, so the library before keeps its files; a plan written without the two is the one before.
  `--originals prelinked` is for a store that is one filesystem with the library only where its disk
  is: the run lists the links to make there before the adopt (`links.tsv`), and its plans hold none.
  `library-v2-fill-checksums.py --jobs N` reads N files of a folder at a time, and says how fast it
  read; `libv2_records.py` (5) takes `jobs` in `package_files()` and `fill_checksums()`, and every
  record it writes is the one before.
  `library-v2-from-catalog.py --platform` takes `--jobs N`, which probes N originals at a time ahead
  of the staging, and `--probe-cache FILE`, which keeps what each probe said by the original's path,
  size and modification time, so a stage after a dry run probes none again; `library-v2-rebuild.py`
  takes `--shard aa`, which reads one shard of the tree and the people its items credit, to compare a
  catalog too large for one export shard by shard.
  A stage also reports a package it could read and the adopt could not move — the user it runs as,
  which the adopt runs as too, may not write into the package's folder, the one above it or one of
  the folders that move — as the problem *package folder not writable*: a store another user wrote
  without group write.
  `library-v2-fill-checksums.py` is new: it hashes the pending packages and closes their chains,
  journaled, in the hours it is given. The validator and the media check count pending packages as
  a note, hold them to the files and bytes their records counted, refuse a checksums file beside a
  pending record and a pending extra, and take `--no-pending` and `--shared-originals`.
  `library-v2-rebuild.py --compare` no longer compares a person's `tmdbFetchedAt` and
  `tmdbChangedAt`: the catalog moves both every time it asks its source about a person and projects
  again only when a value changed, so a current projection differed in them the day after.
- **2026-10-08 (b)** — one file, several episodes, and no disc images. A file that holds two episodes or
  more — two episodes cut as one have no clean boundary — is never split: it is packaged once and serves
  every episode it holds. The published contract had the fields, and the texts now say how they fit
  together: the file is its holder's, the first episode it covers, whose folder keeps its source and
  versions, and the source's `covers` lists the episodes it holds in episode order, the holder first;
  every other episode it covers keeps its own item and projection, and no source or version.
  `metadata.json`'s `library` gains `coveredBy`, optional and an episode's only: the holder, absent or
  null for an episode whose file is its own. A covered episode's `primaryVersionId` names a version of
  its holder made from a source that covers it, its `versionLabels` the holder's versions, and the
  holder's `numbering` ends, as `episodeEnd`, where the last episode its file covers sits. Every change
  is text, or a field that is new and optional — the one constraint added keeps `coveredBy` off a movie
  and a series — so the `$id`s are the published ones and every record written before validates as it
  is. `libv2_records.py` (3) takes `covers` in `source_record()`, and its `naming` reads a range as the
  catalog's scanner does — each episode after the one before, at most ten from the first to the last,
  `S05E15E16E17` from 15 to 17, never `-720p` or `-264` — so a source's `naming` says the range the
  catalog links the file's episodes by; a record of a name the two readings differ on is written
  otherwise than before, and every other record byte for byte. The validator holds a file of several
  episodes to its holder and the episodes it covers, and says as a note where a source and a projection
  merely part — an episode unlinked since — where an `episodeEnd` is one no covered episode explains,
  and where a holder has no source yet; the rebuild links a covered episode's row to its holder
  (`coveredBy`) from the source that covers it, and `--compare` compares the link where the export
  carries one; the sweep keeps a version the projection of an episode its file covers names.
  `library-v2-from-catalog.py --platform` stages a file of several episodes in its holder's folder —
  which episodes, from the export's `coveredBy`, else from the numbering of the name its original
  arrived under — with `covers` in its plan's `db.sources`, each covered episode as its record and its
  projection alone, and two problem classes: *covered episode missing*, an episode the name numbers that
  the export does not hold, and *disc image*, an item whose original is a disc image (`.iso`, `.img`),
  left out of the plan until its owner converts it; the report counts what it staged as `covering` and
  `covered`. The examples show a double episode: the second episode's file holds the third, which has a
  folder of its own and nothing in it but its record and its projection.
- **2026-10-08 (a)** — an original lives in its version folder, and nothing is named as it arrived.
  This takes back the rule of 2026-10-06 (a) that an original never enters the library: the
  published model holds, and a version folder is the one place its media lives — its original, the
  package made from it, or both. The platform renames an original into its version folder when the
  first record of its title is made, with its package or alone — a version taken in before anything
  packaged it holds `version.json` and its original, its package added to it later — and deletes it
  from there once its package is recorded; a re-package is a new folder that keeps none, and a
  version folder that still holds an original is never removed. No file is named as it arrived and
  no record names one so: an original is `original.<ext>`, `original-<n>.<ext>` for a part, in its
  folder, in its source's `file.name`, in `originalFiles` and in `packagedFrom`; a source keeps a
  copy of each subtitle file that came with its original as
  `subtitle-<n>.<lang>[.forced][.sdh].<ext>`, without `originalName`, and of nothing else beside it;
  it writes no `origin`, no record keeps a container's title tag, and a source's probe is the tool's
  output with `format.filename` the library's name and no title tag. The schema texts say so — every
  change is text, the `$id`s are the published ones, and every record written before validates
  against the schemas as it is. `libv2_records.py` (2) makes the names — `library_original_name`,
  `subtitle_copy_name`, `scrub_probe` — and its builders use them; `library-v2-from-catalog.py
  --platform` moves each original into its version folder, packaged or not, and plans a title
  nothing packaged yet as a version taken in; the validator holds every record to the names and
  accepts a version holding its original alone; the sweep never removes a version folder that still
  holds an original, nor reads a version taken in as unfinished; the rebuild reads an original's
  deletion as its source's, whichever folder kept it, and `--compare` compares only whether a
  trailer has its local copy. `library-v2-neutral-names.py` is new: it gives a tree written before
  2026-10-08 the names, journaled, and the validator names it wherever a tree fails the rule. The
  examples show it: the second episode established with its original beside its package and
  re-packaged into a folder that keeps none, the original then deleted from the first, and a third
  episode taken in.
- **2026-10-06 (d)** — an image is listed as every kind it is. `library-v2-from-catalog.py` listed
  byte-identical images once, as the kind the export named first, so a title whose backdrop is its
  poster's bytes — as the catalog makes an episode's — lost that it has a backdrop, and `--compare`
  found the database's backdrop where storage had the poster. Every artwork row is now an image
  entry of its kind: rows of several kinds with one image's bytes share the one file their hash
  names, and `metadata.json` lists its images by kind, then file, whatever order the export lists
  them in. The validator and the media check accept a file that several kinds list, and still refuse
  a kind listing a file twice — in a series, twice for the series itself or for one season — and a
  listed file that is not there. The rebuild gives every kind back, and `--compare` matches an image
  row by its bytes and its kind, so a kind the tree lacks is missing. `library-v2-from-v1.py` keeps
  every kind of byte-identical v1 images the same way. Every tree that validated before still does.
- **2026-10-06 (c)** — a subtitle's default is the database's. Which subtitle a viewer gets is
  behaviour: the player's rule, or a default a person chose, which the database keeps for the rows
  it holds — the platform's adopt carries it over. No record holds it; a package's `default` is only
  what its playlist says. `library-v2-rebuild.py` now writes every subtitle row with `isDefault`
  false, so a database rebuilt from the tree has lost the defaults people chose, and `--compare`
  never compares a subtitle row's `isDefault`, whatever `--ignore-fields` says. No record changes.
- **2026-10-06 (b)** — a removed version keeps its history. The validator rejected the tree a
  version's removal leaves: once a `version-removed` event retired a version and its folder was
  deleted, the events that had named it — the supersession of its package, the deletion of its
  original — were reported as naming no version and no package. They are the version's history, so
  they stay valid: an event may name a version a `version-removed` event of the same item removed, by
  its `versionId`, and its package by the `packageId` an event of the item names beside it, as its
  subject or as its successor. A removal among another item's events removes nothing, and a version
  that was never there is still an error. `event.schema.json` says so where it says how events apply;
  every tree that validated before still does.
- **2026-10-06 (a)** — the platform writes the library. The format described a library its tools
  write; the platform's own writers — the packager, the catalog's projector and retire job — keep no
  original in the library: an original waits outside the record until its package is recorded, and
  is deleted then. Every change is additive, so every tree written before validates as it is.
  `package.json` gains what the packager's playlist says: `renditions.audioSurround` (5.1 companions
  in an audio group of their own), a rendition's `group` and `name`, a video rendition's
  `peakBitrateBps`, `videoRange`, `label` and `encoder`, a subtitle's `name`, `hls` and
  `fromSidecar` (the copy of the sidecar it was made from, which its source folder keeps), and `hls`,
  the HLS layout. `extra.json` gains `packagedFrom`, the original a package-only extra was made from.
  `metadata.json` gains `externalIds`, the reference ids the item has now, which `item.json` cannot
  follow; the rebuild prefers them. An `original-deleted` event for a version that never kept its
  original names the source whose original was deleted outside the record. A source record may lack
  its file's fixity when `probe.note` says why: an original that was gone before the library recorded
  it. The validator holds each of these to its rule, and reads past `.work/` and every dot-entry at
  the library root. `libv2_records.py` is new: the record logic the packager vendors byte for byte —
  stream, essence, losses, the deletion gate, and builders for every record a package run writes —
  which `library-v2-from-catalog.py` now uses; a package's 5.1 companions count for what it carries,
  and its copied PQ stream keeps the HDR10 metadata its original had. `library-v2-from-catalog.py
  --platform` stages the platform's library from the store before it for katalog-manager to adopt;
  `library-v2-rebuild.py --arrivals-root` leaves the arrivals out of `--compare`, never compares a
  retired original's row, and gives a subtitle made from a sidecar its row once the original is gone;
  the sweep quarantines under `.work/quarantine/` and collects the folders of removed versions. The
  examples show it: a deleted scene kept as its package, and an episode whose original was deleted
  outside the record, its package with a 5.1 companion and a subtitle made from a sidecar.
- **2026-10-03 (a)** — credits are general. A credit could say that a person acted or directed, in a
  free string, and nothing of what they did in the source's own words. A credit's `role` is now a
  token of an open vocabulary, `^[a-z][a-z0-9-]{0,39}$`: the well-known roles, in the order a reader
  lists them, are actor, creator, director, writer, producer, composer, cinematographer and editor,
  any other token is valid, and a reader shows one it does not know generically. A credit gains
  `job`, the source's own words — several jobs of one person in one role joined with `", "` — and
  `episodeCount`, how many of a series' episodes credit the person in that role; `character` joins a
  series' characters with `" / "`, and `order` is the billing order within the role. Both new fields
  are optional, so a tree written before validates as it is. `library-v2-from-catalog.py` maps the
  export's new fields — an export from before, with only `personId`, `name` and `role`, leaves them
  null — and writes the credits in the order a reader shows them, so the same credits make the same
  file whatever order the export lists them in. The rebuild gives every field back, and `--compare`
  matches a credit by its person and role, where it matched by name and role: a changed name is that
  credit changed, and namesakes stay apart. The new fields are compared where the export carries
  them; a tree from before them reads, against an export that has them, as the database knowing
  more, until `--projections-only` projects it again. The examples credit the series' creator, a new
  fictional person who wrote some of it too, and the lead's character and episode count.
- **2026-10-02 (h)** — projecting a tree again. A stale projection is fixed by projecting again, and
  nothing could do that without writing the records too. `library-v2-from-catalog.py
  --projections-only` rewrites the projections of the items and people the tree already holds —
  `metadata.json` and the images in `metadata/`, `person.json` and its portraits — from the export,
  each replaced whole through a temporary file and a rename, and never writes or touches a record
  written once or a checksums file; an item or a person the tree does not hold is skipped with a
  note. Images already there are left as they are, and one a projection drops is left for the sweep.
  Which version plays by default stays the one the projection on storage names while that version is
  there. A stale projection `--compare` reports is gone after one run; `--people-only` is unchanged.
  No schema changes.
- **2026-10-02 (g)** — the catalog deletes a person no title credits any more, and logs them. This
  replaces "a person is never an orphan and never swept". Entries of the export's `deletedItems` gain
  `type`: an item's own (`movie`, `series`, `episode`), or `person`; an entry without one is an
  item's, as in an export from before. `library-v2-rebuild.py --compare` calls a person folder only on
  storage whose id the log names as a person's, with nothing in it newer than that deletion —
  `person.json`'s `asOf`, `databaseUpdatedAt` and TMDB `fetchedAt`, each image's `fetchedAt`, the time
  of a file that states none — an **orphan**, and notes the item records on storage that still credit
  them. `library-v2-sweep.py` removes such a folder through the quarantine once the deletion is older
  than the grace and no item record on storage credits the person — re-checked last, once every other
  target is settled, so a deleted item that credits a deleted person goes in the same sweep and an
  item put back keeps them. A person an untyped entry names stays unreferenced and is never swept, as
  before. No schema changes.
- **2026-10-02 (f)** — a projection says how fresh it is. A person's biography and portraits change
  — a new role, a death, a new photo — and the database refreshes from TMDB first and projects after,
  but a projection could not say which state of the database it reflects, so a verification could
  not tell a stale projection from a current one. `metadata.json` and `person.json` gain, from shared
  definitions in `defs`, `databaseUpdatedAt`, the modification time of the row the projection
  reflects, and `sources`, per reference source (`tmdb` for now) when the database last fetched the
  entity (`fetchedAt`) and the day the source last reported a change to it (`changedAt`). The shared
  image object gains `primary` — at most one of a kind in a projection, in a series one per kind and
  season, a rule the validator holds — and its `origin` becomes an object, `{source: tmdb | manual |
  file | legacy-catalog, ref, fetchedAt}`, so a refresh tells the source replacing an image from a
  person picking another. `person.json` gains `knownForDepartment`, and a credit's `name` is
  documented as the name as recorded for that title, a reader preferring the person's current name in
  `person.json`. Every new field is optional and the string form of an image's origin, the source
  alone, stays valid, so the trees written before validate as they are; the next projection writes
  the new fields. `library-v2-from-catalog.py` maps the export's new `people` list in full into
  `person.json`, and every row's `modifiedAt` (and `tmdbFetchedAt`, `tmdbChangedAt`) into its
  projection; `library-v2-from-v1.py` writes the origin as the object. The rebuild gives all of it
  back as rows, and `--compare` gains two classes, **stale projection** — the row was modified since,
  fixed by projecting again, never by editing the file — and **projection ahead of the database**,
  compares a person in every field the people list carries, and counts a projection's
  `databaseUpdatedAt` and TMDB `fetchedAt` among the moments that tell an orphan from a loss, as the
  sweep does.
- **2026-10-02 (e)** — an extra says what it holds, where it came from, and when it is gone. An
  extra is written once, so these had to be in it before anything real is migrated. `extra.json`
  gains `originals`, required: for each of its `originalFiles`, the name, size and fixity (`qh1`, the
  `sha256` when known) as a source record describes its file, so the quick media check verifies an
  extra's original by its size and `qh1` without `--checksums`, as it does a version's. It gains an
  optional `origin` — `kind: link` with `site`, `externalId`, `url` and `fetchedAt` — that
  `library-v2-from-catalog.py` fills for a downloaded trailer, so the rebuild gives the trailer link
  its `localPath` back, and `--compare`, which compares that `localPath` by its file name, no longer
  reports it. `event.schema.json` gains the kind `extra-removed`, subject an `extraId` (which only it
  and a note may carry): a reader ignores that extra's folder, gone or not, the rebuild gives it no
  row, and the sweep collects a folder that is still there. Packaging an extra kept only as its
  original later is a new extra folder and an `extra-removed` event for the old one.
- **2026-10-02 (d)** — bonus material. A featurette, a making-of or a trailer that is a file of its
  own had no place in the record. `extra.schema.json` is new: `extras/<extraId>/extra.json`
  (`zaentrum.library.extra/2`), inside the folder of the movie or series it belongs to — never an
  episode's, and never an item of its own — with `kind`, `title`, `localizedTitles`, `language`,
  `runtimeMs`, a series' `seasonNumber`, the `originalFiles` kept beside it and, when the original
  was probed, the `container`, `streams`, `fidelity`, `essence` and `probe` a source record carries.
  The folder is written once, like a version's, holding the original and/or a package whose
  `package.json` is the same record a version's is; its `checksums.sha256` lists `extra.json` and
  every file beside it, the originals included, never itself, `package.json` or `.complete`. A
  packaged extra is finished by its `.complete`, one kept only as its original by its checksums
  file, written last. `metadata.json`'s `library` gains `extras` (movie and series only), per extraId
  the `order`, `hidden` and `label` a person decided; an extra it does not list is shown after the
  ordered ones, in the order the extras were taken in. `videos[]` stays the place for online videos
  and a package's `trailers` stay as they are. The validator, the media check, the rebuild (rows
  JSON only, not compared: the catalog has no extras table yet) and the sweep (an extra's package
  that never finished, and nothing else in an extra) know extras; the upgrade leaves them alone, and
  `library-v2-from-catalog.py` writes a downloaded trailer as an extra of kind `trailer`.
- **2026-10-02 (c)** — garbage, and telling an orphan from a loss. Deleting an item never removed its
  folder, and a rebuild could not tell a folder the database deleted from one it lost. The catalog
  export now carries the database's deletion log, `deletedItems: [{id, deletedAt, deletedBy}]` —
  `null` on a catalog that keeps none yet — and `library-v2-rebuild.py --compare` sorts every item
  only on storage into **orphan** (in the log, nothing in its folder newer than the deletion: safe
  to remove) or **lost** (anything else: restore it), and every item only in the database into
  **missing record**; only lost and missing fail it. People are never orphans: a person nothing the
  database holds credits is unreferenced and kept. `library-v2-sweep.py` is new: it finds the folders
  of orphans, version folders that never finished and images no projection lists, each older than a
  grace period, and with `--apply` removes them through a quarantine it checks again before deleting.
  Format: an image named by its own hash that a projection no longer lists is a validator note, not
  an error — it is what the sweep collects — and so is a package without its `.complete`; a
  `_swept/` quarantine at the root is reported until the next `--apply` finishes it.
- **2026-10-02 (b)** — the records themselves are protected. A version's `checksums.sha256` covered
  its package files but not `version.json` or `package.json`, the files a rebuild trusts. Now every
  folder written once carries the checksums of its records, written with them, so `sha256sum -c` in
  any of them proves it. The item folder gains `checksums.sha256`, listing exactly `item.json`.
  **Each source becomes a folder**, `sources/<sourceId>/`, holding `source.json` (it was
  `sources/<sourceId>.json`), the probe, the sidecars and a `checksums.sha256` over all of them; the
  probe and sidecar paths in the record are unchanged. **Each event becomes a folder**,
  `events/<YYYYMMDDTHHMMSSZ>-<eventId8>-<kind>/` holding `event.json` and a `checksums.sha256` over it —
  a checksums file shared by all of an item's events would change with each new one — and the first
  eight characters of the eventId are now always in the name, so two events never share a folder. A
  version's `checksums.sha256` additionally lists `version.json` and **no longer lists `.complete`**,
  which now holds `sha256:<hex>` of `package.json`: one chain, `.complete` → `package.json` →
  `checksums.sha256` → `version.json` and every package file, in which no link can be listed below
  itself. `checksums.files` and `checksums.bytes` count `version.json`; the package's `sizeBytes` still
  counts its own files only. Projections stay uncovered on purpose: they are replaced whole, and an
  image is named by its own hash. The validator and `library-v2-media-check.py` enforce every link,
  `library-v2-rebuild.py` still reads the old layout so a backup from before can be restored, and
  `library-v2-upgrade.py` upgrades a tree in place. Nothing had been adopted as published, so the
  layout could change.
- **2026-10-02 (a)** — people are recorded. A credit carried only a `personId` and a name, so a
  database loss took every biography and portrait with it. `person.schema.json` is new:
  `people/<aa>/<personId>/person.json` (`zaentrum.library.person/2`), a category beside `movies/` and
  `series/` with the same id and shard rules, holding the person as the database projects them —
  `name`, `sortName`, `alsoKnownAs`, `birthDate`, `deathDate`, `birthPlace`, `biography` keyed by
  language, `externalIds` (`tmdbPerson`, `imdb` as an `nm…` id, `tvdb`, `wikidata`), the portraits
  beside it (`kind: profile`), `curation` and `fieldOrigins` — and no credits, which stay the items'.
  The image object, `curation` and `fieldOrigins` move to `defs` so `metadata.json` and `person.json`
  share them; each document narrows the image `kind` to its own. A credit whose person has no record
  is a validator note, not an error. `library-v2-from-catalog.py` writes a record for every person
  the export credits (and every person a top-level `people` list holds), `--people-only` writes just
  those into an existing tree, and `library-v2-rebuild.py` restores and compares people rows.

- **2026-09-21 (c)** — the gate is computed, not recorded. `lostIfOriginalDeleted` is gone from both
  `version.json` and `package.json`: it is the sources' essence minus the package's, which a reader
  computes from the records beside it, and recording it on the version fought the write order (the
  analyzer writes `version.json` before the packager writes `package.json`). What stays is the fact —
  `accepted` on an `original-deleted` event — now named in essence terms and required only to be a
  **subset** of the gate, so someone who measures again and accepts less is not rejected. The
  series-level `library.orderings` map is gone too: `defaultOrdering` is a decision and stays, but the
  orderings themselves are the episodes' own `library.numbering`, which is the one place they are
  written; what is left to check is that an episode does not contradict the numbers its `item.json`
  was created with and that no two episodes of a series claim one place in one ordering.
  `source.json` gains `naming`, how the file's own name numbered what it holds (`S07E23-24`) — a fact
  about the bytes, and often the only record of how a release was numbered — and `item.json` gains
  `provenance` (`migratedFrom`, `legacyItemId`, `migratedAt`, `legacyCreatedBy`), so a tree built by
  migrating an old catalog keeps the old ids. `checksums.files` and `checksums.bytes` keep their v1
  names, which read as a pair; the metadata image field stays `sizeBytes`.
- **2026-09-21 (b)** — the decisions a rebuild could not recover. `metadata.json` gains `library`:
  `primaryVersionId` (which version plays when the viewer does not choose), `versionLabels`
  (versionId → the label a person set; every other version is labelled at read time from its edition
  and presentation), `match` (v1's matched / unmatched / manual / disputed, so a re-sync cannot
  overwrite a human decision), `reference` (v1's published runtime and where it came from), and for
  a series `defaultOrdering`, with each episode's place in every ordering under `numbering`,
  `episodeEnd` included. They are projections, not records: a changed decision replaces the file
  rather than editing anything written once. `version.json` gains `completeness`
  (complete / truncated / suspect, measured — a version nobody measured leaves it out) and replaces
  `originalFile` with `originalFiles`, an ordered array, so a version split across parts can say what
  is in its folder. `event.schema.json` gains
  the kind `version-removed`, so a deleted version folder leaves a trace, and `package-superseded`
  now carries `supersededBy` (versionId + packageId), so a reader never infers the successor from
  timestamps; the schema's description states the order and effect of applying events, and
  [Applying events](#applying-events) repeats it. The metadata image field `bytes` is `sizeBytes`,
  the word the rest of the format uses. `defs` gains `decidedBy` and `decision`, now shared by the
  version's edition and the projection's match.
- **2026-09-21 (a)** — first publication of the record layout, against
  [Database first, storage as the record](https://github.com/zaentrum/zaentrum/blob/main/docs/library/record.md).
  Against v1: `manifest.json` is split into `item.json`, `sources/<id>.json`,
  `versions/<id>/version.json` and `versions/<id>/package.json`; `metadata/metadata.json` moves up
  to `metadata.json` and its images are named by their content hash rather than by kind, so an
  image is written once and a replacement is a new file; `events/` is new. Every version is a
  folder, so `versions[].path` and the top-level playback fields are gone. `rev`, `audit`,
  `updatedAt`, `decision.review` and `match` are gone with the living documents they belonged to;
  the source's `state`/`deletedAt` and the package's `building`/`failed` states are gone with
  them — an unfinished package writes nothing, and a deletion is an event. `package.checksums` is
  required rather than nullable, because a record written on completion has nothing to fill in
  later. `defs` keeps v1's `uuid`, `sha256`, `timestamp`, `date`, `language`, `relPath`,
  `externalIds`, `fixity`, `essence`, `ownership` and `evidence`, and gains `fileName`,
  `subtitlePurpose`, `audioPurpose` and `purposeFrom`, which v1 kept inside `manifest.schema.json`
  and both the source and the package now share. Every playback field of the v1 manifest survives
  in `package.json` under its own name, except `packagedAt` and `packager`, which are `createdAt`
  and `packagedBy` like every other v2 record.

## License

[MPL-2.0](LICENSE).
