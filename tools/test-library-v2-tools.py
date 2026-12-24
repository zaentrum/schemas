#!/usr/bin/env python3
"""Prove the v2 library tools do what they say.

Run it with an interpreter that can import jsonschema — the cases that run validate-library-v2.py
need it, and say so when it is missing. The tools themselves use nothing but the standard library,
and these cases run them the way a pod does: as scripts, with arguments.

  python tools/test-library-v2-tools.py [section words]   # words: run only the sections they name

What it proves, and how each rule is shown to bite — every case makes the change that breaks the
rule and checks the tool notices:

  round trip     rebuilding library/v2/examples gives the rows the example set states: four items,
                 the movie's two versions, the episode whose package was superseded, and the series
                 with nothing to play — and the bonus material beside them as rows of its own, in the
                 order a viewer sees it, with what never finished left out; an episode another's file
                 covers is linked to the holder whose source covers it, whatever its projection says,
                 and plays nothing of its own
  events         each kind changes the rebuilt rows as the README says, and removing the event
                 changes them back: a superseded package reappears, a removed version reappears, a
                 deleted original becomes a playback asset again, a removed extra is a row again, and
                 a note changes nothing
  compare        an item only on storage is an orphan when the deletion log explains it and lost
                 when it does not, an item only in the database is a missing record, and only the
                 last two fail; without a log nothing on storage can be called an orphan; a person
                 only on storage is an orphan when the log names them as a person and nothing in
                 their folder is newer — an untyped entry names an item — and otherwise takes the
                 class of the items that credit them; a projection whose row was modified since is
                 stale and one that reflects a later state is ahead, and both fail, while one that
                 does not say which state it reflects fails nothing; a covered episode's link is
                 compared where the export carries one
  people         a credited person gets a record that holds what the credit knows; a people list in
                 the export fills every field it carries; --people-only touches no item record; a
                 projection that drops a portrait removes it
  people in full every field of the export's people list crosses into person.json and back into a
                 row, --compare catches a change to each one, and a person who died and got a new
                 portrait after being projected is stale until projected again; an entry of only an
                 id and a name is a valid record, and what a record cannot hold stays out of it
  projections    --projections-only writes, from the export the tree was built from, the projections
                 the build wrote, byte for byte, and changes no byte of any record nor touches one —
                 every record hashed before and after; a stale projection is gone after one run, an
                 image it drops is left for the sweep, what the tree does not hold is not created, and
                 a person a stale title still credits is swept once the title is projected again
  upgrade        a tree in the layout before 2026-10-02 (b) upgrades, piped into the pod's Python,
                 to one that validates, with every record the same record and no media read; a dry
                 run changes nothing, a stopped run is finished by the next, a second run does
                 nothing, and whatever contradicts its records is refused and left as it was
  proves itself  sha256sum -c passes in every write-once folder, and each version and packaged
                 extra is one chain
  neutral names  a tree written before 2026-10-08 is given the names the library gives its files: a
                 dry run lists every change and makes none, --apply — piped into the pod's Python —
                 leaves byte for byte the tree the record logic writes now, a copy that is no subtitle
                 kept in the run's folder, journaled; a second run does nothing, a stopped one is
                 finished by the next, two never act at once, and whatever contradicts its records is
                 refused and left as it was
  sweep          a dry run finds every kind of garbage and only it, --apply removes exactly that
                 through a quarantine it checks again — putting back what is referenced by then — and
                 finishes one an interrupted run left; whatever is referenced, younger than the
                 grace, unclassifiable, or a person the log does not name as one is left alone, with
                 the reason; a deleted person goes once no item record on storage credits them, in
                 the same sweep as a deleted item that does; of an extra, only a package that never
                 finished is ever garbage; a subtitle attached to a title is never removed, nor a
                 folder that holds one
  attached       a subtitle attached after the package completed, named by its bytes in its version's
                 subs/, is no file of the package: the record module's chain holds with it and a full
                 check holds its bytes to its name; the fill closes a pending chain beside it byte for
                 byte as it would without it, and one without as the packager wrote it, and refuses a
                 module that would count it; a file so named anywhere else is any other file
  attached rows  the rebuild gives an attached subtitle a row of its own from its name and its folder,
                 and --compare holds it apart from the package's rows, never in what no record holds
  styled rows    the rebuild gives a package's styled subtitle the script it keeps beside it, and the
                 title the fonts of the package that plays, by the ids katalog-manager gives them; a
                 script or a font outside the package is none of it; --compare compares them where the
                 export carries them, the script's path where paths are compared, a font by its place
  taken in       a subtitle attached to a version taken in before anything packaged it is counted and
                 held to its name by the media check and the validator, which find nothing unfinished
                 there, and is a row of the rebuild's while no package of the title plays; beside one
                 that plays it is none
  v1 -> v2       the v1 example tree converts, and given the names the library gives its files by
                 library-v2-neutral-names.py the result passes validate-library-v2.py and the media
                 check, the texts and the packages survive, and a second run does nothing
  catalog -> v2  an export, a package store and source files become a tree that validates; the
                 rebuild of that tree agrees with the export it came from; two runs write the same
                 bytes; an item whose original is missing keeps its texts and loses its versions; a
                 trailer the catalog downloaded becomes an extra of its movie or series, never an
                 episode's, and its link stays a link
  credits        every field of an export's credits crosses into metadata.json — the job in the
                 source's own words, the character, the billing order, a series' episode count — in
                 the order a reader shows them, whatever order the export lists them in; an export
                 from before credits were general still works, and a role, an order or a count a
                 record cannot hold is left out with a note; the rebuild gives every field back, and
                 --compare matches a credit by its person and role and catches a change to each
                 field, an export from before makes no tree differ, and a tree from before reads as
                 the database knowing more until it is projected again
  media check    every check it makes fails on a tree that breaks it and passes on one that does not
  the pieces     the JPEG and PNG header parsing, the qh1 fingerprint and the generated ids
  records        the record module the packager vendors writes, from the probes and manifests of
                 testdata/libv2_records, the source, version, package and extra records expected/
                 holds, byte for byte; each chain holds, and the check of one bites; it names an
                 original, its parts and the copy of a subtitle file as the library does, its probe
                 is the tool's output with two edits, and nothing it writes names a file as it
                 arrived; a source of a file of several episodes covers them as given, the holder
                 first; a subtitle made from a stream for the hard of hearing by its disposition alone
                 is sdh in the package's essence as in the source's, and a commentary or an audio
                 description by its disposition alone is one in both, and a title that says its track
                 is no commentary makes it none; a package carries a source's
                 HDR10 static metadata when its top rendition is the original's own stream in PQ or every
                 rendition in PQ, the top one among them, says its init segment does; piped behind a
                 tool, the module
                 has none of its names redefined by it
  closed captions and fields
                 an original whose picture carries A53 captions says none from its probe alone, and
                 does not know it; its frames decoded in five windows across its own span (its first
                 picture to the end of its last, though its file counts its duration from 0) say them,
                 of an MPEG-2 picture as of an H.264 one and of captions that start late, and its
                 record knows them; ffprobe's silence, garbage or absence tells nothing, and one that
                 stalls fails the read; each window is kept as {at, start, end, frames, captions}, at
                 a fraction from 0 to 1, one that decoded nothing as failed, so its picture does not
                 know its captions; the gate keeps an original that has them or does not know them,
                 whatever its package carries, and the validator and the rebuild agree; a
                 manifest's scan is the record's as the transcoder's contract says it, its essence
                 what was done, and an original in fields is kept whatever was done: marked, of a
                 picture whose field order is anything but progressive (none given among them, in
                 its record or its probe), or found in fields by any package's scan; one unmarked,
                 progressive and found so goes the ordinary way, and the validator and the rebuild
                 agree
  no writer's    records changed at random places and files that are no JSON end no tool with a
                 traceback, and what can't be read lets no original go
"""
import ast, base64, collections, contextlib, copy, datetime, glob, hashlib, importlib.util, io, json, os, random, re, shutil
import subprocess, sys, tempfile, time, uuid

TOOLS = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(TOOLS, "..", "library", "v2", "examples")
V1_EXAMPLES = os.path.join(TOOLS, "..", "library", "v1", "examples")
FROM_CATALOG = os.path.join(TOOLS, "library-v2-from-catalog.py")
FROM_V1 = os.path.join(TOOLS, "library-v2-from-v1.py")
REBUILD = os.path.join(TOOLS, "library-v2-rebuild.py")
MEDIA_CHECK = os.path.join(TOOLS, "library-v2-media-check.py")
UPGRADE = os.path.join(TOOLS, "library-v2-upgrade.py")
SWEEP = os.path.join(TOOLS, "library-v2-sweep.py")
VALIDATOR = os.path.join(TOOLS, "validate-library-v2.py")
RECORDS = os.path.join(TOOLS, "libv2_records.py")
NEUTRAL = os.path.join(TOOLS, "library-v2-neutral-names.py")
# The tools that import the record module the packager vendors, and so are piped behind it.
USES_RECORDS = (FROM_CATALOG, NEUTRAL)


class Tally:
    def __init__(self):
        self.passed = self.failed = self.skipped = 0

    def ok(self, name, condition, detail=""):
        if condition:
            self.passed += 1
            print(f"pass  {name}")
        else:
            self.failed += 1
            print(f"FAIL  {name}")
            if detail:
                print("        " + "\n        ".join(str(detail).strip().splitlines()[-8:]))

    def eq(self, name, got, want):
        self.ok(name, got == want, f"got {got!r}\nwant {want!r}")

    def skip(self, name, why):
        self.skipped += 1
        print(f"skip  {name}: {why}")


def load_tool(path):
    """The tools are scripts; the pieces inside them are still importable by path."""
    spec = importlib.util.spec_from_file_location("t_" + os.path.basename(path).replace("-", "_")[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(*args):
    r = subprocess.run([sys.executable, *[str(a) for a in args]], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def run_piped(tool, *args):
    """A tool the way a pod runs it: python3 - <args> < tool.py, with no file of its own to find — and a
    tool that uses the record module piped behind it, cat libv2_records.py tool.py | python3 - <args>,
    from a folder that holds no copy of the module to import."""
    body = b"".join(open(p, "rb").read() for p in ([RECORDS] if tool in USES_RECORDS else []) + [tool])
    with tempfile.TemporaryDirectory() as nowhere:
        r = subprocess.run([sys.executable, "-", *[str(a) for a in args]], input=body, capture_output=True,
                           cwd=nowhere)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def jwrite(p, doc):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)


def tree_files(root):
    """Every file under root with its bytes, for comparing two runs."""
    out = {}
    for base, dirs, files in os.walk(root):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(base, f)
            out[os.path.relpath(p, root)] = open(p, "rb").read()
    return out


def digest(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def write_sums(folder, names):
    """folder/checksums.sha256 over exactly names, as a writer would write it."""
    with open(os.path.join(folder, "checksums.sha256"), "w") as f:
        f.write("".join(f"{digest(os.path.join(folder, n))}  {n}\n" for n in sorted(names)))


def listing(folder):
    return [line.split("  ", 1)[1].rstrip("\n") for line in open(os.path.join(folder, "checksums.sha256"))]


def relist(vp, names):
    """A version's checksums over exactly names, with package.json's record of them and .complete
    closed over them again."""
    write_sums(vp, names)
    p = os.path.join(vp, "package.json")
    doc = jload(p)
    doc["checksums"].update(sha256="sha256:" + digest(os.path.join(vp, "checksums.sha256")), files=len(names),
                            bytes=sum(os.path.getsize(os.path.join(vp, n)) for n in names))
    jwrite(p, doc)
    close(vp)


def close(vp):
    with open(os.path.join(vp, ".complete"), "w") as f:
        f.write("sha256:" + digest(os.path.join(vp, "package.json")) + "\n")


SUBTITLE_TEXT = "WEBVTT\n\n00:00:01.000 --> 00:00:02.500\nGuten Tag\n"


def attach_subtitle(folder, text=SUBTITLE_TEXT, language="de", forced=False, sdh=False, where="subs"):
    """A subtitle attached after the package in the version folder completed, as katalog-manager writes
    one: in its subs/ (where, relative to folder, puts it elsewhere), named by the hash of its bytes,
    its language and its flags, and listed by nothing. Returns its path."""
    data = text.encode("utf-8")
    name = f"attached-{hashlib.sha256(data).hexdigest()}.{language}" + (".forced" if forced else "") \
        + (".sdh" if sdh else "") + ".vtt"
    path = os.path.join(folder, where, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path


def as_pending(vp):
    """The version folder as a migration adopts one whose files it did not read: no checksums.sha256, a
    package.json that counts the files and the bytes the checksums listed and says they are pending, and
    .complete over that record."""
    os.unlink(os.path.join(vp, "checksums.sha256"))
    p = os.path.join(vp, "package.json")
    doc = jload(p)
    doc["checksums"] = {k: v for k, v in doc["checksums"].items() if k != "sha256"} | {"pending": True}
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    close(vp)


def write_event(item_dir, doc):
    """events/<stamp>-<eventId8>-<kind>/: the event and the checksums written with it."""
    stamp = doc["at"].replace("-", "").replace(":", "")
    folder = os.path.join(item_dir, "events", f"{stamp}-{doc['eventId'][:8]}-{doc['kind']}")
    jwrite(os.path.join(folder, "event.json"), doc)
    with open(os.path.join(folder, "checksums.sha256"), "w") as f:
        f.write(hashlib.sha256(open(os.path.join(folder, "event.json"), "rb").read()).hexdigest() + "  event.json\n")
    return folder


def stamps(root):
    """Every file under root with its size and modification time: a file written again, even with
    the same bytes, has a new time."""
    out = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            st = os.stat(os.path.join(base, f))
            out[os.path.relpath(os.path.join(base, f), root)] = (st.st_size, st.st_mtime_ns)
    return out


def rows_of(root, *extra):
    """Rebuild a tree and return its rows, keyed by item id."""
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "rows.json")
        code, text = run(REBUILD, root, "--out", out, "--text-language", "en", *extra)
        assert code == 0, text
        doc = jload(out)
    return {r["id"]: r for r in doc["items"]}, doc


def assets(rows, kind=None):
    return sorted((iid, a["kind"], a.get("durationMs")) for iid, r in rows.items()
                  for a in r["playbackAssets"] if kind is None or a["kind"] == kind)


def have_jsonschema():
    return importlib.util.find_spec("jsonschema") is not None


def extra_of(root, kind):
    """The folder of the example extra of this kind."""
    return next(os.path.dirname(p) for p in sorted(glob.glob(os.path.join(root, "*", "*", "*", "extras", "*", "extra.json")))
                if jload(p).get("kind") == kind)


# ---------------------------------------------------------------- the pieces
def test_pieces(t):
    cat, rec = load_tool(FROM_CATALOG), load_tool(RECORDS)

    # the catalog's export keeps every key of externalIds and writes null for an id it does not
    # know; person.json leaves the key out, so the compare must not read the gap as a difference
    reb = load_tool(REBUILD)
    t.eq("an export's null reference id is no id at all, as person.json keeps it",
         reb.person_ids({"tmdbPerson": "102", "imdb": None}), {"tmdbPerson": "102"})
    t.eq("and an empty one neither", reb.person_ids({"tmdbPerson": "102", "imdb": ""}), {"tmdbPerson": "102"})

    # a JPEG that a naive scanner gets wrong: an APP0 header and a comment segment sit before the
    # SOF0 that actually carries the size, and the size is width != height so a swap shows up.
    jpeg = (b"\xff\xd8" + b"\xff\xe0" + (16).to_bytes(2, "big") + b"JFIF\x00" + b"\x00" * 9 +
            b"\xff\xfe" + (6).to_bytes(2, "big") + b"note" +
            b"\xff\xc0" + (17).to_bytes(2, "big") + b"\x08" + (480).to_bytes(2, "big") +
            (640).to_bytes(2, "big") + b"\x03" + b"\x00" * 9 + b"\xff\xd9")
    t.eq("a JPEG header gives its type and size, past the segments before it",
         cat.sniff_image(jpeg), ("image/jpeg", 640, 480))

    png = (b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR" +
           (1280).to_bytes(4, "big") + (720).to_bytes(4, "big") + b"\x08\x06\x00\x00\x00" + b"\x00" * 4)
    t.eq("a PNG header gives its type and size", cat.sniff_image(png), ("image/png", 1280, 720))
    t.eq("bytes that are not an image are not one", cat.sniff_image(b"not an image at all"), (None, None, None))
    t.eq("a truncated JPEG is a JPEG of unknown size", cat.sniff_image(b"\xff\xd8\xff\xe0\x00\x10JFIF"),
         ("image/jpeg", None, None))
    t.eq("the same parsing in the v1 converter", load_tool(FROM_V1).sniff_image(jpeg), ("image/jpeg", 640, 480))
    t.eq("and in the media check's extension table", sorted(load_tool(MEDIA_CHECK).EXT_TYPE.values()),
         ["image/jpeg", "image/png", "image/webp"])

    with tempfile.TemporaryDirectory() as tmp:
        small = os.path.join(tmp, "small")
        with open(small, "wb") as f:
            f.write(b"a" * 1000)
        big = os.path.join(tmp, "big")
        body = bytes((i * 7 + 3) % 251 for i in range(200000))
        with open(big, "wb") as f:
            f.write(body)
        t.eq("qh1 of a file smaller than the window is its bytes and its size", rec.qh1(small),
             "sha256:" + hashlib.sha256(b"a" * 1000 + (1000).to_bytes(8, "big")).hexdigest())
        t.eq("qh1 of a large file is its first and last 64 KiB and its size", rec.qh1(big),
             "sha256:" + hashlib.sha256(body[:65536] + body[-65536:] +
                                        len(body).to_bytes(8, "big")).hexdigest())
        # the rule bites: a file with the same ends and a different size is a different fingerprint
        longer = os.path.join(tmp, "longer")
        with open(longer, "wb") as f:
            f.write(body[:65536] + b"\x00" * 10 + body[65536:])
        t.ok("qh1 tells two files with the same ends and different sizes apart",
             rec.qh1(big) != rec.qh1(longer))
        t.eq("the media check computes the same fingerprint", load_tool(MEDIA_CHECK).qh1(big), rec.qh1(big))

    t.eq("a generated id is a v5 UUID of the item and a stable name",
         rec.did("item", "version", "x"),
         str(uuid.uuid5(uuid.uuid5(uuid.NAMESPACE_URL, "https://zaentrum.github.io/schemas/library"),
                        "item:version:x")))
    t.ok("a different name is a different id", rec.did("item", "version", "x") != rec.did("item", "version", "y"))
    t.eq("every tool derives ids the same way", rec.did("i", "package", "p"),
         load_tool(REBUILD).did("i", "package", "p"))

    t.eq("a file name that numbers a range says so", rec.naming("Show - S07E23-24.mkv"),
         {"scheme": "unknown", "seasonNumber": 7, "episodeNumber": 23, "episodeEnd": 24, "raw": "S07E23-24"})
    t.eq("and the ordering it used stays unknown, because the name does not say",
         rec.naming("Show 1x05.mkv"),
         {"scheme": "unknown", "seasonNumber": 1, "episodeNumber": 5, "episodeEnd": None, "raw": "1x05"})
    t.eq("a quality token is not an episode range", rec.naming("Show S01E02-1080p.mkv")["episodeEnd"], None)
    t.eq("a name that numbers nothing says nothing", rec.naming("Example Film (2024).mkv"), None)
    # the names the catalog's scanner reads (katalog-manager internal/scanner, TestEpisodeRanges), each as it
    # reads it: season, first and last episode, or nothing
    ranges = {"Show.S05E15.mkv": (5, 15, 15), "Show.S05E15-E16.mkv": (5, 15, 16), "Show.S05E15E16.mkv": (5, 15, 16),
              "Show.S05E15-16.mkv": (5, 15, 16), "Show.S05E15-E17.mkv": (5, 15, 17), "show.s05e15e16.mkv": (5, 15, 16),
              "Show.s05E15-e16.mkv": (5, 15, 16), "Show.S05E15.E16.mkv": (5, 15, 16),
              "Show S05E15 E16 The Finale.mkv": (5, 15, 16), "Show.S05E15_E16.mkv": (5, 15, 16), "Show_S05E15.mkv": None,
              "Show.S05E15E16E17.mkv": (5, 15, 17), "Show.S05E15-E16-E17.mkv": (5, 15, 17),
              "Show.S05E15-16.720p.The.Finale.mkv": (5, 15, 16), "Show.S01E01-E02.1080p.mkv": (1, 1, 2),
              "Show.S05E15-720p.mkv": (5, 15, 15), "Show.S05E15-1080p.mkv": (5, 15, 15), "Show.S05E15-2160P.mkv": (5, 15, 15),
              "Show.S05E15-576i.mkv": (5, 15, 15), "Show.S05E15-264.mkv": (5, 15, 15), "Show.S05E15-E14.mkv": (5, 15, 15),
              "Show.S05E15-E26.mkv": (5, 15, 15), "Show.S05E15-E24.mkv": (5, 15, 24), "Show.S05E15.720p.mkv": (5, 15, 15),
              "Show.S05E15-E16x.mkv": (5, 15, 15), "Show.S05E15Finale.mkv": None, "Show.S05E1500.mkv": None,
              "Big Buck Bunny (2008).mp4": None}
    read = lambda n: (lambda x: x and (x["seasonNumber"], x["episodeNumber"], x["episodeEnd"] or x["episodeNumber"]))(
        rec.naming(n))
    t.eq("a name numbers the episodes its file holds as the catalog's scanner reads them: from the first to the last, "
         "each after the one before and at most ten, never a resolution, the token standing apart",
         {n: read(n) for n in ranges}, ranges)
    t.eq("and records the token it read them from, and no end for a file of one episode",
         [(rec.naming(n)["raw"], rec.naming(n)["episodeEnd"]) for n in ("Show.S05E15E16E17.mkv", "Show.S05E15-E16x.mkv",
                                                                        "Show.S05E15-264.mkv")],
         [("S05E15E16E17", 17), ("S05E15", None), ("S05E15", None)])
    t.eq("the v1 converter reads a name the same way", load_tool(FROM_V1).Convert.naming(None, "Show - S07E23-24.mkv"),
         rec.naming("Show - S07E23-24.mkv"))

    gate = load_tool(REBUILD).deletion_gate
    known = {"closedCaptionsKnown": True}
    # an essence that states every fact, of a silent picture
    silent = dict(load_tool(RECORDS).source_essence([], []), maxVideoHeight=1080, videoBitDepth=8)
    source = dict(silent, surround=True, maxAudioChannels=6, subtitleLanguages=["de", "en"], chapters=True, **known)
    package = dict(silent, surround=False, maxAudioChannels=2, subtitleLanguages=["en"])
    t.eq("the deletion gate names what the package failed to carry", gate([source], package, {}),
         ["maxAudioChannels", "subtitleLanguages:de", "surround"])
    t.eq("a package that carries everything costs nothing",
         gate([dict(package, **known)], package, {}), [])
    t.eq("chapter marks are never a loss: the version keeps them, not the file",
         gate([dict(silent, chapters=True, **known)], silent, {}), [])


# ---------------------------------------------------------------- the records the packager writes
GOLDEN = os.path.join(TOOLS, "testdata", "libv2_records")
GOLDEN_ITEM = "f0f0f0f0-1111-4222-8333-444444444444"
GOLDEN_EXTRA = "16aa63f3-5555-4666-8777-888888888888"
GOLDEN_AT = "2026-10-06T10:00:00Z"
GOLDEN_ORIGINAL = "Example Film (2024) - 2160p.mkv"
GOLDEN_SIDECAR = "Example Film (2024) - 2160p.de.srt"
GOLDEN_COMPANION = "Example Film (2024) - 2160p.nfo"
# The records a writer builds with the module, each compared byte for byte with expected/<name>.
GOLDEN_RECORDS = {"source.json": "sources/{sid}/source.json", "ffprobe.json": "sources/{sid}/ffprobe.json",
                  "source.checksums.sha256": "sources/{sid}/checksums.sha256",
                  "version.json": "versions/{vid}/version.json",
                  "version.checksums.sha256": "versions/{vid}/checksums.sha256",
                  "package.json": "versions/{vid}/package.json", "complete": "versions/{vid}/.complete",
                  "extra.json": "extras/{xid}/extra.json", "extra.checksums.sha256": "extras/{xid}/checksums.sha256",
                  "extra.package.json": "extras/{xid}/package.json", "extra.complete": "extras/{xid}/.complete"}


def package_placeholders(folder, manifest):
    """The files of the package a manifest describes, each a placeholder holding its own path — but a
    master playlist naming its bandwidths and a trickplay track whose cues cover the duration."""
    def put(rel, body):
        p = os.path.join(folder, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(body if isinstance(body, bytes) else body.encode())
    ren = manifest["renditions"]
    for r in ren["video"] + ren["audio"] + ren.get("audioSurround", []):
        for name in ("init.mp4", "seg-00001.m4s", "playlist.m3u8"):
            put(f"{r['dir']}/{name}", f"{r['dir']}/{name}\n")
    for s in manifest.get("subtitles") or []:
        put(s["path"], f"{s['path']}\n")
        if s.get("hls"):
            put(f"{s['hls']}/playlist.m3u8", f"{s['hls']}/playlist.m3u8\n")
    put("hls/master.m3u8", "#EXTM3U\n" + "".join(f"#EXT-X-STREAM-INF:BANDWIDTH={v['peakBitrateBps'] + 192000}\n"
                                                 f"{v['id']}/playlist.m3u8\n" for v in ren["video"]))
    tp = manifest.get("trickplay")
    if tp:
        cues = manifest["durationMs"] // (tp["intervalSec"] * 1000)
        put(tp["vttPath"], "WEBVTT\n\n" + "".join(f"00:00:{i * 10:02d}.000 --> 00:00:{i * 10 + 10:02d}.000\n"
                                                  f"sprite-0000.jpg#xywh={i * 320},0,320,134\n\n" for i in range(cues)))
        put("trickplay/sprite-0000.jpg", "trickplay/sprite-0000.jpg\n")


def golden_tree(root, rec):
    """The item folder a packager writes when it establishes a version — it first packages an original
    that came with a German subtitle file and a .nfo beside it — and the folder of a trailer of the
    movie it packaged too: every record built with the record module from the fixtures' probes and
    manifests, every moment and id fixed, and the original renamed last into the version folder, under
    the name the library gives it. Returns (item folder, sourceId, versionId, notes)."""
    arrivals = os.path.join(root, "arrivals", "Example Film (2024)")
    os.makedirs(arrivals)
    original = os.path.join(arrivals, GOLDEN_ORIGINAL)
    with open(original, "wb") as f:
        f.write(bytes((i * 7 + 3) % 251 for i in range(200000)))
    with open(os.path.join(arrivals, GOLDEN_SIDECAR), "w") as f:
        f.write("1\n00:00:01,000 --> 00:00:02,000\nHallo\n")
    with open(os.path.join(arrivals, GOLDEN_COMPANION), "w") as f:
        f.write("<movie><title>Example Film</title></movie>\n")
    moment = datetime.datetime(2026, 10, 6, 9, 0, tzinfo=datetime.timezone.utc).timestamp()
    os.utime(original, (moment, moment))
    item = os.path.join(root, "library", "movies", GOLDEN_ITEM[:2], GOLDEN_ITEM)
    jwrite(os.path.join(item, "item.json"), {"schema": "zaentrum.library.item/2", "itemId": GOLDEN_ITEM, "type": "movie",
                                             "title": "Example Film", "externalIds": {}, "createdAt": GOLDEN_AT})
    write_sums(item, ["item.json"])
    jwrite(os.path.join(item, "metadata.json"), {"schema": "zaentrum.library.metadata/2", "itemId": GOLDEN_ITEM,
                                                 "type": "movie", "asOf": GOLDEN_AT,
                                                 "titles": {"primary": "Example Film"}, "images": []})

    # sources/<sourceId>/: the probe, the copy of the subtitle file — and nothing of the .nfo — the record,
    # the checksums
    sid, vid, pid = (rec.did(GOLDEN_ITEM, kind, GOLDEN_ORIGINAL) for kind in ("source", "version", "package"))
    sp = os.path.join(item, "sources", sid)
    os.makedirs(sp)
    sidecar = os.path.join(arrivals, GOLDEN_SIDECAR)
    sidecars = [rec.sidecar_entry(sid, 1, sidecar, GOLDEN_SIDECAR, "de")]
    shutil.copyfile(sidecar, os.path.join(item, sidecars[0]["file"]))
    probe = jload(os.path.join(GOLDEN, "probe.json"))
    source, raw = rec.source_record(sid, GOLDEN_ORIGINAL, os.path.getsize(original), taken_at=GOLDEN_AT,
                                    taken_by="packager", library_path=f"Example Film (2024)/{GOLDEN_ORIGINAL}",
                                    qh1=rec.qh1(original), mtime=rec.ts_of_mtime(original), probe=probe,
                                    probe_version="ffprobe version 7.1", sidecars=sidecars)
    for name, data in (("source.json", rec.json_bytes(source)), ("ffprobe.json", raw)):
        with open(os.path.join(sp, name), "wb") as f:
            f.write(data)
    sums = rec.checksums([rec.record_entry(n, open(os.path.join(sp, n), "rb").read()) for n in rec.listdir(sp)])[0]
    with open(os.path.join(sp, "checksums.sha256"), "wb") as f:
        f.write(sums)

    # versions/<versionId>/: the package, the record, then the chain — and last the original, which no link of
    # the chain lists: the version keeps it beside its package, so the package is derived
    manifest = jload(os.path.join(GOLDEN, "manifest.json"))
    vp = os.path.join(item, "versions", vid)
    package_placeholders(vp, manifest)
    version = rec.version_record(vid, source, created_at=GOLDEN_AT, created_by="katalog-manager",
                                 chapters=rec.probe_chapters(probe), chapters_from="original-file",
                                 segments=rec.segments([{"kind": "credits", "startMs": 50000, "endMs": 60000,
                                                         "source": "chapter", "confidence": 0.9, "label": None},
                                                        {"kind": "outro", "startMs": 55000, "endMs": 60000,
                                                         "source": "blackframe", "confidence": None, "label": None}]),
                                 original_files=[source["file"]["name"]])
    version_bytes = rec.json_bytes(version)
    listed = rec.package_files(vp) + [rec.record_entry("version.json", version_bytes)]
    package, notes = rec.package_record(pid, manifest, listed, source=source, role="derived",
                                        peak_bandwidth_bps=rec.peak_bandwidth(vp, manifest["hls"]["master"]),
                                        sidecars={"sub3": sidecars[0]["file"]})
    package_bytes = rec.json_bytes(package)
    for name, data in (("version.json", version_bytes), ("checksums.sha256", rec.checksums(listed)[0]),
                       ("package.json", package_bytes), (".complete", rec.complete(package_bytes))):
        with open(os.path.join(vp, name), "wb") as f:
            f.write(data)
    os.rename(original, os.path.join(vp, rec.library_original_name(GOLDEN_ORIGINAL)))

    # extras/<extraId>/: an extra keeps no original; its record names the one it was packaged from
    trailer = os.path.join(root, "arrivals", "extras", "trailer.mov")
    os.makedirs(os.path.dirname(trailer))
    with open(trailer, "wb") as f:
        f.write(b"a trailer that is only an example\n" * 100)
    xp = os.path.join(item, "extras", GOLDEN_EXTRA)
    xman = jload(os.path.join(GOLDEN, "extra-manifest.json"))
    package_placeholders(xp, xman)
    extra = rec.extra_record(GOLDEN_EXTRA, created_at="2026-10-06T08:00:00Z", created_by="katalog-manager/api",
                             kind="trailer", title="Trailer", language="zxx",
                             probe=jload(os.path.join(GOLDEN, "extra-probe.json")), probe_version="ffprobe version 7.1",
                             probed_at=GOLDEN_AT, packaged_from=[{"name": "trailer.mov", "sizeBytes": os.path.getsize(trailer),
                                                                  "fixity": {"qh1": rec.qh1(trailer)}}])
    extra_bytes = rec.json_bytes(extra)
    xlisted = rec.package_files(xp, rec.EXTRA_DIRS) + [rec.record_entry("extra.json", extra_bytes)]
    xpackage, xnotes = rec.package_record(rec.did(GOLDEN_EXTRA, "package"), xman, xlisted, source=extra,
                                          peak_bandwidth_bps=rec.peak_bandwidth(xp))
    xpackage_bytes = rec.json_bytes(xpackage)
    for name, data in (("extra.json", extra_bytes), ("checksums.sha256", rec.checksums(xlisted)[0]),
                       ("package.json", xpackage_bytes), (".complete", rec.complete(xpackage_bytes))):
        with open(os.path.join(xp, name), "wb") as f:
            f.write(data)
    return item, sid, vid, notes + xnotes


def test_records(t):
    """The records the packager writes with the module it vendors — a source, a version, its package and
    an extra — are the ones expected/ holds, byte for byte; their chains hold, and the media check finds
    the tree they make whole."""
    rec = load_tool(RECORDS)
    with tempfile.TemporaryDirectory() as tmp:
        item, sid, vid, notes = golden_tree(tmp, rec)
        for name, where in sorted(GOLDEN_RECORDS.items()):
            got = open(os.path.join(item, where.format(sid=sid, vid=vid, xid=GOLDEN_EXTRA)), "rb").read()
            want = os.path.join(GOLDEN, "expected", name)
            t.ok(f"the module writes {name} as expected/ holds it",
                 os.path.isfile(want) and got == open(want, "rb").read(),
                 got.decode("utf-8", "replace")[:600])
        t.eq("it says what it normalised: the forced track the packager flagged default",
             notes, ["subtitle sub0 was a forced track flagged default; cleared"])
        vp, xp = os.path.join(item, "versions", vid), os.path.join(item, "extras", GOLDEN_EXTRA)
        t.eq("the version's chain holds", rec.chain_problems(vp, full=True), [])
        t.eq("and the extra's", rec.chain_problems(xp, "extra.json", rec.EXTRA_DIRS, full=True), [])
        code, text = run(MEDIA_CHECK, "--checksums", os.path.join(tmp, "library"))
        t.ok("the media check finds the tree they make whole", code == 0 and text.strip().endswith("OK"), text)
        if have_jsonschema():
            code, text = run(VALIDATOR, "--check-checksums", os.path.join(tmp, "library"))
            t.ok("and validate-library-v2.py finds them valid records", code == 0 and text.strip().endswith("OK"), text)
        else:
            t.skip("and validate-library-v2.py finds them valid records", "jsonschema is not importable here")

        package = jload(os.path.join(vp, "package.json"))
        t.eq("the 5.1 companion counts for what the package carries, so surround is no loss, and the copied "
             "PQ stream keeps its HDR10 metadata: only the attached font is lost",
             (package["essence"]["surround"], package["essence"]["maxAudioChannels"],
              package["essence"]["hdr10Metadata"], [x["kind"] for x in package["fidelity"]["losses"]]),
             (True, 6, True, ["attachments-dropped"]))
        t.eq("the deletion gate is what the original carries and the package does not, and its closed captions: "
             "its source never read them, so they are not known",
             rec.deletion_gate([jload(os.path.join(item, "sources", sid, "source.json"))["essence"]], package["essence"], {}),
             ["closedCaptions", "fonts"])
        source = jload(os.path.join(item, "sources", sid, "source.json"))["essence"]
        encoded = dict(package["renditions"], video=[dict(package["renditions"]["video"][0], encoder="hevc_nvenc")])
        stereo_only = dict(encoded, audioSurround=[])
        t.eq("a re-encoded PQ stream is taken to have lost the metadata, and without the 5.1 companion so is surround; "
             "and the closed captions a source that never read them may have had",
             (rec.package_essence({"renditions": encoded, "subtitles": package["subtitles"]}, source)["hdr10Metadata"],
              rec.deletion_gate([source], rec.package_essence({"renditions": stereo_only,
                                                               "subtitles": package["subtitles"]}, source), {})),
             (False, ["closedCaptions", "fonts", "hdr10Metadata", "maxAudioChannels", "surround"]))
        t.eq("a rendition made from a sidecar names the copy the source folder keeps",
             [s.get("fromSidecar") for s in package["subtitles"]],
             [None, None, None, f"sources/{sid}/subtitle-1.de.srt"])
        recorded = jload(os.path.join(item, "sources", sid, "source.json"))
        t.eq("the source folder keeps a copy of the subtitle file that came with the original, under the name the "
             "library gives it, described without the name it came with — and nothing of the .nfo beside it",
             ([(x["file"], x["kind"], x.get("language"), x.get("purpose"), "originalName" in x) for x in recorded["sidecars"]],
              rec.listdir(os.path.join(item, "sources", sid))),
             ([(f"sources/{sid}/subtitle-1.de.srt", "subtitle", "de", "dialogue", False)],
              ["checksums.sha256", "ffprobe.json", "source.json", "subtitle-1.de.srt"]))
        t.eq("the record names the original as the library does, keeps what its name and folder claimed and no "
             "name, and not where it came from",
             (recorded["file"]["name"], "origin" in recorded, recorded["labels"]["quality"],
              recorded["container"]["title"], sorted(recorded["container"]["tags"])),
             ("original.mkv", False, "2160p", None, ["ENCODER"]))
        written = jload(os.path.join(item, "sources", sid, "ffprobe.json"))
        fixture = jload(os.path.join(GOLDEN, "probe.json"))
        t.eq("its probe is the tool's output with two edits: the library's name for the file, and no title tag",
             (written["format"].pop("filename"), written["format"]["tags"].pop("title", None),
              written == dict(fixture, format={k: v for k, v in fixture["format"].items() if k != "filename"}
                              | {"tags": {k: v for k, v in fixture["format"]["tags"].items() if k != "title"}})),
             ("original.mkv", None, True))
        t.eq("the version keeps the original beside its package, renamed in last under the same name, so the "
             "package is derived",
             (jload(os.path.join(vp, "version.json"))["originalFiles"], package["role"],
              os.path.getsize(os.path.join(vp, "original.mkv")), "original.mkv" in listing(vp)),
             (["original.mkv"], "derived", recorded["file"]["sizeBytes"], False))
        extra = jload(os.path.join(xp, "extra.json"))
        t.eq("an extra names what it was packaged from as the library names an original, and keeps no title tag",
             ([x["name"] for x in extra["packagedFrom"]], extra["container"]["title"]), (["original.mov"], None))
        arrived = [n.encode() for n in (os.path.splitext(GOLDEN_ORIGINAL)[0], "Example Film (2024)", "trailer.mov",
                                        os.path.splitext(GOLDEN_COMPANION)[1])]
        named = sorted(rel for rel, data in tree_files(os.path.join(tmp, "library")).items() if any(a in data for a in arrived))
        odd = sorted(rel for rel in tree_files(os.path.join(tmp, "library"))
                     if not all(re.fullmatch(r"[a-z0-9.-]+", part) for part in rel.split(os.sep)))
        t.eq("no file the packager wrote names the original, its folder or the trailer as they arrived, and every "
             "name in the tree is of letters, digits, dots and dashes", (named, odd), ([], []))

        # a subtitle made from a sidecar: the sidecar's own row stands for it while the original is there, so the
        # rebuild gives it none; once the original is deleted it is a row in the sidecar's language
        rows, _ = rows_of(os.path.join(tmp, "library"), "--text-language", "und")
        t.eq("the rebuild gives no row to a subtitle made from a sidecar while the original is there, and plays "
             "the original from its version folder",
             ([(x["language"], os.path.basename(x["path"])) for x in rows[GOLDEN_ITEM]["subtitleAssets"]],
              sorted((a["kind"], os.path.basename(a["path"]), a["sizeBytes"]) for a in rows[GOLDEN_ITEM]["playbackAssets"])),
             ([("eng", "0.vtt"), ("eng", "1.vtt"), ("ger", "2.sup")],
              [("packaged", "package.json", package["sizeBytes"]), ("primary", "original.mkv", recorded["file"]["sizeBytes"])]))
        os.makedirs(os.path.join(tmp, "trash"))
        os.rename(os.path.join(vp, "original.mkv"), os.path.join(tmp, "trash", "original.mkv"))
        write_event(item, {"schema": "zaentrum.library.event/2", "eventId": "0d000000-0000-4000-8000-000000000001",
                           "at": "2026-10-06T11:00:00Z", "by": "test", "kind": "original-deleted", "versionId": vid,
                           "sourceId": sid, "accepted": ["fonts"]})
        rows, _ = rows_of(os.path.join(tmp, "library"), "--text-language", "und")
        t.eq("and once the original is deleted from its version folder, a row of the package's subtitle in the "
             "sidecar's language, and the package plays alone",
             ([(x["language"], os.path.basename(x["path"])) for x in rows[GOLDEN_ITEM]["subtitleAssets"]],
              [a["kind"] for a in rows[GOLDEN_ITEM]["playbackAssets"]]),
             ([("eng", "0.vtt"), ("eng", "1.vtt"), ("ger", "2.sup"), ("de", "3.vtt")], ["packaged"]))
        if have_jsonschema():
            code, text = run(VALIDATOR, "--check-media", os.path.join(tmp, "library"))
            t.ok("and the tree its retire leaves is valid, the original named by its version and gone from it",
                 code == 0 and text.strip().endswith("OK"), text)

        # the chain check bites: a package file changed, a file nobody listed, a record changed
        with open(os.path.join(vp, "subs", "1.vtt"), "ab") as f:
            f.write(b"x")
        t.ok("a package file changed after the chain was closed is caught by the full check",
             any("subs/1.vtt does not match its checksum" in p for p in rec.chain_problems(vp, full=True))
             and not any("subs/1.vtt" in p for p in rec.chain_problems(vp)))
        with open(os.path.join(vp, "hls", "v0", "seg-00002.m4s"), "w") as f:
            f.write("x")
        t.ok("a file the checksums do not list is caught",
             "hls/v0/seg-00002.m4s is not listed in checksums.sha256" in rec.chain_problems(vp))
        with open(os.path.join(xp, "extra.json"), "a") as f:
            f.write(" ")
        t.ok("and a record changed after it was covered",
             "extra.json does not match the digest checksums.sha256 lists for it"
             in rec.chain_problems(xp, "extra.json", rec.EXTRA_DIRS))

    try:
        rec.source_record(GOLDEN_ITEM, "gone.mkv", 1, taken_at=GOLDEN_AT, taken_by="x", library_path="gone.mkv")
        refused = False
    except ValueError:
        refused = True
    t.ok("a source record without fixity is refused unless a note says why it has none", refused)
    gone, raw = rec.source_record(GOLDEN_ITEM, "Gone Film (2023).MKV", 1, taken_at=GOLDEN_AT, taken_by="x",
                                  library_path="Gone Film (2023)/Gone Film (2023).MKV",
                                  note="the original was gone before the library was recorded")
    t.ok("and with one it is a record of the file's name — the library's — and size alone",
         raw is None and "fixity" not in gone["file"] and gone["file"]["name"] == "original.mkv"
         and "origin" not in gone and gone["probe"]["note"].startswith("the original was gone"), gone)

    # a file of several episodes: the record says which, the holder first, as the database linked them
    holder, covered = "c0000000-0000-4000-8000-0000000000e2", "c0000000-0000-4000-8000-0000000000e3"
    double = lambda **kw: rec.source_record(GOLDEN_ITEM, "Example Show - S01E02-E03.mkv", 1, taken_at=GOLDEN_AT,
                                            taken_by="x", library_path="Example Show/Example Show - S01E02-E03.mkv",
                                            qh1="sha256:" + "0" * 64, **kw)[0]
    probed_double = rec.source_record(GOLDEN_ITEM, "Example Show - S01E02-E03.mkv", 1, taken_at=GOLDEN_AT, taken_by="x",
                                      library_path="x/Example Show - S01E02-E03.mkv", qh1="sha256:" + "0" * 64,
                                      probe=jload(os.path.join(GOLDEN, "probe.json")), covers=(holder, covered))[0]
    t.eq("a source of a file that holds several episodes covers them as given, the holder first, probed or not, and "
         "its name's numbering stays what the release claimed",
         (double(covers=[holder, covered])["covers"], probed_double["covers"], double(covers=[holder, covered])["naming"]),
         ([holder, covered], [holder, covered],
          {"scheme": "unknown", "seasonNumber": 1, "episodeNumber": 2, "episodeEnd": 3, "raw": "S01E02-E03"}))
    t.eq("and a file of one episode covers nothing, whatever its name claims",
         (double()["covers"], double(covers=None)["covers"]), ([], []))
    for bad in ([holder, holder], [holder, "S01E03"]):
        try:
            double(covers=bad)
            refused = False
        except ValueError:
            refused = True
        t.ok(f"a file covering {bad!r} is refused: it covers episodes by their item ids, each once", refused)
    t.eq("a version made from a source says what its name claimed of its edition, and never the name",
         [rec.version_record("v", rec.source_record(GOLDEN_ITEM, arrived, 1, taken_at=GOLDEN_AT, taken_by="x",
                                                    library_path=f"{folder}/{arrived}", note="no fixity")[0],
                             created_at=GOLDEN_AT, created_by="x")["edition"]
          for arrived, folder in (("Example Film (2024) - Director's Cut.mkv", "Example Film (2024)"),
                                  ("Example Film (2024).mkv", "Example Film - Unrated (2024)"),
                                  ("Example Film (2024).mkv", "Example Film (2024)"))],
         [{"kind": "directors-cut", "label": None, "decidedBy": "inferred", "decidedAt": GOLDEN_AT,
           "evidence": [{"signal": "filename", "value": "directors-cut", "weight": 0.6}]},
          {"kind": "unrated", "label": "Unrated", "decidedBy": "inferred", "decidedAt": GOLDEN_AT,
           "evidence": [{"signal": "folder-name", "value": "Unrated", "weight": 0.6}]},
          {"kind": "unknown", "label": None, "decidedBy": "inferred", "decidedAt": GOLDEN_AT, "evidence": []}])

    # the names the library gives: of an original, its parts, and the copy of a subtitle file that came with it
    t.eq("an original is original.<ext>, its extension lower-cased, and bin when it is no extension of letters "
         "and digits", [rec.library_original_name(n) for n in ("Example Film (2024) - 2160p.mkv", "FILM.M2TS",
                                                              "a/b/Show - S01E02.Mp4", "no extension", "odd.mk_v",
                                                              "long.extension9", ".mkv", "C:\\x\\film.ts")],
         ["original.mkv", "original.m2ts", "original.mp4", "original.bin", "original.bin", "original.bin",
          "original.bin", "original.ts"])
    t.eq("the parts of a version split into several are numbered in part order",
         [rec.library_original_name("Example Film - part1.mkv", 1), rec.library_original_name("Example Film - part2.mkv", 2)],
         ["original-1.mkv", "original-2.mkv"])
    for bad in (0, -1, "2", True):
        try:
            rec.library_original_name("a.mkv", bad)
            refused = False
        except ValueError:
            refused = True
        t.ok(f"a part numbered {bad!r} is refused: parts are numbered from 1", refused)
    t.eq("a subtitle file's copy is subtitle-<n>.<lang>[.forced][.sdh].<ext>, lang the BCP 47 primary subtag",
         [rec.subtitle_copy_name(1, "ger", False, False, ".SRT"), rec.subtitle_copy_name(2, "en-GB", True, False, "srt"),
          rec.subtitle_copy_name(3, None, False, True, "ass"), rec.subtitle_copy_name(4, "pt_BR", True, True, "vtt"),
          rec.subtitle_copy_name(5, "Deutsch", False, False, "s-r-t"), rec.subtitle_copy_name(6, "zh-Hant-TW", False, False, "")],
         ["subtitle-1.de.srt", "subtitle-2.en.forced.srt", "subtitle-3.und.sdh.ass", "subtitle-4.pt.forced.sdh.vtt",
          "subtitle-5.und.bin", "subtitle-6.zh.bin"])
    t.ok("and every name either gives is a neutral one",
         all(rec.ORIGINAL_NAME_RE.match(rec.library_original_name(n, p)) for n in ("x.mkv", "y", "z.TS") for p in (None, 3))
         and all(rec.SUBTITLE_COPY_RE.match(rec.subtitle_copy_name(n, l, f, s, e)) for n in (1, 12)
                 for l in ("de", "eng", None, "x-klingon") for f in (False, True) for s in (False, True)
                 for e in ("srt", ".VTT", "")))
    with tempfile.TemporaryDirectory() as tmp:
        arrived = os.path.join(tmp, "Example Film (2024).en.forced.SDH.srt")
        with open(arrived, "w") as f:
            f.write("1\n00:00:01,000 --> 00:00:02,000\nHello\n")
        entry, size = rec.sidecar_entry(GOLDEN_ITEM, 2, arrived, os.path.basename(arrived), "eng"), os.path.getsize(arrived)
    t.eq("a sidecar entry names the copy and keeps what the name and the catalog said of it, never the name",
         (entry["file"], entry["language"], entry["forced"], entry["hearingImpaired"], entry["purpose"],
          "originalName" in entry, entry["format"], entry["sizeBytes"]),
         (f"sources/{GOLDEN_ITEM}/subtitle-2.en.forced.sdh.srt", "eng", True, True, "forced", False, "srt", size))

    # a stream for the hard of hearing by its disposition alone, with no title — a second English track
    # flagged hearing_impaired and captions, a German one flagged captions only — is sdh in the source's
    # essence, and in the package's once the manifest entry of the subtitle made from it says so
    # (hearingImpaired); a forced one stays forced, and a manifest that says nothing of it reads as before
    hearing = rec.probed({"format": {"duration": "1.0"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "hevc", "height": 1080, "disposition": {}},
        {"index": 1, "codec_type": "subtitle", "codec_name": "mov_text", "tags": {"language": "eng"},
         "disposition": {"default": 1}},
        {"index": 2, "codec_type": "subtitle", "codec_name": "mov_text", "tags": {"language": "eng"},
         "disposition": {"hearing_impaired": 1, "captions": 1}},
        {"index": 3, "codec_type": "subtitle", "codec_name": "subrip", "tags": {"language": "ger"},
         "disposition": {"captions": 1}},
        {"index": 4, "codec_type": "subtitle", "codec_name": "subrip", "tags": {"language": "fre", "title": "SDH"},
         "disposition": {"hearing_impaired": 1}},
        {"index": 5, "codec_type": "subtitle", "codec_name": "subrip", "tags": {"language": "spa"},
         "disposition": {"forced": 1, "hearing_impaired": 1}}]})
    entries = [{"id": "sub0", "language": "eng", "forced": False},
               {"id": "sub1", "language": "eng", "forced": False, "hearingImpaired": True},
               {"id": "sub2", "language": "ger", "forced": False, "hearingImpaired": True},
               {"id": "sub3", "language": "fre", "title": "SDH", "forced": False, "hearingImpaired": True},
               {"id": "sub4", "language": "spa", "forced": True, "hearingImpaired": True}]
    marked = [rec.subtitle_rendition(s, i) for i, s in enumerate(entries)]
    unmarked = [rec.subtitle_rendition({k: v for k, v in s.items() if k != "hearingImpaired"}, i)
                for i, s in enumerate(entries)]
    t.eq("a subtitle made from a stream for the hard of hearing is sdh by that stream's disposition, as the "
         "stream is, a forced one forced; without the mark it is read by its forced flag and title as before",
         ([(x["purpose"], x["purposeFrom"]) for x in hearing["streams"] if x["type"] == "subtitle"],
          [(x["purpose"], x["purposeFrom"]) for x in marked], [(x["purpose"], x["purposeFrom"]) for x in unmarked]),
         ([("dialogue", "assumed"), ("sdh", "disposition"), ("sdh", "disposition"), ("sdh", "disposition"),
           ("forced", "disposition")],
          [("dialogue", "assumed"), ("sdh", "disposition"), ("sdh", "disposition"), ("sdh", "disposition"),
           ("forced", "disposition")],
          [("dialogue", "assumed"), ("dialogue", "assumed"), ("dialogue", "assumed"), ("sdh", "title"),
           ("forced", "disposition")]))
    lost = lambda subs: [x for x in rec.deletion_gate([hearing["essence"]], rec.package_essence(
        {"renditions": {"video": [{"height": 1080}], "audio": []}, "subtitles": subs}, hearing["essence"]), {})
                         if x.startswith(("sdh", "forced"))]
    t.eq("so the package carries every language the source has for the hard of hearing, and deleting the "
         "original costs none of them; without the mark the gate names the two it would cost",
         (hearing["essence"]["sdhSubtitleLanguages"], lost(marked), lost(unmarked)),
         (["de", "en", "fr"], [], ["sdhSubtitleLanguages:de", "sdhSubtitleLanguages:en"]))

    # a commentary and an audio description by their disposition alone — an English audio track flagged
    # comment with a title that says nothing of it, a German one flagged visual_impaired, a French one
    # flagged descriptions, and two subtitle tracks flagged comment, one of them also forced — are for
    # that in the source's essence, and in the package's once the manifest entry of the rendition made
    # from each says so (commentary, visualImpaired); a forced one stays forced, and a manifest that
    # says nothing of it reads as before
    flagged = rec.probed({"format": {"duration": "1.0"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "hevc", "height": 1080, "disposition": {}},
        {"index": 1, "codec_type": "audio", "codec_name": "eac3", "channels": 6, "tags": {"language": "eng"},
         "disposition": {"default": 1}},
        {"index": 2, "codec_type": "audio", "codec_name": "aac", "channels": 2,
         "tags": {"language": "eng", "title": "Director"}, "disposition": {"comment": 1}},
        {"index": 3, "codec_type": "audio", "codec_name": "aac", "channels": 2, "tags": {"language": "ger"},
         "disposition": {"visual_impaired": 1}},
        {"index": 4, "codec_type": "audio", "codec_name": "aac", "channels": 2, "tags": {"language": "fre"},
         "disposition": {"descriptions": 1}},
        {"index": 5, "codec_type": "subtitle", "codec_name": "subrip", "tags": {"language": "eng"},
         "disposition": {"comment": 1}},
        {"index": 6, "codec_type": "subtitle", "codec_name": "subrip", "tags": {"language": "eng"},
         "disposition": {"forced": 1, "comment": 1}}]})
    audios = [{"id": "a0", "language": "eng", "channels": 2, "default": True},
              {"id": "a1", "language": "eng", "title": "Director", "channels": 2, "commentary": True},
              {"id": "a2", "language": "ger", "channels": 2, "visualImpaired": True},
              {"id": "a3", "language": "fre", "channels": 2, "visualImpaired": True}]
    subtitles = [{"id": "sub0", "language": "eng", "forced": False, "commentary": True},
                 {"id": "sub1", "language": "eng", "forced": True, "commentary": True}]
    bare = lambda entries, marks: [{k: v for k, v in e.items() if k not in marks} for e in entries]
    read = lambda xs: [(x["purpose"], x["purposeFrom"]) for x in xs]
    t.eq("an audio rendition made from a commentary or an audio description is one by that stream's "
         "disposition, as the stream is, and so is a subtitle made from a commentary, a forced one forced; "
         "without the marks they are read by their forced flag and title as before",
         ([(x["purpose"], x["purposeFrom"]) for x in flagged["streams"] if x["type"] != "video"],
          read([rec.audio_rendition(a, i) for i, a in enumerate(audios)]),
          read([rec.subtitle_rendition(s, i) for i, s in enumerate(subtitles)]),
          read([rec.audio_rendition(a, i) for i, a in enumerate(bare(audios, ("commentary", "visualImpaired")))]),
          read([rec.subtitle_rendition(s, i) for i, s in enumerate(bare(subtitles, ("commentary",)))])),
         ([("main", "assumed"), ("commentary", "disposition"), ("description", "disposition"),
           ("description", "disposition"), ("commentary", "disposition"), ("forced", "disposition")],
          [("main", "assumed"), ("commentary", "disposition"), ("description", "disposition"),
           ("description", "disposition")],
          [("commentary", "disposition"), ("forced", "disposition")],
          [("main", "assumed")] * 4,
          [("dialogue", "assumed"), ("forced", "disposition")]))
    gate = lambda auds, subs: [x for x in rec.deletion_gate([flagged["essence"]], rec.package_essence(
        {"renditions": {"video": [{"height": 1080}], "audio": [rec.audio_rendition(a, i) for i, a in enumerate(auds)]},
         "subtitles": [rec.subtitle_rendition(s, i) for i, s in enumerate(subs)]}, flagged["essence"]), {})
        if x in ("commentaryTracks", "commentarySubtitles", "audioDescriptionTracks")]
    t.eq("so the package carries every commentary and audio description the source has, and deleting the "
         "original costs none of them; without the marks the gate names all three",
         ({k: flagged["essence"][k] for k in ("commentaryTracks", "commentarySubtitles", "audioDescriptionTracks")},
          gate(audios, subtitles),
          gate(bare(audios, ("commentary", "visualImpaired")), bare(subtitles, ("commentary",)))),
         ({"commentaryTracks": 1, "commentarySubtitles": 1, "audioDescriptionTracks": 2}, [],
          ["audioDescriptionTracks", "commentarySubtitles", "commentaryTracks"]))

    # a title that says its track is no commentary makes it none: its words are taken back by a negation
    # right before them, or past articles and possessives alone (three at most); a negation of anything
    # else — a title, a word in between — leaves the commentary one, as one after it does
    nones = ["No commentary", "Without commentary", "w/o commentary", "W/o commentary", "Ohne Kommentar",
             "Kein Kommentar", "Keine Kommentare", "Kommentarlos", "Kommentarfrei", "Sans commentaire",
             "Sans commentaires", "Sin comentarios", "Senza commento", "Zonder commentaar", "Geen commentaar",
             "Non commentary", "Non-commentary", "English (No Commentary)", "English - no director's commentary",
             "Without the director's audio commentary", "Commentary-free", "Deutsch (ohne Kommentar)"]
    ones = ["Commentary", "Kommentar", "Commentaire du réalisateur", "Comentario del director",
            "No-spoiler commentary", "No spoilers commentary", "No 2 commentary", "No Mercy commentary",
            "Sin City commentary", "Sans Soleil commentary", "Without Remorse - Commentary",
            "Commentary - not for kids", "Non-English commentary", "Director's commentary (no spoilers)",
            "Commentary with no music", "Kommentar ohne Spoiler", "Commentaire sans spoilers",
            "Comentario sin spoilers", "Commentary — no subtitles", "No. 2: Commentary",
            "No a the an audio commentary"]
    titled = lambda title: {"tags": {"title": title}}
    t.eq("a title that says its track is no commentary makes it none, for audio and subtitles alike; one that "
         "says no to something else is a commentary still",
         ([rec.audio_purpose(titled(x)) for x in nones], [rec.subtitle_purpose(titled(x)) for x in nones],
          [rec.audio_purpose(titled(x)) for x in ones], [rec.subtitle_purpose(titled(x)) for x in ones],
          [rec.says_commentary(x) for x in ("", None, "No comments", "Commentaries")]),
         ([("main", "assumed")] * len(nones), [("dialogue", "assumed")] * len(nones),
          [("commentary", "title")] * len(ones), [("commentary", "title")] * len(ones),
          [False, False, False, False]))
    negated = rec.probed({"format": {"duration": "1.0", "format_name": "matroska,webm"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "hevc", "height": 1080, "disposition": {}, "pix_fmt": "yuv420p",
         "start_time": "0.000000", "avg_frame_rate": "24/1", "field_order": "progressive"},
        {"index": 1, "codec_type": "audio", "codec_name": "aac", "channels": 2,
         "tags": {"language": "ger", "title": "Deutsch (kommentarlos)"}, "disposition": {"default": 1}},
        {"index": 2, "codec_type": "audio", "codec_name": "aac", "channels": 2,
         "tags": {"language": "ger", "title": "Kommentar"}, "disposition": {}},
        {"index": 3, "codec_type": "subtitle", "codec_name": "subrip", "tags": {"language": "eng",
                                                                               "title": "No commentary"},
         "disposition": {}}]}, captions={0: {"windows": [{"at": 0, "start": 0.0, "end": 1.0, "frames": 24, "captions": False,
                                                        "interlacedFrames": 0, "whole": True, "packets": 24, "leading": 0}],
                                           "span": {"start": 0.0, "end": 1.0}, "gop": 0.0, **READ_OF}},
        signature={0: clean_scan(1.0, "hevc", packets=24)}, file=ORIGINAL)
    renditions = {"video": [{"height": 1080, "codec": "hvc1.1.6.L120.B0"}],
                  "audio": [rec.audio_rendition({"language": "ger", "title": x["title"], "channels": 2}, i)
                            for i, x in enumerate(s for s in negated["streams"] if s["type"] == "audio")]}
    t.eq("so neither essence counts a track that says it is none, and the gate names nothing of it",
         ({k: negated["essence"][k] for k in ("commentaryTracks", "commentarySubtitles")},
          rec.deletion_gate([negated["essence"]], rec.package_essence(
              {"renditions": renditions, "subtitles": [rec.subtitle_rendition(
                  {"language": "eng", "title": "No commentary"}, 0)]}, negated["essence"]), {})),
         ({"commentaryTracks": 1, "commentarySubtitles": 0}, []))

    # HDR10 static metadata: a top rendition that is the original's own stream in PQ carries it, as before;
    # an encode carries it when every rendition in PQ, the top one among them, says its init segment does
    # (hdr10Metadata), which the record keeps — one in PQ that says nothing of it lacks it, and an SDR one
    # needs none; a source without it has none to carry, and a mark that is no true is no mark
    hdr10 = {"hdr10Metadata": True}
    v = lambda **fields: {"id": "v0", "dir": "hls/v0", "codec": "hvc1.2.4.L150.B0", "height": 2160, "hdr": True,
                          "videoRange": "PQ", **fields}
    sdr = lambda **fields: v(hdr=False, videoRange="SDR", codec="hvc1.1.6.L93.B0", height=540, **fields)
    carried = lambda vids, source: rec.package_essence(
        {"renditions": {"video": [rec.video_rendition(x) for x in vids], "audio": []}, "subtitles": []},
        source)["hdr10Metadata"]
    t.eq("a package carries a source's HDR10 static metadata when its top rendition is the original's own "
         "stream in PQ, or every rendition in PQ, the top one among them, says it does, and only then; a "
         "rendition's record says so only when its manifest entry does",
         (carried([v(encoder="copy")], hdr10), carried([v(encoder="hevc_nvenc")], hdr10),
          carried([v(encoder="hevc_nvenc", hdr10Metadata=True)], hdr10),
          carried([v(encoder="hevc_nvenc", hdr10Metadata=True), v(id="v1", encoder="hevc_nvenc", hdr10Metadata=True),
                   sdr(id="v2", encoder="hevc_nvenc")], hdr10),
          carried([v(encoder="hevc_nvenc"), v(id="v1", encoder="hevc_nvenc", hdr10Metadata=True)], hdr10),
          carried([v(encoder="hevc_nvenc", hdr10Metadata=True), v(id="v1", encoder="hevc_nvenc")], hdr10),
          carried([v(encoder="copy"), v(id="v1", encoder="hevc_nvenc")], hdr10),
          carried([v(encoder="hevc_nvenc", videoRange="HLG", hdr10Metadata=True)], hdr10),
          carried([sdr(encoder="hevc_nvenc"), v(id="v1", encoder="hevc_nvenc", hdr10Metadata=True)], hdr10),
          carried([v(encoder="hevc_nvenc", hdr10Metadata=True)], {"hdr10Metadata": False}),
          carried([v(encoder="hevc_nvenc", hdr10Metadata="true")], hdr10),
          [sorted(rec.video_rendition(x)) for x in (v(), v(hdr10Metadata=True), v(hdr10Metadata=False))]),
         (True, False, True, True, False, False, True, False, False, False, False,
          [sorted(rec.video_rendition(v())), sorted([*rec.video_rendition(v()), "hdr10Metadata"]),
           sorted(rec.video_rendition(v()))]))

    # styled subtitles and fonts (10): a subtitle that keeps its styled original names it, the package lists
    # the font files it took out of the original, and its essence has them when it carries them for every
    # stream of the source that has them — by the stream each was made from — or, of a source whose streams
    # are unknown, when it carries any; a manifest without them gives the record it gave
    styled_probe = {"format": {"format_name": "matroska,webm", "duration": "60.0"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "hevc", "height": 1080, "pix_fmt": "yuv420p10le"},
        {"index": 1, "codec_type": "audio", "codec_name": "aac", "channels": 2, "tags": {"language": "jpn"}},
        {"index": 2, "codec_type": "subtitle", "codec_name": "ass", "tags": {"language": "eng"}},
        {"index": 3, "codec_type": "subtitle", "codec_name": "ass", "tags": {"language": "eng", "title": "Signs"}},
        {"index": 4, "codec_type": "attachment", "codec_name": "ttf",
         "tags": {"filename": "Example Sans.ttf", "mimetype": "application/x-truetype-font"}},
        {"index": 5, "codec_type": "attachment", "tags": {"filename": "Example Serif.otf", "mimetype": "font/otf"}},
        {"index": 6, "codec_type": "attachment", "tags": {"filename": "cover.webp", "mimetype": "image/webp"}}]}
    styled_source = rec.probed(styled_probe)
    styled_renditions = {"video": [rec.video_rendition({"codec": "hvc1.2.4.L120.B0", "height": 1080})],
                         "audio": [rec.audio_rendition({"language": "jpn", "channels": 2, "default": True}, 0)]}
    sub = lambda n, styled=True, **kw: {"id": f"sub{n}", "path": f"subs/{n}.vtt", "language": "eng", "format": "webvtt",
                                        "sourceStreamIndex": n + 2,
                                        **({"styled": {"path": f"subs/{n}.ass", "format": "ass"}} if styled else {}),
                                        **kw}
    font = lambda n, index, fmt="ttf", names=("Example Sans",): {"path": f"subs/fonts/{n}.{fmt or 'bin'}", "format": fmt,
                                                                   "names": list(names), "sourceStreamIndex": index}
    styled_essence = lambda subs, fonts, streams=styled_source["streams"]: rec.package_essence(
        {"renditions": styled_renditions, "subtitles": [rec.subtitle_rendition(s, i) for i, s in enumerate(subs)],
         "fonts": fonts}, styled_source["essence"], streams)
    gate = lambda subs, fonts, streams=styled_source["streams"]: [
        x for x in rec.deletion_gate([styled_source["essence"]], styled_essence(subs, fonts, streams), {})
        if x in ("styledSubtitles", "fonts")]
    t.eq("an original whose subtitles are styled and that carries fonts has both in its essence, an image attachment "
         "no font",
         ({k: styled_source["essence"][k] for k in ("styledSubtitles", "fonts")},
          [x["role"] for x in styled_source["streams"] if x["type"] == "attachment"]),
         ({"styledSubtitles": True, "fonts": True}, ["font", "font", "cover"]))
    t.eq("a package that keeps every styled track's original and every font of the original carries both, and the "
         "gate names neither; one that keeps a styled track as WebVTT alone, or leaves a font out, carries none of "
         "them, and the gate names it",
         (gate([sub(0), sub(1)], [font(0, 4), font(1, 5, "otf")]), gate([sub(0), sub(1, styled=False)],
                                                                        [font(0, 4), font(1, 5, "otf")]),
          gate([sub(0), sub(1)], [font(0, 4)]), gate([sub(0, styled=False), sub(1, styled=False)], []),
          gate([sub(0), sub(1)], [font(0, 4), font(1, 5, None, ())])),
         ([], ["styledSubtitles"], ["fonts"], ["fonts", "styledSubtitles"], []))
    t.eq("a styled original or a font made from no stream of the original counts for none of them, and of a source "
         "whose streams are unknown any carries them",
         (gate([sub(0), sub(1, sourceStreamIndex=None)], [font(0, 4), font(1, None)]),
          {k: styled_essence([sub(0)], [font(0, 9)], None)[k] for k in ("styledSubtitles", "fonts")}),
         (["fonts", "styledSubtitles"], {"styledSubtitles": True, "fonts": True}))
    t.eq("a subtitle's record keeps its styled original as {path, format}, and nothing that is none",
         [rec.subtitle_rendition(s, 0).get("styled") for s in (
             sub(0), sub(0, styled=False), {"path": "subs/0.vtt", "styled": {"path": "subs/0.ass", "format": "srt"}},
             {"path": "subs/0.vtt", "styled": {"path": " ", "format": "ass"}}, {"path": "subs/0.vtt", "styled": "subs/0.ass"},
             {"path": "subs/0.vtt", "styled": {"path": "subs/0.ass", "format": "ass", "extra": 1}})],
         [{"path": "subs/0.ass", "format": "ass"}, None, None, None, None, {"path": "subs/0.ass", "format": "ass"}])
    t.eq("a font file's record keeps its path, a format it knows, each name once and the stream it was taken from",
         [rec.font_file(f) for f in (font(0, 4, names=("Example Sans", "Example Sans", " ", "ExampleSans-Regular")),
                                     {"path": "subs/fonts/1.bin", "format": "exe", "sourceStreamIndex": "5"},
                                     {"format": "ttf"}, "subs/fonts/2.ttf")],
         [{"path": "subs/fonts/0.ttf", "format": "ttf", "names": ["Example Sans", "ExampleSans-Regular"],
           "sourceStreamIndex": 4},
          {"path": "subs/fonts/1.bin", "format": None, "names": [], "sourceStreamIndex": 5}, None, None])
    styled_manifest = {"durationMs": 60000, "renditions": {"video": [{"id": "v0", "dir": "hls/v0", "codec": "hvc1.2.4.L120.B0",
                                                                      "height": 1080}],
                                                           "audio": [{"id": "a0", "dir": "hls/a0", "codec": "mp4a.40.2",
                                                                      "language": "jpn", "channels": 2, "default": True}]},
                       "subtitles": [sub(0), sub(1)], "fonts": [font(0, 4), font(1, 5, "otf", ("Example Serif",))]}
    styled_record = {"streams": styled_source["streams"], "essence": styled_source["essence"]}
    # the files of a package that keeps every file its manifest names, as its checksums list them
    own = lambda man: [(p, "0" * 64, 1) for p in [x["path"] for x in man["subtitles"]]
                       + [x["styled"]["path"] for x in man["subtitles"] if x.get("styled")]
                       + [f["path"] for f in man.get("fonts") or []]]
    kept, _ = rec.package_record("p", styled_manifest, own(styled_manifest), source=styled_record)
    bare_manifest = dict(styled_manifest, subtitles=[sub(0, styled=False), sub(1, styled=False)], fonts=[])
    bare, _ = rec.package_record("p", bare_manifest, own(bare_manifest), source=styled_record)
    t.eq("a package record lists its fonts after its subtitles and names each styled original, its essence has both "
         "and no loss of them; one that carries neither lists no fonts at all, and loses the styling and the fonts",
         (list(kept)[list(kept).index("subtitles"):list(kept).index("subtitles") + 3],
          [s.get("styled") for s in kept["subtitles"]], [f["path"] for f in kept["fonts"]],
          (kept["essence"]["styledSubtitles"], kept["essence"]["fonts"]), [x["kind"] for x in kept["fidelity"]["losses"]],
          "fonts" in bare, (bare["essence"]["styledSubtitles"], bare["essence"]["fonts"]),
          [x["kind"] for x in bare["fidelity"]["losses"]]),
         (["subtitles", "fonts", "trickplay"],
          [{"path": "subs/0.ass", "format": "ass"}, {"path": "subs/1.ass", "format": "ass"}],
          ["subs/fonts/0.ttf", "subs/fonts/1.otf"], (True, True), [], False, (False, False),
          ["subtitle-styling", "attachments-dropped"]))

    # through package_record, as the packager writes a package's record: of two styled tracks and two fonts, a
    # package that keeps one of the two tracks' originals, or one of the two fonts, carries none of them
    def through(subs, fonts, listed=None):
        man = dict(styled_manifest, subtitles=subs, fonts=fonts)
        doc, notes = rec.package_record("p", man, own(man) if listed is None else listed, source=styled_record)
        return (doc["essence"]["styledSubtitles"], doc["essence"]["fonts"]), notes, doc
    t.eq("a package record's essence has styled subtitles and fonts only when the package carries every styled track's "
         "original and every font of the source, by the stream each was made from: one of two tracks or one of two "
         "fonts carries neither",
         [through(subs, fonts)[0] for subs, fonts in (
             ([sub(0), sub(1)], [font(0, 4), font(1, 5, "otf")]), ([sub(0), sub(1, styled=False)], [font(0, 4), font(1, 5, "otf")]),
             ([sub(0, styled=False), sub(1)], [font(0, 4), font(1, 5, "otf")]), ([sub(0), sub(1)], [font(0, 4)]),
             ([sub(0), sub(1)], [font(1, 5, "otf")]), ([sub(0), sub(1, styled=False)], [font(1, 5, "otf")]))],
         [(True, True), (False, True), (False, True), (True, False), (True, False), (False, False)])
    unlisted = [x for x in own(styled_manifest) if x[0] not in ("subs/1.ass", "subs/fonts/1.otf")]
    essence, notes, doc = through([sub(0), sub(1)], [font(0, 4), font(1, 5, "otf", ("Example Serif",))], unlisted)
    t.eq("a styled original or a font file the manifest names that is none of the package's files, as its checksums "
         "list them, is no styling or font the package carries: left out of the record, with a note",
         (essence, [x.get("styled") for x in doc["subtitles"]], [f["path"] for f in doc["fonts"]], notes),
         ((False, False), [{"path": "subs/0.ass", "format": "ass"}, None], ["subs/fonts/0.ttf"],
          ["subtitle sub1's styled original subs/1.ass is no file of the package; left out",
           "font file subs/fonts/1.otf is no file of the package; left out"]))

    # what a font is (10): a MIME type in any of the words a font's carries, a font's name, or — where neither
    # says so and no picture's MIME type makes it a cover — its first bytes, a font's signature, which its
    # stream then says; a source counts every font so, and a package carrying it loses none
    role = rec.attachment_role
    t.eq("an attachment is a font by a MIME type in any of a font's words or by a font's name, else by its first "
         "bytes where it is no picture; a cover by a picture's MIME type; else other",
         [role("application/vnd.ms-opentype", None), role("application/x-truetype-font", "x"), role("font/ttf", None),
          role("application/font-sfnt", None), role("application/x-font-otf", "x.bin"), role("FONT/COLLECTION", None),
          role(None, "a.WOFF2"), role("application/octet-stream", "a.woff"), role("application/octet-stream", "a.bin",
                                                                                   b"OTTO\x00\x0a"),
          role(None, None, b"ttcf\x00\x01"), role(None, None, b"\x00\x01\x00\x00"), role("text/plain", "a.txt", b"hello"),
          role("image/jpeg", "cover.jpg", b"OTTO"), role("image/png", None), role(None, None), role("application/xml", "a")],
         ["font"] * 11 + ["other", "cover", "cover", "other", "other"])
    with_bytes = {"format": {"format_name": "matroska,webm", "duration": "60.0"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "hevc", "height": 1080, "pix_fmt": "yuv420p"},
        {"index": 1, "codec_type": "subtitle", "codec_name": "ass", "tags": {"language": "eng"}},
        {"index": 2, "codec_type": "attachment", "tags": {"filename": "data.bin", "mimetype": "application/octet-stream"}},
        {"index": 3, "codec_type": "attachment", "codec_name": "otf",
         "tags": {"filename": "Example Serif", "mimetype": "application/vnd.ms-opentype"}}]}
    counted, uncounted = rec.probed(with_bytes, {2: b"OTTO" + bytes(12)}), rec.probed(with_bytes)
    attachments = lambda facts: [(x["index"], x["role"], x.get("signature")) for x in facts["streams"]
                                 if x["type"] == "attachment"]
    t.eq("a font told by its first bytes alone is a font in the source, and its stream says what they are; an "
         "OpenType font by its MIME type alone is one too, read or not",
         (attachments(counted), counted["essence"]["fonts"], attachments(uncounted)),
         ([(2, "font", "otf"), (3, "font", None)], True, [(2, "other", None), (3, "font", None)]))
    carried_fonts = lambda files: rec.package_essence(
        {"renditions": styled_renditions, "subtitles": [rec.subtitle_rendition(sub(-1), 0)],
         "fonts": [font(n, index, fmt) for n, (index, fmt) in enumerate(files)]},
        counted["essence"], counted["streams"])["fonts"]
    t.eq("so a package carries the source's fonts only with the one its bytes told, and the gate names fonts without it",
         (carried_fonts([(2, "otf"), (3, "otf")]), carried_fonts([(3, "otf")]),
          [k for k in rec.deletion_gate([counted["essence"]], rec.package_essence(
              {"renditions": styled_renditions, "subtitles": [], "fonts": [font(0, 3, "otf")]},
              counted["essence"], counted["streams"]), {}) if k == "fonts"]),
         (True, False, ["fonts"]))
    with tempfile.TemporaryDirectory() as tmp:
        bin_dir, empty = os.path.join(tmp, "bin"), os.path.join(tmp, "empty")
        os.makedirs(bin_dir)
        os.makedirs(empty)
        fake = os.path.join(bin_dir, "ffmpeg")
        with open(fake, "w") as f:  # writes an attachment's bytes, a megabyte past its signature, to the pipe
            f.write(f"#!{sys.executable}\nimport sys\n"
                    "spec = next(a for a in sys.argv if a.startswith('-dump_attachment:'))\n"
                    "assert sys.argv[sys.argv.index(spec) + 1] == 'pipe:1'\n"
                    "data = {2: b'OTTO' + bytes(1 << 20), 6: b'plain text, no font at all'}.get(int(spec.split(':')[1]))\n"
                    "if data is None:\n    sys.exit(1)\n"
                    "try:\n    sys.stdout.buffer.write(data)\n    sys.stdout.buffer.flush()\nexcept BrokenPipeError:\n    pass\n")
        os.chmod(fake, 0o755)
        probe = {"streams": [
            {"index": 0, "codec_type": "video"},
            {"index": 2, "codec_type": "attachment", "tags": {"filename": "data.bin", "mimetype": "application/octet-stream"}},
            {"index": 3, "codec_type": "attachment", "tags": {"filename": "a.ttf", "mimetype": "font/ttf"}},
            {"index": 4, "codec_type": "attachment", "tags": {"filename": "cover.jpg", "mimetype": "image/jpeg"}},
            {"index": 5, "codec_type": "attachment", "extradata_size": 0, "tags": {"mimetype": "application/octet-stream"}},
            {"index": 6, "codec_type": "attachment", "tags": {"filename": "notes.txt", "mimetype": "text/plain"}},
            {"index": 7, "codec_type": "attachment", "tags": {}}]}
        path = os.environ.get("PATH", "")
        try:
            os.environ["PATH"] = bin_dir + os.pathsep + path
            heads = rec.attachment_heads("/nowhere/original.mkv", probe)
            os.environ["PATH"] = empty
            none = rec.attachment_heads("/nowhere/original.mkv", probe)
        finally:
            os.environ["PATH"] = path
        t.eq("the first bytes are read of the attachments the probe gives no role by itself, no further than a "
             "signature needs, through a pipe; one ffmpeg can't read, or a file without ffmpeg, gives none",
             (heads, none), ({2: b"OTTO" + bytes(12), 6: b"plain text, no f"}, {}))
        with open(fake, "w") as f:  # gives nothing, ever: a storage that stalls
            f.write(f"#!{sys.executable}\nimport time\ntime.sleep(60)\n")
        timeout, rec.HEAD_TIMEOUT = rec.HEAD_TIMEOUT, 1
        started = time.monotonic()
        try:
            os.environ["PATH"] = bin_dir + os.pathsep + path
            rec.attachment_heads("/nowhere/original.mkv", probe)
            stalled = None
        except rec.AttachmentTimeout as e:
            stalled = str(e)
        finally:
            os.environ["PATH"] = path
            rec.HEAD_TIMEOUT = timeout
        t.ok("an ffmpeg that gives no bytes within the time is killed, and the read fails, saying which attachment of "
             "which file: what it is can't be told", stalled == "ffmpeg gave no first bytes of attachment 2 of "
             "/nowhere/original.mkv within 1 s" and time.monotonic() - started < 30, stalled)
        cat = load_tool(FROM_CATALOG)
        noted = []
        stub = type("Stub", (), {"note": lambda self, iid, msg: noted.append((iid, msg))})()
        heads_of, cat.attachment_heads = cat.attachment_heads, lambda p, pr: (_ for _ in ()).throw(
            cat.AttachmentTimeout("ffmpeg gave no first bytes of attachment 2 of x.mkv within 1 s"))
        try:
            t.eq("so library-v2-from-catalog.py records such a file as not probed, with a note, rather than one that may "
                 "count a font as none", (cat.Build.heads_of(stub, "i1", "x.mkv", "x.mkv", {"streams": []}), noted),
                 ((None, None), [("i1", "x.mkv: ffmpeg gave no first bytes of attachment 2 of x.mkv within 1 s; it is "
                                         "recorded as not probed")]))
        finally:
            cat.attachment_heads = heads_of

    probe = {"format": {"filename": "/media/Example Film (2024)/Example Film (2024).mkv", "duration": "1.0",
                        "tags": {"TITLE": "Example.Film.2024", "title": "Example Film", "Title": "x", "ENCODER": "e",
                                 "subtitle": "kept"}},
             "streams": [{"index": 0, "codec_type": "audio", "tags": {"title": "Commentary"}}]}
    before = json.dumps(probe, sort_keys=True)
    scrubbed = rec.scrub_probe(probe, "original.mkv")
    t.eq("a probe is kept with the library's name for its file and no title tag in any case, and nothing else changed",
         scrubbed, {"format": {"filename": "original.mkv", "duration": "1.0", "tags": {"ENCODER": "e", "subtitle": "kept"}},
                    "streams": [{"index": 0, "codec_type": "audio", "tags": {"title": "Commentary"}}]})
    t.ok("and the probe it was given is left as it was", json.dumps(probe, sort_keys=True) == before)
    t.eq("a probe with no format, or no tags, keeps what it has",
         (rec.scrub_probe({"streams": []}, "original.mkv"), rec.scrub_probe({"format": {}}, "original.mkv")),
         ({"streams": []}, {"format": {"filename": "original.mkv"}}))
    t.eq("an unknown kind of detected range is 'other', labelled with the catalog's kind",
         [(s["kind"], s["label"]) for s in rec.segments([{"kind": "outro", "startMs": 1, "endMs": 2, "label": "x"},
                                                         {"kind": "credits", "startMs": 3, "endMs": 4, "label": "black"}])],
         [("other", "outro"), ("credits", "black")])

    # piped behind a tool, the module runs as part of it: the tool must not shadow a name it defines
    import ast
    defined = lambda path: {n.name for n in ast.parse(open(path).read()).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))} \
        | {t.id for n in ast.parse(open(path).read()).body if isinstance(n, ast.Assign) for t in n.targets
           if isinstance(t, ast.Name)}
    for tool in USES_RECORDS:
        t.eq(f"{os.path.basename(tool)} redefines no name of the module it is piped behind",
             sorted(defined(tool) & defined(RECORDS)), [])


# ---------------------------------------------------------------- the arrivals are not the record
# ---------------------------------------------------------------- closed captions and fields (record logic 11)
# cc_data as a broadcast carries it with each picture: process_cc_data_flag and two field-1 byte pairs, a
# caption's control codes in odd parity, in an ITU-T T.35 ATSC ("GA94") SEI, payload type 4.
A53_CC = bytes([0xB5, 0x00, 0x31]) + b"GA94" + bytes([0x03, 0x40 | 2, 0xFF, 0xFC, 0x94, 0x2C, 0xFC, 0xC8, 0x49, 0xFF])


# The file block of a source record of the tests' made-up originals, and what a scan of that file says it read.
ORIGINAL = {"name": "original.mkv", "kind": "stream-container", "sizeBytes": 4 << 30, "fixity": {"qh1": "sha256:" + "5a" * 32}}
READ_OF = {"sizeBytes": ORIGINAL["sizeBytes"], "qh1": ORIGINAL["fixity"]["qh1"]}
WHOLE = "sha256:" + "5c" * 32  # what every byte of ORIGINAL makes
WINDOWS_OF = {"captionSizeBytes": READ_OF["sizeBytes"], "captionQh1": READ_OF["qh1"]}  # what a record's windows name


NO_WORD = {"primaries": None, "transfer": None, "matrix": None, "sideData": []}  # a first frame that names no colours


def clean_scan(end, codec="h264", start=0.0, **more):
    """A scan of every packet of a picture of codec from start to end (seconds) at 25 frames a second, complete, that
    found no caption signature, as a record or a deletion's read of ORIGINAL keeps it; more, what it says otherwise; an
    endsAt, chapters or firstFrame of None is left out. Its first frame says nothing of its light, by default, its file has no
    subtitle, and its picture and its sound, streams 0 and 1, start with it."""
    scan = dict({"form": 5, "codec": codec, "complete": True, "packets": round((end - start) * 25),
                 "span": {"start": start, "end": end}, "captions": False, "hdr10plus": False, **READ_OF, "sha256": WHOLE,
                 "endsAt": more.get("sizeBytes", READ_OF["sizeBytes"]), "chapters": 0, "firstFrame": NO_WORD, "subtitles": [],
                 "starts": [{"index": i, "at": start, "priming": 0.0} for i in (0, 1)]}, **more)
    return {k: v for k, v in scan.items() if k not in ("endsAt", "chapters", "firstFrame") or v is not None}


def proven(file=None, packets=25000, more=(), **verified):
    """A package of a title whose scan proves that an original has no fields (frames_proven): a read-through of the
    file a record describes (file, its file block; ORIGINAL's by default) that read packets pictures, by default those
    of 1000 s at 25 a second, and found it progressive; more, what its scan says otherwise, and verified, what its
    read-through does (what the sample said was to be done follows done)."""
    file, more, decoded = file or ORIGINAL, dict(more), verified.get("frames", packets)
    return {"scan": dict({
        "found": "progressive", "done": "none", "judgedBy": "pictures", "fieldOrder": "progressive", "order": None,
        "orderBy": None, "orderSeen": False, "frameRate": "25/1", "filter": None,
        "idet": {"frames": 1000, "tff": 1, "bff": 0, "progressive": 949, "undetermined": 50, "repeatedTop": 0,
                 "repeatedBottom": 1, "matchedCombed": 1, "matchedDetermined": 950, "matchedRun": 1, "cadenceBlocks": 0,
                 "otherBlocks": 199, "blindBlocks": 1, "windows": {"film": 0, "video": 0, "whole": 5, "unsure": 0, "detail": 0}},
        "verified": dict({
            "form": 1, "streamIndex": 0, "codec": "h264", "ok": True, "complete": True, "why": None,
            "sampleDone": more.get("done", "none"), "sampleFound": "progressive", "frames": packets, "packets": packets,
            "leading": 0, "determined": packets * 9 // 10, "interlacedFrames": 0, "chunksInFields": 0, "otherOrder": 0,
            "matchedUnsure": 0, "seen": 0, "blindRun": 12, "combedOut": 3, "combedOutRun": 1, "repeats": 2,
            "offCadence": decoded // 5, "droppedDistinct": 0, "uncertainCycles": 0, "sizeBytes": file["sizeBytes"],
            "qh1": file["fixity"]["qh1"], "sha256": WHOLE}, **verified)}, **more)}


FFPROBE_71 = "ffprobe version 7.1 Copyright (c) 2007-2024 the FFmpeg developers"


LINES = 900  # how many lines every subtitle of a made-up original has


def numbered(probe, manifest):
    """The numbers a packager states of a whole package (record logic 20), written into its manifest wherever it says none: each sound starts
    where the probe has it, the picture at 0 with every one of its pictures, and each subtitle and script has its LINES. A number a
    test gives, None too, stays as it is."""
    at = {st.get("index"): st for st in probe["streams"]}
    film = next((st for st in probe["streams"] if st.get("codec_type") == "video"), {})
    for st in at.values():
        if st.get("codec_type") == "audio":
            st.setdefault("start_time", "0.000000")

    def start(st):
        try:
            return float(st.get("start_time"))
        except (TypeError, ValueError):  # one the probe doesn't say: its package has it at 0
            return 0.0
    ren = manifest["renditions"]
    for v in ren["video"]:
        v.setdefault("startMs", 0)
        v.setdefault("pictures", 25000)
    for a in ren["audio"] + ren.get("audioSurround", []):
        a.setdefault("startMs", round((start(at.get(a.get("sourceStreamIndex"), {})) - start(film)) * 1000))
    for s in manifest["subtitles"]:
        s.setdefault("cues", LINES)
        s.setdefault("emptyCues", 0)
        if s.get("styled"):
            s["styled"].setdefault("cues", LINES)
            s["styled"].setdefault("emptyCues", 0)


def whole_title(rec, of_probe=None, of_manifest=None, scanned=()):
    """A title whose original the whole gate lets go (version_gate names nothing), as (source record, its probe, package
    record): 1000 s of H.264, a stereo sound and a subtitle, both English, read by the plan's windows and a scan of
    every packet, no captions in either; and a package that carries all of it, whose scan proves the original whole
    frames, and whose numbers are the original's (numbered); its scan has its streams start where its probe does, its sound behind as many samples as that says (initial_padding, none by default). The record logic writes both records, from the probe and the manifest as of_probe and of_manifest change
    them; scanned, what the scan of the packets says otherwise."""
    probe = {"format": {"filename": "original.mkv", "format_name": "matroska,webm", "start_time": "0.000000", "duration": "1000.000000",
                        "size": str(ORIGINAL["sizeBytes"]), "tags": {}}, "chapters": [],
             "streams": [{"index": 0, "codec_type": "video", "codec_name": "h264", "profile": "High", "pix_fmt": "yuv420p",
                          "width": 1920, "height": 800, "sample_aspect_ratio": "1:1", "color_transfer": "bt709",
                          "field_order": "progressive", "start_time": "0.000000", "avg_frame_rate": "25/1", "r_frame_rate": "25/1",
                          "disposition": {"default": 1}, "tags": {}},
                         {"index": 1, "codec_type": "audio", "codec_name": "aac", "profile": "LC", "channels": 2,
                          "disposition": {"default": 1}, "tags": {"language": "eng"}},
                         {"index": 2, "codec_type": "subtitle", "codec_name": "subrip", "disposition": {"default": 0},
                          "tags": {"language": "eng"}}]}
    manifest = {"packagedAt": "2026-12-23T09:00:00Z", "packager": "tests", "durationMs": 1000000, "scan": proven()["scan"],
                "renditions": {
                    "video": [{"id": "v0", "dir": "hls/v0", "codec": "hev1.1.6.L120.B0", "width": 1920, "height": 800,
                               "bitrateBps": 8000000, "hdr": False, "frameRate": "25/1", "segments": 167, "targetDuration": 6,
                               "videoRange": "SDR", "encoder": "hevc_nvenc", "sourceStreamIndex": 0, "durationMs": 1000000}],
                    "audio": [{"id": "a0", "dir": "hls/a0", "codec": "mp4a.40.2", "language": "eng", "default": True, "channels": 2,
                               "bitrateBps": 192000, "segments": 167, "sourceStreamIndex": 1, "sourceChannels": 2,
                               "durationMs": 1000000}]},
                "subtitles": [{"id": "sub0", "path": "subs/0.vtt", "language": "eng", "sourceStreamIndex": 2}]}
    if of_probe:
        of_probe(probe)
    probe["format"].setdefault("nb_streams", len(probe["streams"]))
    probe["format"].setdefault("nb_programs", 0)
    if of_manifest:
        of_manifest(manifest)
    numbered(probe, manifest)
    lines = [{"index": st["index"], "events": LINES} for st in probe["streams"] if st.get("codec_type") == "subtitle"]
    film = rec.film_of(probe) or probe["streams"][0]
    starts = [{"index": st["index"], "at": rec.seconds(st.get("start_time")), "priming": rec.priming_of(st.get("initial_padding", 0), f"1/{st.get('sample_rate')}")} for st in probe["streams"]
              if (st is film or st.get("codec_type") == "audio") and st.get("index") is not None]
    plan = rec.plan_of(probe, 1000000, ORIGINAL)
    windows = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
               for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))]
    source, _ = rec.source_record("5b0e4f0e-8d0b-5a53-9a4e-7f3f0d3a1c11", "original.mkv", ORIGINAL["sizeBytes"],
                                  taken_at="2026-12-23T08:00:00Z", taken_by="tests", library_path="original.mkv",
                                  qh1=ORIGINAL["fixity"]["qh1"], probe=copy.deepcopy(probe), probe_version=FFPROBE_71,
                                  captions={film["index"]: {"windows": windows, "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF}},
                                  signature={film["index"]: clean_scan(1000.0, film["codec_name"], chapters=len(probe["chapters"]), firstFrame={
                                      "primaries": film.get("color_primaries"), "transfer": film.get("color_transfer"), "matrix": film.get("color_space"),
                                      "sideData": ["H.26[45] User Data Unregistered SEI message"]}, **{"subtitles": lines, "starts": starts, **dict(scanned)})})
    package, _ = rec.package_record("0b5a4a55-0a8e-5c55-8f0e-3f6f2f1f7a11", manifest, [("subs/0.vtt", "0" * 64, 9)], source=source)
    return source, probe, package


def version_of(*titles):
    """The record of a version of the sources of titles ((source record, probe) each), with every chapter of theirs."""
    return {"sourceIds": [s.get("sourceId") for s, _ in titles],
            "chapters": [{"startMs": i, "endMs": i, "title": None} for i, _ in enumerate(c for _, p in titles for c in p.get("chapters") or [])]}


def gate_of(m, source, probe, package, reads=(), standing=None, packages=None, version=None):
    """The whole gate (version_gate) of the tool module m of a title of one source, its keys sorted."""
    return sorted(m.version_gate(version or version_of((source, probe)), [source], package, standing,
                                 [package] if packages is None else packages, [probe], [list(reads)]))


def mp4_box(kind, body=b""):
    return (8 + len(body)).to_bytes(4, "big") + kind + body


def playlist_of(many, ends="m4s", init=True, lasts=None):
    """A media playlist of many segments as the packager writes it, of 6 s each, or as long as lasts says, a text for each."""
    return ("#EXTM3U\n#EXT-X-VERSION:6\n## Generated by a packager\n#EXT-X-TARGETDURATION:6\n#EXT-X-PLAYLIST-TYPE:VOD\n" + ('#EXT-X-MAP:URI="init.mp4"\n' if init else "")
            + "".join(f"#EXTINF:{lasts[i - 1] if lasts else '6.000'},\nseg-{i:05d}.{ends}\n" for i in range(1, many + 1)) + "#EXT-X-ENDLIST\n").encode()


def segments_of(folder, many):
    """The files of a rendition's folder of many segments but its playlist, {path: bytes}: its init and its segments."""
    return {f"{folder}/{n}": body for n, body in (("init.mp4", mp4_box(b"ftyp", b"isom") + mp4_box(b"moov", folder.encode())), *(
        (f"seg-{i:05d}.m4s", mp4_box(b"styp", b"msdh") + mp4_box(b"moof", b"m" * 9) + mp4_box(b"mdat", f"{folder} {i}".encode())) for i in range(1, many + 1)))}


def ordinary_package():
    """What a package record names of the files beside it, and those files, {path: bytes}, as the packager writes them: two rungs,
    a stereo sound and its companion of more channels, a WebVTT with its script and its own rendition, a VobSub, a PGS of a stream without a cue,
    a font, thumbnails and the master playlist."""
    folders = {"hls/v0": 2, "hls/v1": 1, "hls/a0": 2, "hls/a1": 1}
    files = {n: body for d, many in folders.items() for n, body in {**segments_of(d, many), f"{d}/playlist.m3u8": playlist_of(many)}.items()}
    of = lambda *dirs: [{"dir": d, "segments": folders[d], "durationMs": folders[d] * 6000} for d in dirs]  # noqa: E731
    files.update({"hls/v0/iframes.m3u8": b"i", "hls/s0/playlist.m3u8": playlist_of(1, "vtt", False), "hls/s0/seg-00001.vtt": b"WEBVTT", "subs/0.vtt": b"WEBVTT", "subs/0.ass": b"[Script Info]",
                  "subs/1.idx": b"idx", "subs/1.sub": b"sub", "subs/2.sup": b"", "subs/fonts/3.ttf": b"font", "hls/master.m3u8": b"master",
                  "trickplay/thumbnails.vtt": b"WEBVTT", "trickplay/sprite-0001.jpg": b"jpg"})
    return {"renditions": {"video": of("hls/v0", "hls/v1"), "audio": of("hls/a0"), "audioSurround": of("hls/a1")},
            "subtitles": [{"path": "subs/0.vtt", "format": "webvtt", "hls": "hls/s0", "styled": {"path": "subs/0.ass", "format": "ass"}},
                          {"path": "subs/1.idx", "format": "vobsub"}, {"path": "subs/2.sup", "format": "pgs"}],
            "fonts": [{"path": "subs/fonts/3.ttf"}], "trickplay": {"vttPath": "trickplay/thumbnails.vtt"}, "hls": {"master": "hls/master.m3u8"},
            "trailers": []}, files


def stream_read(film):
    """What a read-through says of the stream it read, of a probe's film (film_of)."""
    return {"streamIndex": film["index"], "codec": film["codec_name"]} if film else {}


def packets_of(rec, record, probe):
    """The packets a read-through of a record's file counts, of the length its kept probe gives the picture."""
    plan = rec.plan_of(probe, record["container"].get("durationMs"), record["file"])
    return round((plan["end"] - plan["start"]) / plan["step"]) if plan else 25000


def captioned_clips(tmp):
    """Made with ffmpeg: H264 (H.264 whose every picture carries an A53 caption, its audio the first stream
    and a cover beside it), MPEG2 (MPEG-2 encoded from it with -a53cc 1, the captions in its user data) and
    PLAIN (H.264, none), 2 s each; LATE, 12 s of H.264 at 25 frames, a keyframe every 100, whose
    captions start at its 100th picture, as an encoder that writes them only where there is text leaves
    them; LATER, the same in a Matroska file whose first picture is at 10 s, which counts its
    duration from 0; LONG, 120 s of H.264 at 25 frames, a keyframe a second, without captions, and LONG_CC,
    the same with them in every picture, long enough for the plan's six windows; SHORT60, 60 s with a
    keyframe every two seconds, too short for them; TAIL and BETWEEN, LONG with them from 110 s on, past the last
    window, and from 40 to 50 s, between two; and NO_KEY, 12 s with them only before its first keyframe. None
    without ffmpeg and ffprobe, or where they make other clips."""
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return None
    ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *a],
                                   capture_output=True)
    raw, made = os.path.join(tmp, "plain.h264"), bytearray()
    picture = ["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=25:duration=2"]
    ff(*picture, "-c:v", "libx264", "-preset", "ultrafast", "-x264-params", "slices=1", "-f", "h264", raw)
    if not os.path.isfile(raw):
        return None
    sei = b"\x00\x00\x00\x01" + bytes([0x06, 0x04, len(A53_CC)]) + A53_CC + b"\x80"

    def caption(source, target, first=0, end=None):
        """The H.264 stream at source again at target, an A53 cc_data SEI before the slice of each picture
        from the first-th on, up to the end-th where one is given."""
        data, made, pos, picture = open(source, "rb").read(), bytearray(), 0, 0
        for m in re.finditer(rb"\x00\x00\x01(.)", data, re.DOTALL):
            start = m.start() - 1 if m.start() and data[m.start() - 1] == 0 else m.start()
            if m.group(1)[0] & 0x1F in (1, 5):  # a slice: one per picture
                if picture >= first and (end is None or picture < end):
                    made += data[pos:start] + sei
                    pos = start
                picture += 1
        with open(target, "wb") as f:
            f.write(bytes(made + data[pos:]))

    caption(raw, os.path.join(tmp, "captioned.h264"))
    late = os.path.join(tmp, "late.h264")
    ff("-f", "lavfi", "-i", "testsrc2=size=320x240:rate=25:duration=12", "-c:v", "libx264", "-preset", "ultrafast",
       "-x264-params", "slices=1:keyint=100:min-keyint=100:scenecut=0", "-f", "h264", late)
    if not os.path.isfile(late):
        return None
    caption(late, os.path.join(tmp, "late-captioned.h264"), first=100)
    cover = os.path.join(tmp, "cover.png")
    ff("-f", "lavfi", "-i", "color=c=red:s=64x64", "-frames:v", "1", cover)
    clips = {name: os.path.join(tmp, f"{name}.{ext}")
             for name, ext in (("H264", "mkv"), ("MPEG2", "ts"), ("PLAIN", "mkv"), ("LATE", "mkv"), ("LATER", "mkv"))}
    ff("-f", "lavfi", "-i", "sine=duration=2", "-framerate", "25", "-i", os.path.join(tmp, "captioned.h264"),
       "-map", "0:a", "-map", "1:v", "-c:a", "aac", "-c:v", "copy", "-attach", cover, "-metadata:s:t:0",
       "mimetype=image/png", "-metadata:s:t:0", "filename=cover.png", clips["H264"])
    ff("-i", clips["H264"], "-map", "0:1", "-c:v", "mpeg2video", "-q:v", "4", "-a53cc", "1", clips["MPEG2"])
    ff(*picture, "-c:v", "libx264", "-preset", "ultrafast", clips["PLAIN"])
    ff("-framerate", "25", "-i", os.path.join(tmp, "late-captioned.h264"), "-c", "copy", clips["LATE"])
    ff("-i", clips["LATE"], "-c", "copy", "-output_ts_offset", "10", clips["LATER"])
    for name, seconds, keys in (("LONG", 120, 25), ("SHORT60", 60, 50)):
        clips[name] = os.path.join(tmp, f"{name}.mkv")
        ff("-f", "lavfi", "-i", f"testsrc2=size=320x240:rate=25:duration={seconds}", "-c:v", "libx264", "-preset",
           "ultrafast", "-x264-params", f"slices=1:keyint={keys}:min-keyint={keys}:scenecut=0", "-f", "h264",
           os.path.join(tmp, f"{name}.h264"))
        ff("-framerate", "25", "-i", os.path.join(tmp, f"{name}.h264"), "-c", "copy", clips[name])
    caption(os.path.join(tmp, "LONG.h264"), os.path.join(tmp, "LONG_CC.h264"))
    clips["LONG_CC"] = os.path.join(tmp, "LONG_CC.mkv")
    ff("-framerate", "25", "-i", os.path.join(tmp, "LONG_CC.h264"), "-c", "copy", clips["LONG_CC"])
    for name, first, end in (("TAIL", 110 * 25, None), ("BETWEEN", 40 * 25, 50 * 25)):
        clips[name] = os.path.join(tmp, f"{name}.mkv")
        caption(os.path.join(tmp, "LONG.h264"), os.path.join(tmp, f"{name}.h264"), first, end)
        ff("-framerate", "25", "-i", os.path.join(tmp, f"{name}.h264"), "-c", "copy", clips[name])
    # LATE's stream without its first keyframe's slice, captions in its first 50 pictures: all before a keyframe
    data = open(late, "rb").read()
    slices = [m.start() for m in re.finditer(rb"\x00\x00\x01[\x65\x25\x45\x41\x01\x21\x61]", data)]
    headless = os.path.join(tmp, "headless.h264")
    with open(headless, "wb") as f:
        f.write(data[:slices[0]] + data[slices[1]:])
    caption(headless, os.path.join(tmp, "NO_KEY.h264"), 0, 50)
    clips["NO_KEY"] = os.path.join(tmp, "NO_KEY.mkv")
    ff("-framerate", "25", "-i", os.path.join(tmp, "NO_KEY.h264"), "-c", "copy", "-copyinkf", clips["NO_KEY"])
    return clips if all(os.path.isfile(p) for p in clips.values()) else None


# The first bytes of the user data of an MPEG-1 or MPEG-2 picture that carries closed captions, by who wrote it so,
# and of what lies in the same place and is none: active format description, bar data, a 3D signal, nothing known.
USER_DATA = {"A53": b"GA94\x03\x42\xff", "DVD": b"CC\x01\xf8\x9e\xff", "SCTE-20": b"\x03\x01\x0b", "SCTE-20, marked": b"\x03\x81\x0b",
             "Dish Network": b"\x05\x02\x02\x04", "ReplayTV 4000": b"\xbb\x02\x94\x2c\xcc\x02\x94\x2c",
             "ReplayTV 5000": b"\x99\x02\x94\x2c\xaa\x02\x94\x2c", "GA94, additional EIA-608 data": b"GA94\x04\x41\xff",
             "GA94, luma PAM data": b"GA94\x05\x41\xff", "Divicom": b"\x02\x09\x04\x94\x2c", "DirecTV": b"\x06\x02\x07\x94\x2c",
             "GXF": b"\x73\x52\x21\x06\x94\x2c"}
# And SEI messages of an H.264 picture: type 4, a size, the T.35 message.
SEI_DATA = {"H.264, A53": b"\x04\x0b\xb5\x00\x31GA94\x03\x41\xff\xfc", "H.264, additional EIA-608 data": b"\x04\x0b\xb5\x00\x31GA94\x04\x41\xff\xfc",
            "H.264, luma PAM data": b"\x04\x0b\xb5\x00\x31GA94\x05\x41\xff\xfc", "H.264, DirecTV": b"\x04\x09\xb5\x00\x2f\x03\x05\x41\xff\xfc\x94",
            "H.264, DirecTV, longer": b"\x04\xfe\xb5\x00\x2f\x03" + b"\x55" * 250}
NO_SEI_DATA = {"H.264, bar data": b"\x04\x0a\xb5\x00\x31GA94\x06\x0f", "H.264, DirecTV of another type": b"\x04\x08\xb5\x00\x2f\x04\x05\x41\xff\xfc",
               "H.264, DirecTV's bytes elsewhere": b"\x05\x14" + b"\x55" * 16 + b"\xb5\x00\x2f\x03"}
NO_USER_DATA = {"active format": b"DTG1\x41\xf8", "bar data": b"GA94\x06\x0f", "3D": b"JP3D\x03", "an encoder's own": b"x264 - core"}


def spliced(source, target, data, unit, first=30, end=33):
    """The stream at source again at target with data before the first slice of each picture from the first-th to the
    end-th: one whose bytes are a start code 00 00 01 and a unit that matches (a slice's)."""
    raw, made, pos, picture = open(source, "rb").read(), bytearray(), 0, 0
    for m in re.finditer(rb"\x00\x00\x01(.)", raw, re.DOTALL):
        if unit(m.group(1)[0]):
            if first <= picture < end:
                made += raw[pos:m.start()] + data
                pos = m.start()
            picture += 1
    with open(target, "wb") as f:
        f.write(bytes(made + raw[pos:]))


def scans_of_forms(rec, tmp, clips, forms):
    """What a scan says of a clip with each of forms (name: the bytes put into its 31st to 33rd picture) in it: of an
    MPEG-2 picture in a program stream its user data, by the name alone; of an H.264 one in Matroska an SEI NAL unit, by
    a name that starts H.264. {name: its captions}; None where ffmpeg makes no such clip."""
    ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *a],
                                   capture_output=True).returncode == 0
    plain, avc = os.path.join(tmp, "forms.m2v"), os.path.join(tmp, "forms.h264")
    if not (ff("-i", clips["PLAIN"], "-c:v", "mpeg2video", "-q:v", "4", plain)
            and ff("-i", clips["PLAIN"], "-c:v", "libx264", "-preset", "ultrafast", "-x264-params", "slices=1", "-f", "h264", avc)):
        return None
    out = {}
    for i, (name, data) in enumerate(forms.items()):
        h264 = name.startswith("H.264")
        raw, clip = os.path.join(tmp, f"form{i}.{'h264' if h264 else 'm2v'}"), os.path.join(tmp, f"form{i}.{'mkv' if h264 else 'mpg'}")
        spliced(avc if h264 else plain, raw, (b"\x00\x00\x01\x06" + data + b"\x80") if h264 else b"\x00\x00\x01\xb2" + data,
                (lambda b: b & 0x1F in (1, 5)) if h264 else (lambda b: b == 1))
        if not ff("-fflags", "+genpts", "-framerate", "25", "-i", raw, "-c", "copy", *([] if h264 else ["-f", "vob"]), clip):
            return None
        scan = next(iter(rec.caption_scan(clip, rec.ffprobe(clip)).values()), {})
        out[name] = (scan.get("captions"), scan.get("complete"))
    return out


def carried_clips(tmp, clips):
    """Made with ffmpeg from captioned_clips' clips, as the closed list of how captions and fields are carried
    reads them: PS, the MPEG-2 picture in an MPEG program stream (on the list); C608, H.264 without A53 in
    a QuickTime file with the captions in a c608 track of their own; FIELDS, H.264 coded interlaced, top
    field first; TMCD, PLAIN's picture in a QuickTime file with a timecode track, a data stream the lists
    know; and, off the lists, FLV (PLAIN's picture in an FLV file) and MPEG4 (an MPEG-4 Part 2 picture in
    Matroska). None where they could not be made."""
    ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *a],
                                   capture_output=True).returncode == 0
    made = {name: os.path.join(tmp, f"{name}.{ext}") for name, ext in
            (("PS", "mpg"), ("C608", "mov"), ("FIELDS", "mkv"), ("FLV", "flv"), ("MPEG4", "mkv"), ("TMCD", "mov"))}
    picture = ["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=25:duration=2"]
    ok = [ff("-i", clips["MPEG2"], "-c", "copy", "-f", "vob", made["PS"]),
          ff("-f", "lavfi", "-i", f"movie={clips['H264']}:si=1[out0+subcc]", "-map", "0:v", "-map", "0:s",
             "-c:v", "libx264", "-preset", "ultrafast", "-a53cc", "0", "-c:s", "copy", made["C608"]),
          ff(*picture, "-vf", "setfield=tff", "-c:v", "libx264", "-preset", "ultrafast", "-flags", "+ildct+ilme",
             made["FIELDS"]),
          ff("-i", clips["PLAIN"], "-c", "copy", made["FLV"]),
          ff(*picture, "-c:v", "mpeg4", made["MPEG4"]),
          ff("-i", clips["PLAIN"], "-c", "copy", "-timecode", "00:00:00:00", made["TMCD"])]
    return made if all(ok) else None


def test_captions_and_fields(t):
    rec = load_tool(RECORDS)

    def source(probe, captions=None, signature=None):
        path = probe["format"]["filename"]
        doc, _ = rec.source_record(str(uuid.uuid4()), "Example Film (2024).mkv", os.path.getsize(path), taken_at=GOLDEN_AT,
                                   taken_by="packager", library_path="Example Film (2024)/Example Film (2024).mkv",
                                   qh1=rec.qh1(path), probe=probe, probe_version="ffprobe test",
                                   **({} if captions is None else {"captions": captions}),
                                   **({} if signature is None else {"signature": signature}))
        return doc

    def told(doc):
        picture = next(x for x in doc["streams"] if x["type"] == "video" and not x["dispositions"].get("attachedPic"))
        windows = picture.get("captionWindows")
        return (picture["index"], picture["closedCaptions"],
                None if windows is None else [(w["at"], w["frames"] > 0, w["captions"]) for w in windows],
                doc["essence"]["closedCaptions"], doc["essence"].get("closedCaptionsKnown"))

    shown = lambda *captions: [(at, True, c) for at, c in zip(rec.CAPTION_WINDOWS, captions)]
    whole = lambda captions: [(0.0, True, captions)]
    with tempfile.TemporaryDirectory() as tmp:
        clips = captioned_clips(tmp)
        if clips is None:
            t.skip("an original's closed captions read from its frames", "no ffmpeg and ffprobe to make clips with")
            if os.environ.get("LIBRARY_V2_CLIPS") == "required":
                t.ok("the clips are made: CI installs ffmpeg for them (LIBRARY_V2_CLIPS=required)", False,
                     "no ffmpeg and ffprobe")
        else:
            probes = {name: rec.ffprobe(p) for name, p in clips.items()}
            t.eq("an original whose picture carries A53 captions, recorded from its probe alone as before, says it "
                 "carries none, and does not know it: ffprobe says a stream's captions only of one it decoded a frame of",
                 told(source(probes["H264"])), (1, False, None, False, None))
            read = {name: rec.caption_windows(p, probes[name]) for name, p in clips.items()}
            w0 = lambda n: next(iter(read[n].values()))["windows"]
            t.eq("a picture long enough is read in the plan's six windows - its start, and 10 to 90 % of the span its "
                 "probe gives, the last at most 30 s short of its end -, each from a keyframe of its own, each of all "
                 "its 48 packets: they show captions of one that has them in every picture, and none of one without "
                 "them; the read reports the span it measured, the probe's, and the gop of its first 1200 packets",
                 {n: (list(read[n]), [(w["at"], w["frames"], w["captions"]) for w in w0(n)],
                      [w["start"] for w in w0(n)], read[n][0]["span"], read[n][0]["gop"]) for n in ("LONG", "LONG_CC")},
                 {"LONG": ([0], [(at, 48, False) for at in rec.CAPTION_WINDOWS], [0.0, 12.0, 36.0, 60.0, 84.0, 90.0],
                           {"start": 0.0, "end": 120.0}, 1.0),
                  "LONG_CC": ([0], [(at, 48, True) for at in rec.CAPTION_WINDOWS], [0.0, 12.0, 36.0, 60.0, 84.0, 90.0],
                              {"start": 0.0, "end": 120.0}, 1.0)})
            version = subprocess.run(["ffprobe", "-version"], capture_output=True, text=True).stdout.split()[2]
            t.eq("a read records the release of the ffprobe it ran, and the record keeps it on its picture",
                 (read["LONG"][0].get("ffprobe"), next(x for x in source(probes["LONG"], read["LONG"])["streams"]
                                                       if x["type"] == "video").get("captionFfprobe")),
                 (version, version))
            t.eq("a picture whose places lie closer than a window reaches is read whole, every packet counted and "
                 "decoded: the picture's, not the audio's or the cover's, of an MPEG-2 picture's user data as of an "
                 "H.264 SEI, of captions that start at its 100th frame, and of one of 60 s whose places fall on one "
                 "another",
                 {n: (list(read[n]), [(w["at"], w["frames"] > 0, w["captions"]) for w in w0(n)],
                      w0(n)[0].get("whole"), w0(n)[0]["frames"] == w0(n)[0].get("packets"))
                  for n in ("H264", "MPEG2", "PLAIN", "LATE", "LATER", "SHORT60")},
                 {"H264": ([1], whole(True), True, True), "MPEG2": ([0], whole(True), True, True),
                  "PLAIN": ([0], whole(False), True, True), "LATE": ([0], whole(True), True, True),
                  "LATER": ([0], whole(True), True, True), "SHORT60": ([0], whole(False), True, True)})
            t.eq("the plan's span is what the probe gives, the picture's start_time and the file's length: of a "
                 "Matroska picture that starts at 10 s, whose file counts its length from 0, 10 to 32 s; the read "
                 "measures 10 to 22 s, which is no plan's span - it shows the captions it found, and of one without "
                 "them it would tell nothing",
                 (probes["LATER"]["format"]["duration"], rec.picture_span(clips["LATER"], probes["LATER"],
                                                                          rec.picture_stream(probes["LATER"])),
                  (w0("LATER")[0]["start"], w0("LATER")[0]["end"], w0("LATER")[0]["frames"]), read["LATER"][0]["span"],
                  told(source(probes["LATER"], read["LATER"]))[1:],
                  rec.windows_tell_none(dict(read["LATER"][0], windows=[dict(w0("LATER")[0], captions=False)]),
                                        rec.plan_of(probes["LATER"], 22000))),
                 ("22.000000", (10.0, 32.0), (10.0, 22.0, 300), {"start": 10.0, "end": 22.0},
                  (True, whole(True), True, True), False))
            t.eq("each window counts how many of its frames were interlaced and how many repeat a field: none of a "
                 "progressive picture",
                 {n: [(w["interlacedFrames"], w["repeatFrames"]) for w in w0(n)] for n in ("H264", "LONG")},
                 {"H264": [(0, 0)], "LONG": [(0, 0)] * 6})
            scans = {n: rec.caption_scan(p, probes[n]) for n, p in clips.items()}
            six_none = shown(False, False, False, False, False, False)
            t.eq("so its record keeps them and says the captions, and knows them, the six of a long picture as the "
                 "whole of a short one; one without them knows it has none only by a scan of every packet beside "
                 "them, and by its windows alone, six or the whole picture, does not",
                 ([told(source(probes[n], read[n])) for n in ("H264", "LATE", "LONG_CC", "PLAIN", "LONG", "SHORT60")],
                  [told(source(probes[n], read[n], scans[n])) for n in ("PLAIN", "LONG", "SHORT60")]),
                 ([(1, True, whole(True), True, True), (0, True, whole(True), True, True),
                   (0, True, shown(True, True, True, True, True, True), True, True),
                   (0, False, whole(False), False, None), (0, False, six_none, False, None),
                   (0, False, whole(False), False, None)],
                  [(0, False, whole(False), False, True), (0, False, six_none, False, True),
                   (0, False, whole(False), False, True)]))
            t.eq("a scan reads every packet of the picture, none decoded, and says how many and over what span on the "
                 "file's own timeline, or ends at the first that carries a signature: the picture's, beside the "
                 "audio and the cover, in an H.264 SEI and in an MPEG-2 picture's user data",
                 {n: (list(s), {k: v for k, v in next(iter(s.values())).items() if k != "form"}) for n, s in scans.items()},
                 {"H264": ([1], {"codec": "h264", "complete": False, "captions": True}),
                  "MPEG2": ([0], {"codec": "mpeg2video", "complete": False, "captions": True}),
                  **{n: ([0], {"codec": "h264", "complete": False, "captions": True})
                     for n in ("LATE", "LATER", "LONG_CC", "TAIL", "BETWEEN", "NO_KEY")},
                  **{n: ([0], {"codec": "h264", "complete": True, "captions": False, "packets": e * 25,
                               "span": {"start": 0.0, "end": float(e)}, "hdr10plus": False,
                               "sizeBytes": os.path.getsize(clips[n]), "qh1": rec.qh1(clips[n]),
                               "sha256": "sha256:" + digest(clips[n]), "endsAt": os.path.getsize(clips[n]), "chapters": 0,
                               "firstFrame": dict(NO_WORD, sideData=["H.26[45] User Data Unregistered SEI message"]),
                               "subtitles": [], "starts": [{"index": 0, "at": 0.0, "priming": 0.0}]})
                     for n, e in (("PLAIN", 2), ("LONG", 120), ("SHORT60", 60))}})
            # captions no window sees: past the last one, and between two
            gone_blind = {}
            for n in ("TAIL", "BETWEEN", "LONG"):
                record, scanned = source(probes[n], read[n]), source(probes[n], read[n], scans[n])
                old = json.loads(json.dumps(record))
                old["essence"]["closedCaptionsKnown"] = True  # as record logic before 12 wrote it
                plan = rec.plan_of(probes[n], record["container"]["durationMs"], record["file"])
                unread = {"closedCaptions": False}
                windows_read = read[n][0]
                whole_read = dict(windows_read, scan=scans[n][0])
                keeps = lambda r, *reads: "closedCaptions" in rec.deletion_gate(
                    [rec.essence_as_read(r["essence"], list(reads), plan) if reads else r["essence"]], unread,
                    rec.gate_holds([r], (), [probes[n]], list(reads)))
                gone_blind[n] = (told(record)[2], [keeps(record), keeps(old), keeps(scanned), keeps(record, windows_read),
                                                   keeps(old, windows_read), keeps(old, whole_read)])
            t.eq("captions only past the last window, or only between two, are seen by none of the six: such an "
                 "original is kept by its record, by one of the older logic that says it knows, by a read of windows, "
                 "and by a scan, in its record or in the deletion's read, which finds them; one without captions goes "
                 "by the scan alone",
                 gone_blind, {"TAIL": (six_none, [True] * 6), "BETWEEN": (six_none, [True] * 6),
                              "LONG": (six_none, [True, True, False, True, True, False])})
            other = dict(read["LONG"][0], scan=scans["LONG"][0])
            of_other = {}
            for n in ("BETWEEN", "LONG"):
                plan = rec.plan_of(probes[n], 120000, source(probes[n])["file"])
                goes = lambda r, *reads: "closedCaptions" not in rec.deletion_gate(
                    [rec.essence_as_read(r["essence"], list(reads), plan)], {}, rec.gate_holds([r], (), [probes[n]], list(reads)))
                of_other[n] = [goes(source(probes[n]), other), goes(source(probes[n], read["LONG"], scans["LONG"]))]
            t.eq("a scan speaks for the file it read alone: the read of a picture without captions, given for another file "
                 "of the same length, codec, rate and pictures that has them, in its deletion or in its record, tells "
                 "nothing of it; given for its own it does", of_other, {"BETWEEN": [False, False], "LONG": [True, True]})
            t.eq("a scan finds closed captions in an MPEG-2 picture's user data in every form a release of ffmpeg's "
                 "decoder reads, A53, DVD, SCTE-20 and Dish Network's, and in those it does not, ReplayTV's two, "
                 "Divicom's, DirecTV's, a GXF file's and GA94 of types 4 and 5, in three of its pictures alone; and in an "
                 "H.264 picture's SEI A53, GA94 of types 4 and 5, and DirecTV's; and none in what user data and an SEI carry "
                 "beside them, DirecTV's four bytes where no SEI message of type 4 begins among them",
                 scans_of_forms(rec, tmp, clips, {**USER_DATA, **NO_USER_DATA, **SEI_DATA, **NO_SEI_DATA}),
                 {**dict.fromkeys([*USER_DATA, *SEI_DATA], (True, False)),
                  **dict.fromkeys([*NO_USER_DATA, *NO_SEI_DATA], (False, True))})
            windows, rec.CAPTION_WINDOWS = rec.CAPTION_WINDOWS, (0.0,)
            try:
                first = rec.caption_windows(clips["LATE"], probes["LATE"])
            finally:
                rec.CAPTION_WINDOWS = windows
            t.eq("its first frames alone would have said a picture whose captions start late has none",
                 [(w["captions"], "whole" in w) for w in first[0]["windows"]], [(False, False)])
            short = source(probes["SHORT60"], {0: dict(read["SHORT60"][0], windows=[
                w for w in rec.caption_windows(clips["LONG"], probes["LONG"])[0]["windows"]
                if w["at"] in (0.0, 0.1, 0.3, 0.5)])})
            t.eq("a read of four windows - a 60 s title read as a reader that merges the windows that fall on one "
                 "another reads it - is not known: the plan asks for the six, or the whole picture",
                 (len(short["streams"][0]["captionWindows"]), short["essence"].get("closedCaptionsKnown")), (4, None))
            signed = {n: rec.caption_signature(clips[n], probes[n]) for n in ("H264", "MPEG2", "PLAIN", "LATE", "LATER")}
            t.eq("every packet of a picture read for a caption signature finds it, A53 in an H.264 SEI or in an "
                 "MPEG-2 picture's user data, of captions that start late too, and not of a picture without them",
                 signed, {"H264": {1: True}, "MPEG2": {0: True}, "PLAIN": {0: False}, "LATE": {0: True},
                          "LATER": {0: True}})
            none = rec.caption_windows(clips["PLAIN"], probes["PLAIN"])
            t.eq("a picture whose packets carry it carries closed captions, known, whatever its windows show; one "
                 "whose packets carry none is told nothing more by it",
                 [told(source(probes["PLAIN"], none, {0: True})), told(source(probes["PLAIN"], none, {0: False}))],
                 [(0, True, whole(False), True, True), (0, False, whole(False), False, None)])
            t.eq("and the picture keeps what it found", [
                next(x for x in source(probes["PLAIN"], none, sig)["streams"] if x["type"] == "video").get(
                    "captionSignature") for sig in ({0: True}, {0: False}, {})], [True, False, None])
            more = carried_clips(tmp, clips)
            if more is None:
                t.skip("the closed list of how captions and fields are carried, read of made clips",
                       "ffmpeg made no such clips")
                if os.environ.get("LIBRARY_V2_CLIPS") == "required":
                    t.ok("the clips of the closed lists are made (LIBRARY_V2_CLIPS=required)", False, "ffmpeg made none")
            else:
                probed = {n: rec.ffprobe(p) for n, p in more.items()}
                records = {n: source(probed[n], rec.caption_windows(p, probed[n]), rec.caption_scan(p, probed[n]))
                           for n, p in more.items()}
                pictures = {n: next(x for x in r["streams"] if x["type"] == "video") for n, r in records.items()}
                t.eq("a file is on the closed lists of how captions and fields are carried by its container, its "
                     "film's codec and its streams, as the analyzer names them: an MPEG program stream, a c608 "
                     "track, a timecode track; a record keeps what is off them in the analyzer's names: an FLV "
                     "file, an MPEG-4 Part 2 picture",
                     {n: (r["container"]["format"], r["offList"], rec.off_list(probed[n])) for n, r in records.items()},
                     {"PS": ("mpeg", [], []), "C608": ("mov,mp4,m4a,3gp,3g2,mj2", [], []),
                      "FIELDS": ("matroska,webm", [], []), "FLV": ("flv", ["container:flv"], ["container:flv"]),
                      "MPEG4": ("matroska,webm", ["codec:mpeg4"], ["codec:mpeg4"]),
                      "TMCD": ("mov,mp4,m4a,3gp,3g2,mj2", [], [])})
                t.eq("an MPEG-2 picture in a program stream shows its captions read whole and by its signature; a "
                     "file off the lists, read whole and showing none, does not know them, one with a timecode track "
                     "does",
                     {n: told(r)[1:] for n, r in records.items() if n in ("PS", "FLV", "MPEG4", "TMCD")},
                     {"PS": (True, whole(True), True, True), "FLV": (False, whole(False), False, None),
                      "MPEG4": (False, whole(False), False, None), "TMCD": (False, whole(False), False, True)})
                captions = next(x for x in records["C608"]["streams"] if x["type"] == "subtitle")
                t.eq("a c608 track is closed captions of its own: the file carries them, known, though its "
                     "picture carries none",
                     (captions["codec"], captions.get("closedCaptions"), told(records["C608"])[1:],
                      records["C608"]["essence"]["subtitleTracks"]),
                     ("eia_608", True, (False, whole(False), True, True), 1))
                t.eq("a picture coded interlaced counts every frame it decoded interlaced, and is in fields by its "
                     "windows as by its mark",
                     ([(w["frames"], w["interlacedFrames"], w["repeatFrames"]) for w in pictures["FIELDS"]["captionWindows"]],
                      pictures["FIELDS"]["fieldOrder"], records["FIELDS"]["essence"]["interlaced"]),
                     ([(50, 50, 0)], "tb", True))
                t.eq("the gate keeps a file off the list for its captions and its fields alike, one with a "
                     "caption track of its own for its captions, and one whose picture carries them - the program "
                     "stream of the captioned MPEG-2 picture - for its captions, whatever its essence says",
                     {n: sorted(rec.gate_holds([r], [proven(
                         r["file"], packets_of(rec, r, probed[n]), combedOut=0, combedOutRun=0, repeats=0,
                         **stream_read(rec.film_of(probed[n])))], [probed[n]])) for n, r in records.items()},
                     {"PS": ["closedCaptions"], "C608": ["closedCaptions"], "FIELDS": ["interlaced"],
                      "FLV": ["closedCaptions", "interlaced"], "MPEG4": ["closedCaptions", "interlaced"],
                      "TMCD": []})
        bin_dir = os.path.join(tmp, "bin")
        os.makedirs(bin_dir)
        fake = os.path.join(bin_dir, "ffprobe")
        log = os.path.join(tmp, "intervals")
        probe = {"format": {"duration": "200.0", "start_time": "0.5"},
                 "streams": [{"index": 0, "codec_type": "video", "codec_name": "mjpeg", "disposition": {"attached_pic": 1}},
                             {"index": 1, "codec_type": "audio"},
                             {"index": 2, "codec_type": "video", "disposition": {}, "avg_frame_rate": "25/1"}]}

        def frames(at, *types):
            return json.dumps({"frames": [{"best_effort_timestamp_time": f"{float(at) + n * 0.04:.6f}",
                                           "duration_time": "0.040000",
                                           "side_data_list": [{"side_data_type": x} for x in types]} for n in range(3)]})

        listing, shown_packets = os.path.join(tmp, "listing"), os.path.join(tmp, "shown-packets")

        def answering(answers, body=None):
            """An ffprobe that answers a read of frames at an interval by answers, and else shows a frame there, or runs body. It lists the packets
            of the file listing, a line each, and shows those of shown_packets, as many as it is asked for, beside a scan's first frame; a first line
            #48:47 there gives 47 to who asks for 48. Each packet of the picture, stream 2, is a keyframe at 0.5 s, and so is the one of the sound, stream 1."""
            with open(fake, "w") as f:
                space = rec.CAPTION_SCAN["bounds"]["addressSpaceMiB"] << 20
                f.write(f"#!{sys.executable}\nimport os, sys, json, resource, time\na = sys.argv\n"
                        "whole, entries, mov = '-select_streams' not in a, a[a.index('-show_entries') + 1], 'mov' in a\n"
                        "if '-read_intervals' in a and 'skip_samples' in entries:\n"  # where a stream of an MP4 starts
                        "    assert mov and '-ignore_editlist' not in a and entries == 'packet=pts_time,dts_time,flags:packet_side_data=skip_samples', a\n"
                        "    print(json.dumps({'packets': [{'pts_time': '0.500000', 'dts_time': '0.420000', 'flags': 'K__'}]}))\n"
                        "    sys.exit()\n"
                        "assert whole or a[a.index('-select_streams') + 1] == '2', a\n"
                        "def rows(text, end=''):\n"
                        "    line = '%s' if mov else ('2,' if whole else '') + '0.500000,0.420000,%s,K__'\n"
                        "    print(*(line % x for x in text.splitlines()), *(['1,0.500000,0.500000,9,N/A,K__'] if whole else []), sep='\\n')\n"
                        "fd = int(a[-1].rsplit('/', 1)[1])\n"
                        "assert os.lseek(fd, 0, os.SEEK_CUR) == 0, 'not at the start of the file'\n"
                        "os.lseek(fd, 7, os.SEEK_SET)\n"  # where a read by it leaves the file for the next one
                        "if '-read_intervals' not in a:\n"
                        f"    assert resource.getrlimit(resource.RLIMIT_CPU) == ({rec.CAPTION_SCAN['bounds']['cpuS']},) * 2, 'no bound'\n"
                        f"    assert resource.getrlimit(resource.RLIMIT_AS) == ({space},) * 2 or not sys.platform.startswith('linux'), 'no bound'\n"
                        "    asked = 'size,pos' if mov else 'pts_time,dts_time,size,pos,flags'\n"
                        "    assert entries == 'packet=' + ('stream_index,' if whole else '') + asked and ('-ignore_editlist' in a) is mov, a\n"
                        f"    text = open({listing!r}).read()\n"
                        "    exec(text[1:], dict(globals(), print=rows)) if text[:1] == '!' else rows(text)\n"
                        "    sys.exit()\n"
                        "at = a[a.index('-read_intervals') + 1]\n"
                        f"open({log!r}, 'a').write(at + '\\n')\n"
                        + (body or f"said = {answers!r}.get(at) or json.dumps({{'frames': [{{'best_effort_timestamp_time':"
                                    f" at.split('%')[0], 'duration_time': '0.04', 'side_data_list': []}}]}})\n"
                                    "if '-show_packets' in a and said[0] == '{':\n"
                                    f"    rows, many = open({shown_packets!r}).read().split(), at.split('#')[1]\n"
                                    "    short = rows.pop(0)[1:].split(':') if rows and rows[0][0] == '#' else [None]\n"
                                    "    rows = [x.split(',') for x in rows][:int(short[1] if short[0] == many else many)]\n"
                                    "    said = json.dumps({'packets_and_frames': [{'type': 'packet', 'size': n, 'pos': p.strip()} for n, p in rows]\n"
                                    "                       + [dict(x, type='frame') for x in json.loads(said)['frames']]})\n"
                                    "print(said)\n"))
            os.chmod(fake, 0o755)
            if os.path.exists(log):
                os.unlink(log)

        path, timeout = os.environ.get("PATH", ""), rec.CAPTION_TIMEOUT
        film_file = os.path.join(tmp, "read.mkv")
        with open(film_file, "wb") as f:
            f.write(b"a film")
        got, asked, gops = [], [], []
        everywhere = ["0.500%+#48", "20.500%+#48", "60.500%+#48", "100.500%+#48", "140.500%+#48", "170.500%+#48"]
        try:
            os.environ["PATH"] = bin_dir + os.pathsep + path
            for answers in ({}, {"140.500%+#48": frames(140.5, rec.CAPTION_SIDE_DATA)},
                            {"20.500%+#48": json.dumps({"frames": []}), "60.500%+#48": "not json"}):
                answering(answers)
                got_read = rec.caption_windows(film_file, probe)[2]
                got.append([(w["at"], w["frames"], w["captions"]) for w in got_read["windows"]])
                gops.append(got_read["gop"])
                asked.append(open(log).read().split())
            nothing = [rec.caption_windows(film_file, {"streams": [{"index": 0, "codec_type": "audio"}]}),
                       rec.caption_windows(film_file, dict(probe, format={})), rec.caption_windows("/nowhere/o.mkv", probe),
                       rec.caption_windows(tmp, probe)]
            answering({}, "import time\ntime.sleep(60)\n")
            rec.CAPTION_TIMEOUT = 1
            started = time.monotonic()
            try:
                rec.caption_windows(film_file, probe)
                stalled = None
            except rec.CaptionsTimeout as e:
                stalled = str(e)
            took = time.monotonic() - started
            os.environ["PATH"] = os.path.join(tmp, "empty")
            nothing.append(rec.caption_windows(film_file, probe))
        finally:
            os.environ["PATH"] = path
            rec.CAPTION_TIMEOUT = timeout
        t.eq("a picture is read over the span its probe gives - from its start time to that plus its length -: its "
             "first 1200 packets listed for its keyframes, its end read past the plan's, then the plan's six windows - "
             "its start, then 10 to 90 % of the way to its end, the last at most 30 s short of it -, every one of "
             "them; a window shows captions where a frame of it does, and one ffprobe decodes nothing of, or answers "
             "garbage of, could not be read and says nothing; a listing of no keyframe gives a gop of 0",
             (got, asked, gops),
             ([[(0.0, 1, False), (0.1, 1, False), (0.3, 1, False), (0.5, 1, False), (0.7, 1, False), (0.9, 1, False)],
               [(0.0, 1, False), (0.1, 1, False), (0.3, 1, False), (0.5, 1, False), (0.7, 3, True), (0.9, 1, False)],
               [(0.0, 1, False), (0.1, 0, False), (0.3, 0, False), (0.5, 1, False), (0.7, 1, False), (0.9, 1, False)]],
              [["%+#1200", "260.500%+#2000", *everywhere]] * 3, [0.0] * 3))
        t.eq("a file without a picture, of no known duration, a path that can't be read as a file, a folder, or a file "
             "without ffprobe tells nothing", nothing, [{}] * 5)
        # a probe that states no rate: there is no plan, and nothing is read
        norate = dict(probe, streams=[*probe["streams"][:2], {k: v for k, v in probe["streams"][2].items()
                                                              if k != "avg_frame_rate"}])
        try:
            os.environ["PATH"] = bin_dir + os.pathsep + path
            answering({"0.500%+#48": frames(0.5)})
            unplanned = rec.caption_windows(film_file, norate)
            unplanned_asked = open(log).read().split() if os.path.exists(log) else []
        finally:
            os.environ["PATH"] = path
        t.eq("of a probe that states no rate there is no plan: nothing is read, no frame step is measured, and the "
             "gate knows nothing",
             (unplanned, unplanned_asked, rec.plan_of(norate, 200000)), ({}, [], None))
        fake_ffmpeg = os.path.join(bin_dir, "ffmpeg")
        said = []
        # 5000 packets of a byte each at 25 a second, from 0.5 s: the 200 s the probe gives
        coded = dict(probe, format=dict(probe["format"], format_name="matroska,webm"),
                     streams=[*probe["streams"][:2], dict(probe["streams"][2], codec_name="h264")])
        # a Matroska file's head and its segment: its two tracks, the cover its probe lists, an attached file of nothing, and a void of four bytes
        film = bytes.fromhex("1a45dfa38018538067971654ae6b84ae80ae801941a4698361a780ec84") + b"film"
        coded_plan = rec.plan_of(coded, 200000, {"sizeBytes": len(film), "fixity": {
            "qh1": "sha256:" + hashlib.sha256(film + len(film).to_bytes(8, "big")).hexdigest()}})
        listed = lambda n=5000, size=1, as_="h264": f"#tb 0: 1/100\n#media_type 0: video\n#codec_id 0: {as_}\n" + "".join(
            f"0, {50 + i * 4 - 8}, {50 + i * 4}, {4}, {size}, 0x0000{', F=0x0' if i else ''}\n" for i in range(n))
        found = b"\xb5\x00\x31GA94\x03" + b"x" * 64

        original = os.path.join(tmp, "o.mkv")
        with open(original, "wb") as f:
            f.write(film)
        of_original = {"sizeBytes": len(film), "qh1": rec.qh1(original)}

        def scanning(out, listing_, err="", code=0, body="", file=original, of=coded, again=None, shown=None):
            """What the record logic says of a scan by an ffmpeg that hands on out and lists listing_, says err and exits code; the second reader lists the
            packets again, and the read of the first frame shows those of shown: by default those the first one lists, a place each."""
            same = "".join(f"{x.split(',')[4].strip()},{i}\n" for i, x in enumerate(x for x in listing_.splitlines() if x.startswith("0,")))
            for where_, rows in ((listing, again), (shown_packets, shown)):
                with open(where_, "w") as f:
                    f.write(same if rows is None else rows)
            with open(fake_ffmpeg, "w") as f:
                f.write(f"#!{sys.executable}\nimport os, sys, time\na = sys.argv\n"
                        "assert '-xerror' in a and a.count('-copyinkf') == 2 and a[a.index('-threads') + 1] == '1', a\n"
                        f"assert ('-ignore_editlist' in a) is {of['format'].get('format_name') == rec.CHAPTER_CONTAINER}, a\n"
                        "assert a[a.index('-i') + 1].startswith('/dev/fd/'), a\n"
                        f"assert a[a.index('-copyts') - 2:a.index('-copyts')] == ['-f', {str(of['format'].get('format_name')).split(',')[0]!r}] "
                        f"or {of['format'].get('format_name')!r} not in {rec.CONTAINERS!r}, a\n"
                        f"os.write(int(a[-1].split(':')[1]), {listing_!r}.encode())\n"
                        f"sys.stdout.buffer.write({out!r}); sys.stdout.flush()\n{body}\n"
                        f"sys.stderr.write({err!r})\nsys.exit({code})\n")
            os.chmod(fake_ffmpeg, 0o755)
            os.environ["PATH"] = bin_dir + os.pathsep + path
            try:
                return rec.caption_scan(file, of).get(2), rec.caption_signature(file, of)
            finally:
                os.environ["PATH"] = path

        every, short_of = b"x" * 5000, {"form": 5, "codec": "h264", "complete": False, "captions": False}
        of_original = dict(of_original, sha256="sha256:" + digest(original), starts=[
            {"index": 2, "at": 0.5, "priming": 0.0}, {"index": 1, "at": 0.5, "priming": None}])  # the probe says nothing of the sound's initial_padding
        for case in ((every, listed()), (every, listed(), "[h264 @ 0x0] error while decoding"), (every, listed(), "", 1),
                     (b"", ""), (found, "", "[h264 @ 0x0] error while decoding", 1), (every[:-1], listed()),
                     (every, listed() + "garbage\n"), (every, "")):
            said.append(scanning(*case))
        t.eq("a scan is complete, and says none, only where ffmpeg, stopping at the first error, exited 0, said "
             "nothing, and listed as many bytes as it handed on; one that said an error, exited with one, handed on "
             "other bytes than it listed, or whose listing can't be read is cut short, and one that handed on "
             "nothing tells nothing; a signature found is found whatever came after",
             said, [(clean_scan(200.5, start=0.5, **of_original), {2: False}), (short_of, {}), (short_of, {}), (None, {}),
                    (dict(short_of, captions=True), {2: True}), (short_of, {}), (short_of, {}), (short_of, {})])
        # the first frame: of the first packets, of more of them where those give none, and none where they give none either
        coloured = json.dumps({"frames": [{"color_primaries": "bt2020", "color_transfer": "smpte2084", "color_space": "bt2020nc", "side_data_list": [{"side_data_type": x} for x in "abab"]}, {"color_transfer": "bt709"}]})
        none, framed = json.dumps({"frames": []}), []
        for answers, more in (({"%+#48": coloured}, None), ({"%+#48": none, "%+#480": coloured}, None), ({"%+#48": none, "%+#480": none}, None), ({"%+#48": "not json", "%+#480": none}, None),
                              ({}, f"print({coloured!r})\nsys.exit(1)\n")):
            answering(answers, more)
            scan = scanning(every, listed())[0]
            framed.append((scan["complete"], scan.get("firstFrame"), list(dict.fromkeys(open(log).read().split()))))  # it scans twice
        answering({"%+#48": coloured})
        light = {"primaries": "bt2020", "transfer": "smpte2084", "matrix": "bt2020nc", "sideData": ["a", "b"]}
        t.eq("a complete scan says what the first frame says of its light, read from the first packets, or from more where those give no frame; it doesn't say it where none is decoded; "
             "and where that read fails, in an answer that is none or an error, it is not complete",
             framed, [(True, light, ["%+#48"]), *[(True, x, ["%+#48", "%+#480"]) for x in (light, None)], (False, None, ["%+#48"]), (False, None, ["%+#48"])])
        rows = [f"1,{i}\n" for i in range(5000)]
        of_all = lambda xs: "".join(xs)  # noqa: E731
        by_two = {"the same packets": of_all(rows), "one packet less": of_all(rows[:-1]), "one more": of_all(rows + ["1,5000\n"]), "as many, one a byte longer": of_all(rows[:-1] + ["2,4999\n"]),
                  "as many bytes, one packet less": of_all(rows[:-2] + ["2,4998\n"]), "nothing": "", "a line that is no packet": of_all(rows + ["x\n"]),
                  "an error at its end": f"!print({of_all(rows)!r}, end=''); sys.exit(1)"}
        t.eq("a scan is complete only where a second reader of the file lists as many packets, of as many bytes: a disk that says the file ends where it doesn't ends one of the two "
             "without an error",
             {n: scanning(every, listed(), again=x)[0]["complete"] for n, x in by_two.items()}, {n: n == "the same packets" for n in by_two})
        t.eq("whichever of the two it was: one that handed on less than the other lists is not complete either, though the probe's length would let it tell none",
             (scanning(every[:4990], listed(4990), again=of_all(rows))[0], rec.scan_tells_none(scanning(every[:4990], listed(4990))[0], coded_plan)), (short_of, True))
        t.eq("the second reader is given the file from its start, wherever the read before left it, and runs under the scan's bounds and no larger: a stand-in that fails otherwise lists every packet",
             [scanning(every, listed())[0]["complete"], rec.CAPTION_SCAN["bounds"]["cpuS"] != rec.CAPTION_BOUNDS["cpuS"]], [True, True])
        few = lambda n: (every[:n], listed(n))  # noqa: E731
        first_reads = {"all it asked for": (scanning(every, listed()), True), "a packet less": (scanning(every, listed(), shown=of_all(rows[:47])), False), "one packet alone": (scanning(every, listed(), shown=rows[0]), False),
                       "none": (scanning(every, listed(), shown=""), False), "its last one cut short": (scanning(every, listed(), shown=of_all(rows[:47] + ["0,47\n"])), False),
                       "one from another place": (scanning(every, listed(), shown=of_all(rows[:47] + ["1,5047\n"])), False), "others of the file, as an edit list has it": (scanning(every, listed(), shown=of_all(rows[90:138])), True),
                       "all 30 of a short picture": (scanning(*few(30)), True), "29 of its 30": (scanning(*few(30), shown=of_all(rows[:29])), False)}
        t.eq("the read of the first frame is held to the packets the second reader lists: it got as many as it asked for, or all there are, each of its size and at its place, or the scan is not complete, "
             "and says nothing of a first frame that may lack a part of what it says",
             {n: (x[0]["complete"], x[0].get("firstFrame")) for n, (x, _) in first_reads.items()}, {n: (want, light if want else None) for n, (_, want) in first_reads.items()})
        answering({"%+#48": none, "%+#480": coloured})
        t.eq("each of its reads is: one that gave no frame because it ended early is no reason to go by the next",
             [scanning(every, listed(), shown=x)[0].get("firstFrame") for x in (None, of_all(rows[:480]), of_all(rows[:479]), of_all(["#480:479\n", *rows]), of_all(["#48:47\n", *rows]))],
             [light, light, None, None, None])
        answering({})
        try:
            answering({}, "import time\ntime.sleep(60)\n")
            rec.CAPTION_TIMEOUT = 1
            hung = scanning(every, listed())[0]
            os.environ["PATH"] = os.path.join(tmp, "empty")
            with open(original, "rb", buffering=0) as f:
                not_there = rec.first_frame(rec.Opened(original, f, "matroska,webm"), coded["streams"][2]), rec.packets_again(rec.Opened(original, f, "matroska,webm"), coded["streams"][2], [], time.monotonic() + 9)
        finally:
            os.environ["PATH"] = path
            rec.CAPTION_TIMEOUT = timeout
        answering({})
        t.eq("an ffprobe that hangs or can't be started tells nothing of the first frame, which is not that it names no colours, and lists no packets: the scan is not complete",
             (hung, not_there), (short_of, (None, None)))
        places = []
        try:
            os.environ["PATH"] = bin_dir + os.pathsep + path
            for text_ in ("5,0\n7,188\n3,N/A\n4,100\n", "5,0\n7,188\n", "5,N/A\n4,N/A\n", ""):
                with open(listing, "w") as f:
                    f.write(text_)
                with open(original, "rb", buffering=0) as f:
                    places.append(rec.packets_again(rec.Opened(original, f, "mpegts"), coded["streams"][2], [], time.monotonic() + 60))
        finally:
            os.environ["PATH"] = path
        t.eq("the second reader says too where the packet lies that is the furthest in the file, and how many bytes the packets have from it on, those without a place and those listed late too",
             places, [((many, total, True), end, [], [{"index": 2, "at": at, "priming": 0.0}]) for many, total, end, at in (
                 (4, 19, (188, 14), 0.5), (2, 12, (188, 7), 0.5), (2, 9, (None, 9), 0.5), (0, 0, (None, 0), None))])
        plus = b"\xb5\x00\x3c\x00\x01\x04"
        t.eq("a complete scan says whether a packet carries the signature of HDR10+, which is no caption",
             [scanning(b"x" * 90 + x + b"x" * (4910 - len(x)), listed())[0].get("hdr10plus") for x in (plus, plus[:-1], b"")],
             [True, False, False])
        t.eq("and a scan that ends without an error but before the picture does is no none: the gate holds what it "
             "read to the probe's length",
             [rec.scan_tells_none(scanning(b"x" * n, listed(n))[0], coded_plan) for n in (5000, 4986, 2500)],
             [True, False, False])
        changing = os.path.join(tmp, "changing.mkv")
        with open(changing, "w") as f:
            f.write("x")
        t.eq("a file that is another after the scan than before it was not read whole; an MP4's edit list is not "
             "followed, so what it hides is read; and of a codec the plan knows no signature of nothing is read",
             (scanning(every, listed(), body=f"open({changing!r}, 'a').write('more')", file=changing)[0],
              scanning(every, listed(), of=dict(coded, format=dict(coded["format"], format_name=rec.CHAPTER_CONTAINER)))[0],
              scanning(found, "", of=dict(coded, streams=[dict(coded["streams"][2], codec_name="vc1")]))),
             (short_of, clean_scan(200.5, start=0.5, **dict(of_original, starts=[{"index": i, "at": 0.5, "priming": 0.0} for i in (2, 1)]), endsAt=None, chapters=None), (None, {})))
        t.eq("a path that can't be read as a file - none there, a name ffmpeg would read as a protocol of its own, a "
             "folder - is never read whole, whatever ffmpeg made of it: nothing is told",
             [scanning(every, listed(), file=x) for x in ("/nowhere/o.mkv", "file:" + original, tmp)], [(None, {})] * 3)
        chunk, rec.SIGNATURE_CHUNK = rec.SIGNATURE_CHUNK, 100
        try:
            t.eq("a signature is found wherever it lies across the pieces the packets are read in, its byte of any value "
                 "too; its fixed bytes at other distances are none",
                 ([scanning(b"x" * n + b"\x04" + bytes([n]) + b"\xb5\x00\x2f\x03" + b"x" * 300, listed(1))[1] for n in range(92, 104)],
                  [scanning(b"x" * 90 + x + b"x" * (4910 - len(x)), listed())[1] for x in (
                      b"\x04\xb5\x00\x2f\x03", b"\x04\x01\x02\xb5\x00\x2f\x03", b"\x04\x09\xb5\x00\x2f\x04")]),
                 ([{2: True}] * 12, [{2: False}] * 3))
        finally:
            rec.SIGNATURE_CHUNK = chunk
        swapped, other = os.path.join(tmp, "swapped.mkv"), os.path.join(tmp, "other.mkv")
        for path_, data in ((swapped, b"the one opened"), (other, b"the one put there meanwhile")):
            with open(path_, "wb") as f:
                f.write(data)
        opened = scanning(every, listed(), file=swapped, body=f"os.replace({other!r}, {swapped!r}) if os.path.exists({other!r}) else None\n"
                          "assert open(a[a.index('-i') + 1], 'rb').read() == b'the one opened', a")[0]
        t.eq("the file is opened once: what is read is that open file, never one put at its path meanwhile; that it lost its name there is a change of it, so the scan "
             "is not complete; and ffmpeg is told the container the probe found",
             (opened, open(swapped, "rb").read()), (short_of, b"the one put there meanwhile"))
        # written over in its place while it is read, its size, its two ends and its time as they were
        over = os.path.join(tmp, "over.mkv")

        def fresh():
            with open(over, "wb") as f:
                f.write(film + b"a" * 200000)
            os.utime(over, ns=(10 ** 18, 10 ** 18))
            return rec.file_identity(open(over, "rb"))
        writes = f"f = open({over!r}, 'r+b'); f.seek(100000); f.write(b'b'); f.close(); import os; os.utime({over!r}, ns=(10 ** 18, 10 ** 18))"
        before_it = fresh()
        by_ffmpeg = scanning(every, listed(), file=over, body=writes)[0]
        after_it = rec.file_identity(open(over, "rb"))
        fresh()
        by_other = scanning(every, listed(), file=over, again=f"!print({of_all(rows)!r}, end=''); {writes}")[0]
        fresh()
        t.eq("a file written over in its place between two of a scan's reads, its size, its ends and its time as they were, is not the file it was: its change time says so, and the scan is not complete",
             (by_ffmpeg, by_other, before_it[:5] == after_it[:5], before_it == after_it, scanning(every, listed(), file=over)[0]["complete"]), (short_of, short_of, True, False, True))
        # the scan's own read of the file, for its sha256, ends early
        class Ends(io.FileIO):
            def read(self, n=-1):
                return b"" if n == rec.SIGNATURE_CHUNK and self.tell() else super().read(n)
        opens, chunk, rec.SIGNATURE_CHUNK = rec.open_original, rec.SIGNATURE_CHUNK, 100000
        try:
            whole_hash = scanning(every, listed(), file=over)[0]
            rec.open_original = lambda path_: Ends(path_)
            part = scanning(every, listed(), file=over)[0]
        finally:
            rec.open_original, rec.SIGNATURE_CHUNK = opens, chunk
        t.eq("a sha256 is of the whole file or none: where the read of its bytes ends before its size the scan is not complete", (whole_hash.get("sha256"), part), ("sha256:" + digest(over), short_of))
        t.eq("a listing that names another codec than the probe's picture, or none, is no scan of that picture",
             [scanning(every, listed(as_="mpeg2video"))[0], scanning(every, listed().replace("#codec_id", "#codec"))[0]],
             [short_of] * 2)
        bounds = dict(rec.CAPTION_SCAN["bounds"])
        hung = []
        try:
            for bound in ({"stallS": 1}, {"timeoutS": 1}):
                rec.CAPTION_SCAN["bounds"] = dict(bounds, **bound)
                try:
                    hung.append(scanning(b"x", listed(1), body="time.sleep(30)"))
                except rec.CaptionsTimeout as e:
                    hung.append(str(e).startswith("ffmpeg handed nothing of stream 2"))
                try:
                    hung.append(scanning(b"x", listed(1), again="!time.sleep(30)"))
                except rec.CaptionsTimeout as e:
                    hung.append(str(e).startswith("ffprobe listed no packet of stream 2"))
        finally:
            rec.CAPTION_SCAN["bounds"] = bounds
        t.eq("a scan that hands nothing on, or is not done in its time, is killed, its second reader too: what the picture carries can't be "
             "told", hung, [True] * 4)
        t.ok("an ffprobe that answers nothing in time is killed, and the read fails saying which stream of which "
             "file: what it carries can't be told", stalled == "ffprobe gave nothing of the keyframes "
             f"of stream 2 of {film_file} within 1 s" and took < 30, stalled)
        # read whole by a stand-in that writes down how it was run: a picture too short for six windows of their own
        # (20 s: every place is its start), and one of 200 s a window of which decodes fewer than its packets; the
        # plan's thread count and bounds, its keyframes listed, its end read, its packets counted and every frame read
        calls = os.path.join(tmp, "whole-reads")
        stream = {"index": 0, "codec_type": "video", "disposition": {}, "avg_frame_rate": "25/1"}
        short = {"format": {"duration": "20.0", "start_time": "0.0"}, "streams": [stream]}
        long_ = {"format": {"duration": "200.0", "start_time": "0.0"}, "streams": [stream]}

        def reading_whole(decoded, code=0, end=20.0, count_code=0):
            with open(fake, "w") as f:
                f.write(f"#!{sys.executable}\nimport json, resource, sys\na = sys.argv[1:]\n"
                        f"open({calls!r}, 'a').write(json.dumps({{'args': a, "
                        "'cpu': resource.getrlimit(resource.RLIMIT_CPU), 'space': resource.getrlimit(resource.RLIMIT_AS)})"
                        " + '\\n')\n"
                        "frames = lambda n: json.dumps({'frames': [{'best_effort_timestamp_time': '%.6f' % (i * 0.04), "
                        "'duration_time': '0.040000', 'interlaced_frame': 0, 'repeat_pict': 0, 'side_data_list': []} "
                        "for i in range(n)]})\n"
                        "if '%+#1200' in a:\n"
                        "    t = lambda i: {0: 0.08, 1: 0.0, 2: 0.04}.get(i, i * 0.04)\n"
                        "    print(json.dumps({'packets': [{'pts_time': '%.6f' % t(i), "
                        "'flags': 'K__' if i in (0, 25, 75, 100) else '___'} for i in range(1200)]}))\n"
                        "elif 'packet=pts_time,duration_time' in a:\n"
                        f"    print(json.dumps({{'packets': [{{'pts_time': '%.6f' % ({end} - 0.04), 'duration_time': '0.040000'}}]}}))\n"
                        "elif '-read_intervals' in a:\n    print(frames(3))\n"
                        "elif '-count_packets' in a:\n"
                        f"    print(json.dumps({{'streams': [{{'nb_read_packets': '{int(end * 25)}'}}]}}))\n"
                        f"    sys.exit({count_code})\n"
                        f"else:\n    print(frames({decoded}))\n    sys.exit({code})\n")
            os.chmod(fake, 0o755)
            if os.path.exists(calls):
                os.unlink(calls)

        wholes, runs = [], []
        try:
            os.environ["PATH"] = bin_dir + os.pathsep + path
            for probe_, decoded, code, end, count_code in ((short, 500, 0, 20.0, 0), (short, 498, 0, 20.0, 0),
                                                           (short, 497, 0, 20.0, 0), (short, 480, 0, 20.0, 0),
                                                           (short, 500, 1, 20.0, 0), (short, 500, 0, 20.0, 1),
                                                           (long_, 5000, 0, 200.0, 0)):
                reading_whole(decoded, code, end, count_code)
                got_read = rec.caption_windows(film_file, probe_)[0]
                wholes.append(([(w["at"], w["frames"], w.get("whole"), w.get("packets"), w.get("leading"), w["captions"])
                                for w in got_read["windows"]], got_read.get("span"), got_read["gop"],
                               rec.windows_tell_none(got_read, rec.plan_of(probe_, int(end * 1000)))))
                runs.append([json.loads(x) for x in open(calls, encoding="utf-8")])
        finally:
            os.environ["PATH"] = path
        # the stand-in gives every window the same three frames from 0: only the start's lie at its place
        six_of_three = [(0.0, 3, None, None, None, False)] + [(at, 0, None, None, None, False)
                                                               for at in rec.CAPTION_WINDOWS[1:]]
        t.eq("a picture whose places lie closer than a window reaches is read whole, its packets counted and every "
             "frame decoded, its leading pictures listed (a keyframe first in decode order, two packets of its group "
             "timed before it: 2): it tells none where it decoded every packet, or every one but those two, and "
             "covers the span; one that decoded fewer is not known, and one whose read - its frames' or its count's - ended with an error (a bound hit), "
             "every frame given or not, is no whole read: a failed window at its start, not known. A long picture a "
             "window of which decoded fewer than half its packets is not read whole: its windows are kept as they "
             "were read, and tell nothing. The gop is the longest run between keyframes of the first 1200 packets "
             "(keyframes at 0, 25, 75 and 100: 50 packets, 2 s)",
             wholes,
             [([(0.0, 500, True, 500, 2, False)], {"start": 0.0, "end": 20.0}, 2.0, True),
              ([(0.0, 498, True, 500, 2, False)], {"start": 0.0, "end": 20.0}, 2.0, True),
              ([(0.0, 497, True, 500, 2, False)], {"start": 0.0, "end": 20.0}, 2.0, False),
              ([(0.0, 480, True, 500, 2, False)], {"start": 0.0, "end": 20.0}, 2.0, False),
              ([(0.0, 0, None, None, None, False)], None, 2.0, False),
              ([(0.0, 0, None, None, None, False)], None, 2.0, False),
              (six_of_three, {"start": 0.0, "end": 200.0}, 2.0, False)])
        calls_made = [c for r in runs for c in r]
        reads_made = [c for c in calls_made if c["args"] != ["-version"]]
        space = [rec.CAPTION_BOUNDS["addressSpaceMiB"] << 20] * 2
        t.ok("and every read, the whole one, the keyframes', the end's and each window's alike, runs under the plan's "
             f"bounds and no larger: one thread, {rec.CAPTION_BOUNDS['cpuS']} s of CPU, "
             f"{rec.CAPTION_BOUNDS['addressSpaceMiB']} MiB of address space where the platform takes it (Linux; "
             "macOS takes none); the release asked of ffprobe (-version) under the same bounds",
             len(reads_made) == 6 * 4 + 16
             and all(c["args"][c["args"].index("-threads") + 1] == "1" for c in reads_made)
             and all(c["cpu"] == [rec.CAPTION_BOUNDS["cpuS"]] * 2
                     and (c["space"] == space or not sys.platform.startswith("linux")) for c in calls_made)
             and [sum(1 for c in r if "-read_intervals" not in c["args"] and c["args"] != ["-version"]) for r in runs]
             == [2, 2, 2, 2, 2, 2, 0]
             and [sum(1 for c in r if c["args"] == ["-version"]) for r in runs] == [1] * 7,
             runs)
        t.eq("a window that decodes too few frames is read once more, 48 packets and the 50 of a gop from its place, the start's "
             "from the file's first packet, and no window a third time",
             [c["args"][c["args"].index("-read_intervals") + 1] for c in runs[-1] if "-show_frames" in c["args"]],
             [x for at in (0.0, 20.0, 60.0, 100.0, 140.0, 170.0) for x in (f"{at:.3f}%+#48", f"{f'{at:.3f}' if at else ''}%+#98")])
        # a long picture whose windows land 15 s before their places, past the slack of a gop of 2 s: they count
        # where the packets listed from each show its keyframe as the last before its place
        listing = os.path.join(tmp, "listing-mode")
        with open(fake, "w") as f:
            f.write(f"#!{sys.executable}\n" + """import json, sys
a = sys.argv[1:]
mode = open(%r).read().strip()
at = a[a.index('-read_intervals') + 1] if '-read_intervals' in a else ''
if at == '%%+#1200':
    print(json.dumps({'packets': [{'pts_time': '%%.6f' %% (i * 0.04), 'flags': 'K__' if i in (0, 25, 75, 100) else '___'}
                                  for i in range(1200)]}))
elif 'packet=pts_time,duration_time' in a:
    print(json.dumps({'packets': [{'pts_time': '199.960000', 'duration_time': '0.040000'}]}))
elif 'packet=pts_time,flags' in a:
    first, place = (float(x) for x in at.split('%%'))
    n = int(round((place - first) / 0.04)) + 1
    keys = {0} | ({125} if mode == 'between' else set())
    print(json.dumps({'packets': [{'pts_time': '%%.6f' %% (first + i * 0.04), 'flags': 'K__' if i in keys else '___'}
                                  for i in range(n)]}))
else:
    place = float(at.split('%%')[0])
    first = max(0.0, place - 15.0)
    print(json.dumps({'frames': [{'best_effort_timestamp_time': '%%.6f' %% (first + i * 0.04), 'duration_time': '0.04',
                                  'side_data_list': []} for i in range(48)]}))
""" % listing)
        os.chmod(fake, 0o755)
        keyed_reads = {}
        try:
            os.environ["PATH"] = bin_dir + os.pathsep + path
            for mode in ("clean", "between"):
                with open(listing, "w") as f:
                    f.write(mode)
                keyed_reads[mode] = rec.caption_windows(film_file, long_)[0]
        finally:
            os.environ["PATH"] = path
        # the file a read names: the one opened, whatever lies at its path meanwhile
        put, meanwhile = os.path.join(tmp, "put.mkv"), os.path.join(tmp, "meanwhile.mkv")
        named = {}
        for case, body in (("the same", ""), ("written to", f"open({put!r}, 'ab').write(b'more')\n"),
                           ("another put at its path", f"os.path.exists({meanwhile!r}) and os.replace({meanwhile!r}, {put!r})\n")):
            for path_, data in ((put, b"the one opened"), (meanwhile, b"the one put there meanwhile")):
                with open(path_, "wb") as f:
                    f.write(data)
            was = {"sizeBytes": 14, "qh1": rec.qh1(put)}
            with open(fake, "w") as f:
                f.write(f"#!{sys.executable}\nimport json, os, sys\n{body}"
                        "opened = sys.argv[-1]\n"
                        "if opened == '-version':\n    sys.exit(0)\n"
                        f"open({log!r}, 'a').write(json.dumps([opened.startswith('/dev/fd/'), sys.argv[sys.argv.index('-f') + 1], "
                        "open(opened, 'rb').read(14).decode()]) + '\\n')\nprint('{}')\n")
            os.chmod(fake, 0o755)
            if os.path.exists(log):
                os.unlink(log)
            try:
                os.environ["PATH"] = bin_dir + os.pathsep + path
                got_read = rec.caption_windows(put, dict(long_, format=dict(long_["format"], format_name="matroska,webm")))[0]
            finally:
                os.environ["PATH"] = path
            named[case] = ({k: got_read[k] for k in was if k in got_read} == was, "sizeBytes" in got_read or "qh1" in got_read,
                           {tuple(json.loads(x)) for x in open(log, encoding="utf-8")})
        every_read = {(True, "matroska", "the one opened")}
        t.eq("a read names the file it read by its size and qh1, and it is the file opened once: every ffprobe is given "
             "that open file, as the container the probe found, never the path, so that another put there meanwhile is "
             "neither read nor named; a file written to while it was read is named by nothing, and so is one that lost its name to another",
             named, {"the same": (True, True, every_read), "written to": (False, False, every_read),
                     "another put at its path": (False, False, every_read)})
        kept = rec.norm_stream({"index": 0, "codec_type": "video", "codec_name": "h264", "disposition": {}},
                               captions=dict(planned_read := {"windows": [], "gop": 1.0}, **READ_OF))
        half = [rec.norm_stream({"index": 0, "codec_type": "video", "codec_name": "h264", "disposition": {}},
                                captions=dict(planned_read, **more)) for more in ({}, {"sizeBytes": 7}, dict(READ_OF, qh1="x"))]
        t.eq("a record keeps the file its windows were read of, and nothing of one a read names by half",
             ({k: kept.get(k) for k in WINDOWS_OF}, [[k for k in WINDOWS_OF if k in x] for x in half]), (WINDOWS_OF, [[]] * 3))
        t.eq("a window whose first frame lies up to 30 s before its place counts where the packets listed from it "
             "show no keyframe between it and its place (keyframeBefore), and tells; one with a keyframe between "
             "landed elsewhere",
             {m: ([(w["at"], w["start"], w["frames"], w.get("keyframeBefore")) for w in r["windows"]],
                  rec.windows_tell_none(r, rec.plan_of(long_, 200000))) for m, r in keyed_reads.items()},
             {"clean": ([(0.0, 0.0, 48, None), (0.1, 5.0, 48, True), (0.3, 45.0, 48, True), (0.5, 85.0, 48, True),
                         (0.7, 125.0, 48, True), (0.9, 155.0, 48, True)], True),
              "between": ([(0.0, 0.0, 48, None)] + [(at, p, 0, None) for at, p in
                                                    zip(rec.CAPTION_WINDOWS[1:], (20.0, 60.0, 100.0, 140.0, 170.0))],
                          False)})
        failed = lambda at, start=0.0:{"at": at, "start": start, "end": start, "frames": 0, "captions": False}
        t.eq("a window is kept as a record keeps it, one that could not be read showing no captions (a reader's "
             "null of it too), one at the picture's start (0) as a reader writes it too; and an entry that is no "
             "window - at no fraction from 0 to 1, without its times or its count, captions null of frames it "
             "decoded or true of none, a count it can't be read for, no object at all - is kept as a failed one, "
             "never left out",
             rec.caption_windows_of([{"at": 0.5, "start": 4.0, "end": 5.92, "frames": 48, "captions": True},
                                     {"at": 0.3, "start": 0.0, "end": 0.0, "frames": 0, "captions": False},
                                     {"at": 0.7, "start": 0.0, "end": 0.0, "frames": 0, "captions": None},
                                     {"at": 0, "start": 0.0, "end": 1.92, "frames": 48, "captions": True},
                                     {"at": 1.2, "start": 0.0, "end": 1.0, "frames": 1, "captions": False},
                                     {"at": 0.1, "start": 2.0, "end": 1.0, "frames": 1, "captions": False},
                                     {"at": 0.7, "start": 0.0, "end": 1.0, "frames": 0, "captions": True},
                                     {"at": 0.9, "start": 0.0, "end": 1.0, "frames": 3, "captions": None},
                                     {"at": 0.9, "start": 0.0, "frames": 3, "captions": True}, "x",
                                     {"at": 0.2, "start": 0.0, "end": 1.0, "frames": 3, "captions": False,
                                      "interlacedFrames": 3, "repeatFrames": 1},
                                     {"at": 0.4, "start": 0.0, "end": 1.0, "frames": 3, "captions": False,
                                      "interlacedFrames": 4},
                                     {"at": 0.6, "start": 0.0, "end": 1.0, "frames": 3, "captions": False,
                                      "repeatFrames": True},
                                     {"at": 0.5, "start": "60.0", "end": 62.0, "frames": 48, "captions": True}]),
             [{"at": 0.5, "start": 4.0, "end": 5.92, "frames": 48, "captions": True}, failed(0.3), failed(0.7),
              {"at": 0.0, "start": 0.0, "end": 1.92, "frames": 48, "captions": True}, failed(0.0), failed(0.1, 2.0),
              failed(0.7), failed(0.9), failed(0.9), failed(0.0),
              {"at": 0.2, "start": 0.0, "end": 1.0, "frames": 3, "captions": False, "interlacedFrames": 3,
               "repeatFrames": 1}, failed(0.4), failed(0.6), failed(0.5)])
        # a picture of 1000 s from 0 at 25 frames a second: the plan's places 0, 100, 300, 500, 700 and 900 s
        plan = {"start": 0.0, "end": 1000.0, "step": 0.04}
        places = rec.plan_places(plan)
        six = lambda start=None, **more: [dict({"at": a, "start": p if start is None else start,
                                                "end": (p if start is None else start) + 1.92, "frames": 48,
                                                "captions": False}, **more) for a, p in zip(rec.CAPTION_WINDOWS, places)]
        read = lambda windows, span=(0.0, 1000.0), gop=1.0: {"windows": windows, "gop": gop,
                                                             **({"span": {"start": span[0], "end": span[1]}} if span else {})}
        whole_read = lambda frames, packets, **more: [dict({"at": 0, "start": 0.0, "end": 1000.0, "frames": frames,
                                                            "captions": False, "whole": True, "packets": packets,
                                                            "leading": 0}, **more)]
        moved = lambda by, keyed=False: [dict(w, start=round(w["start"] + by, 3), end=round(w["end"] + by, 3),
                                              **({"keyframeBefore": True} if keyed else {})) if w["at"] else w
                                         for w in six()]
        tells = [read(six()), read(six()[1:]), read(six(start=0.0)), read(six()[:1]), read([dict(w, frames=23) for w in six()]),
                 read([dict(w, at=round(w["at"] + 0.06, 3)) for w in six()]), read(six()[:-1] + [dict(six()[-1], at=0.7)]),
                 read(six() + [six()[0]]), read([*six()[:2], "x", *six()[3:]]),
                 read([*six()[:3], dict(six()[3], captions=True), *six()[4:]]),
                 read(whole_read(25000, 25000)), read(whole_read(24999, 25000)), read(whole_read(25000, 25000) + six()[1:]),
                 read([dict(whole_read(25000, 25000)[0], at=0.1)]), read([dict(whole_read(25000, 25000)[0], packets=None)]),
                 read([]), None, read(six() + [dict(six()[-1], at=0.95, start=950.0, end=951.92)]),
                 read([dict(w, frames=24) for w in six()]), read([dict(w, keyframeBefore="yes") for w in six()])]
        t.eq("windows tell none only by the plan: the six at their places, on frames of their own and each of at "
             "least half its 48 packets and 24 frames, or the one read of the whole picture that decoded every "
             "packet; five without the start, six on the same frames, one, one of 23 frames, off their places, two "
             "at one place, one too many on the same frames, an entry that is no window, one that shows captions, a "
             "whole read that missed a packet or keeps other windows beside it, or not at 0, or without its "
             "packets, no windows, a seventh window past the six, and a keyframeBefore that is no boolean, are not "
             "known; windows of 24 frames each tell",
             [rec.windows_tell_none(w, plan) for w in tells],
             [True, False, False, False, False, False, False, False, False, False, True, False, False, False, False,
              False, False, False, True, False])
        spans = [read(six(), (0.0, 1000.53)), read(six(), (-0.53, 1000.0)), read(six(), (0.0, 1000.56)),
                 read(six(), (0.6, 1000.0)), read(six(), None), read(six(), (0.0, 990.0)),
                 read(whole_read(24750, 24750, end=990.0)), read(whole_read(25000, 25000, start=0.6))]
        t.eq("and over the plan's span the probe gives: a read whose span is the plan's within a frame step and "
             "0.5 s at either end tells, one further off, or without its span, is not known; so is a whole read that "
             "does not cover the span, and a read without a plan (no start, length or frame rate)",
             ([rec.windows_tell_none(r, plan) for r in spans], rec.windows_tell_none(read(six()), None),
              round(rec.caption_tolerance(plan), 6)),
             ([True, True, False, False, False, False, False, False], False, 0.54))
        without = {k: v for k, v in whole_read(25000, 25000)[0].items() if k != "leading"}
        t.eq("a whole read is complete where it decoded every packet but the stream's own leading pictures, at most 16 "
             "of them, or those too: frames = packets - leading tells, one fewer does not, frames = packets tells, and "
             "one that gives no leading, or more than 16, does not",
             [rec.windows_tell_none(read(w), plan) for w in (
                 whole_read(24998, 25000, leading=2), whole_read(24997, 25000, leading=2),
                 whole_read(25000, 25000, leading=2), [without], whole_read(24984, 25000, leading=16),
                 whole_read(24983, 25000, leading=17), whole_read(25000, 25000, leading=-1),
                 whole_read(25000, 25000, leading=2.0))]
             + [rec.whole_complete(dict(without, leading=3, frames=24997)), rec.whole_complete(without)],
             [True, False, True, False, True, False, False, False, True, False])
        t.eq("a window counts where its first frame lies within max(10 s, gop + 0.5 s) of its place, before or after, "
             "or up to 30 s before it where its keyframe is the last before its place (keyframeBefore); of a gop of 0 "
             "- fewer than two keyframes listed - only at its own place, within a frame step and 0.5 s, keyframe or "
             "not, and never of windows that overlap",
             [rec.windows_tell_none(read(moved(by, keyed), gop=g), plan) for by, g, keyed in
              ((-9.9, 1.0, False), (-10.1, 1.0, False), (-10.1, 1.0, True), (-29.9, 1.0, True), (-30.1, 1.0, True),
               (9.9, 1.0, False), (10.1, 1.0, False), (10.1, 1.0, True), (-12.4, 12.0, False), (-12.6, 12.0, False),
               (-0.5, 0.0, False), (0.5, 0.0, False), (-0.6, 0.0, False), (-5.0, 0.0, True))]
             + [rec.windows_tell_none(read([*six()[:2], dict(six()[2], end=six()[3]["start"] + 1), *six()[3:]], gop=0.0), plan),
                rec.windows_tell_none(read(six(), gop=-1.0), plan), rec.windows_tell_none(read(six(), gop="1"), plan)],
             [True, False, True, True, False, True, False, False, True, False, True, True, False, False,
              False, False, False])
        # of 120 s at 25 frames a second the places are 0, 12, 36, 60, 84 and 90 s: 6 s apart at the closest
        plan120 = {"start": 0.0, "end": 120.0, "step": 0.04}
        six120 = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
                  for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan120))]
        whole120 = [{"at": 0, "start": 0.0, "end": 120.0, "frames": 3000, "captions": False, "whole": True,
                     "packets": 3000, "leading": 0}]
        t.eq("where two places lie closer than a window reaches - its 48 packets at the frame step, the gop and 0.5 s - "
             "the six tell nothing and the whole read alone tells: of 120 s, a gop of 3.6 s and more",
             [(rec.plan_short(plan120, g), rec.windows_tell_none(read(six120, (0.0, 120.0), g), plan120),
               rec.windows_tell_none(read(whole120, (0.0, 120.0), g), plan120)) for g in (3.5, 3.6)],
             [(False, True, True), (True, False, True)])
        t.eq("a window puts its picture in fields where it counted interlaced frames, or says a count it can't be "
             "read for - more than it decoded, not a whole number, below 0 -; repeated fields alone do not",
             [rec.windows_count_fields(w) for w in (six(), six(interlacedFrames=1), six(repeatFrames=20),
                                                     six(interlacedFrames=49), six(interlacedFrames=1.0),
                                                     six(interlacedFrames="12"), six(repeatFrames=-1), None)],
             [False, True, False, True, True, True, True, True])
        t.eq("a window whose ffprobe exits with an error, or whose first frame is not at its place by the plan's "
             "slack (of a gop of 2 s, 10 s either way), failed: it landed elsewhere",
             [rec.caption_window(0.5, [{"pts_time": "600.0", "duration_time": "0.04"}], 600.0, code)["frames"]
              for code in (0, 1)]
             + [rec.caption_window(0.5, [{"pts_time": t0, "duration_time": "0.04"}], 600.0, 0,
                                   lambda first: rec.window_lands(first, 600.0, 2.0, plan))["frames"]
                for t0 in ("590.0", "589.9", "610.0", "610.1", "0.0")],
             [1, 0, 1, 0, 1, 0, 0])
        t.eq("a window counts the frames ffprobe says are interlaced and those that repeat a field, where it gives "
             "them for every frame",
             [rec.caption_window(0.2, [{"pts_time": str(n * 0.04), "duration_time": "0.04", "interlaced_frame": n % 2,
                                        "repeat_pict": 1 if n == 2 else 0} for n in range(4)], 8.0),
              rec.caption_window(0.2, [{"pts_time": "0.0", "duration_time": "0.04"}], 8.0),
              rec.caption_window(0.2, [], 8.0)],
             [{"at": 0.2, "start": 0.0, "end": 0.16, "frames": 4, "captions": False, "interlacedFrames": 2,
               "repeatFrames": 1},
              {"at": 0.2, "start": 0.0, "end": 0.04, "frames": 1, "captions": False},
              {"at": 0.2, "start": 8.0, "end": 8.0, "frames": 0, "captions": False}])

    # the gate keeps an original that has closed captions, or whose captions are not known, whatever its
    # package carries: it does not use the package's captions
    def win(at, start, captions=True, frames=48):
        return {"at": at, "start": start, "end": start + 1.92, "frames": frames, "captions": captions and frames > 0,
                "interlacedFrames": 0}

    # a picture of 1000 s from 0 at 25 frames a second: the plan's places are 0, 100, 300, 500, 700 and 900 s
    picture = {"format": {"duration": "1000.0", "format_name": "matroska,webm", "start_time": "0.000000"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "h264", "height": 1080, "field_order": "progressive",
         "disposition": {}, "start_time": "0.000000", "avg_frame_rate": "25/1"}]}
    plan = rec.plan_of(picture, 1000000, ORIGINAL)
    planned = lambda *more: {"windows": [win(a, p, False) for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))],
                             "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF, **dict(more)}
    clean = clean_scan(1000.0)
    essence = lambda read=None, scan=None: rec.probed(picture, file=ORIGINAL, captions={0: read} if read is not None else None,
                                                      signature={0: scan} if scan is not None else None)["essence"]
    has = essence([win(0.1, 100.0, False), win(0.5, 500.0)])
    none = essence(planned(), clean)
    failed = essence([win(0.1, 100.0, False), win(0.3, 300.0, frames=0), win(0.5, 500.0, False)], clean)
    unread = essence()
    sampled = essence(planned())
    t.eq("an original's essence knows its captions where its read tells them — a window shows them, or the windows "
         "are the plan's over the span its probe gives and a scan of every packet found none — and not of windows "
         "alone, of a scan alone, where a window could not be read and none shows them, or none was read",
         [(e["closedCaptions"], e.get("closedCaptionsKnown")) for e in (has, none, failed, unread, sampled,
                                                                        essence(None, clean))],
         [(True, True), (False, True), (False, None), (False, None), (False, None), (False, None)])
    hevc = dict(picture, streams=[dict(picture["streams"][0], codec_name="hevc")])
    nothing = planned()
    t.eq("a picture's windows that show none make it know it has none only where its packets, read whole, carry no "
         "caption signature, HEVC as H.264, and a scan proves it was whole: a signature said to be not there, as "
         "records before record logic 12 kept it, does not",
         [[rec.probed(of, file=ORIGINAL, captions={0: nothing}, signature=sig)["essence"].get("closedCaptionsKnown")
           for sig in (None, {0: False}, {0: clean_scan(1000.0, codec)}, {0: True})]
          for of, codec in ((picture, "h264"), (hevc, "hevc"))],
         [[None, None, True, True]] * 2)
    wrong = {"cut short": clean_scan(1000.0, complete=False), "half its packets": dict(clean, packets=12500),
             "of half the picture": clean_scan(500.0), "not from its start": clean_scan(1000.0, start=400.0),
             "of no packets given": {k: v for k, v in clean.items() if k != "packets"},
             "of no span given": {k: v for k, v in clean.items() if k != "span"},
             "of another form": dict(clean, form=6), "read as another codec": clean_scan(1000.0, "hevc"),
             "complete as a word": dict(clean, complete="true"), "captions null": dict(clean, captions=None),
             "no object": [clean]}
    t.eq("a scan that was cut short, or whose own counts don't cover the picture, of another form or codec, or that "
         "can't be read as one, tells nothing: not known, never none",
         ({n: rec.scan_tells_none(s, plan) for n, s in wrong.items()}, rec.scan_tells_none(clean, plan),
          rec.scan_tells_none(clean, None)), (dict.fromkeys(wrong, False), True, False))
    unknown = dict(picture, streams=[dict(picture["streams"][0], codec_name="vc1")])
    t.eq("nor does a scan of a codec the plan knows no signature of, however whole it says it was",
         (rec.scan_tells_none(clean_scan(1000.0, "vc1"), rec.plan_of(unknown, 1000000, ORIGINAL)),
          rec.probed(unknown, file=ORIGINAL, captions={0: nothing}, signature={0: clean_scan(1000.0, "vc1")})["essence"].get(
              "closedCaptionsKnown")), (False, None))
    off = lambda fmt, codec="h264", *more: rec.probed(
        {"format": {"duration": "1000.0", "format_name": fmt}, "streams": [
            {"index": 0, "codec_type": "video", "codec_name": codec, "height": 1080, "disposition": {},
             "start_time": "0.000000", "avg_frame_rate": "25/1"}, *more]},
        captions={0: planned()}, signature={0: clean_scan(1000.0, codec)}, file=ORIGINAL)
    data = {"index": 1, "codec_type": "data", "codec_name": "bin_data", "codec_tag_string": "[0][0][0][0]"}
    cover = {"index": 1, "codec_type": "video", "codec_name": "mjpeg", "disposition": {"attached_pic": 1}}
    offs = [off("asf"), off("matroska,webm", "vc1"), off("mpegts", "h264", data),
            off("matroska,webm", "h264", cover), off("mov,mp4,m4a,3gp,3g2,mj2", "h264",
                                                     {"index": 1, "codec_type": "data", "codec_tag_string": "tmcd"}),
            off("matroska,webm", "h264", {"index": 1, "codec_type": "subtitle", "codec_name": "none"}),
            off("matroska,webm", "h264", dict(cover, codec_name="h264", disposition={})),
            off("matroska,webm", "h264", dict(cover, nb_frames="2400")),
            rec.probed({"format": {"duration": "1000.0", "format_name": "mpegts"}, "streams": [
                dict(picture["streams"][0], height=486)]}, captions={0: nothing}, signature={0: clean}, file=ORIGINAL)]
    t.eq("off the closed lists of how captions are carried — a container, a film's codec or a stream not on them, "
         "one axis at a time, in the analyzer's names —, windows and a scan of every packet that show none do not make a "
         "file know it has none; a cover is no film, a timecode track is on them, a Matroska caption track ffmpeg "
         "names no codec of, a second film, a cover with a length of its own and a picture of an analog capture's "
         "height are off them; windows that show captions tell them all the same",
         ([(e["essence"].get("closedCaptionsKnown"), e["offList"]) for e in offs],
          rec.probed({"format": {"duration": "1000.0", "format_name": "asf"}, "streams": picture["streams"]},
                     captions={0: [win(0.2, 200.0)]})["essence"].get("closedCaptionsKnown")),
         ([(None, ["container:asf"]), (None, ["codec:vc1"]), (None, ["stream:data:bin_data"]), (True, []),
           (True, []), (None, ["stream:subtitle:none"]), (None, ["video-streams:2"]), (None, ["video-streams:2", "codec:mjpeg"]),
           (None, ["picture:vbi-lines"])], True))
    t.eq("and a record written before, which keeps no offList, says it by its container and streams",
         [rec.record_off_list({k: v for k, v in e.items() if k != "offList"}) for e in offs[:4]]
         + [rec.record_off_list({"container": {"format": "matroska,webm"}, "streams": []}),
            rec.record_off_list({"container": {"format": ""}, "streams": []})],
         [["container:asf"], ["codec:vc1"], ["stream:data:bin_data"], [], [], ["container:none"]])
    own = lambda *more: rec.probed({"format": {"duration": "100.0", "format_name": "mov,mp4,m4a,3gp,3g2,mj2"},
                                    "streams": [picture["streams"][0], *more]})
    tracks = [own({"index": 1, "codec_type": "subtitle", "codec_name": "eia_608", "codec_tag_string": "c608"}),
              own({"index": 1, "codec_type": "data", "codec_tag_string": "c708"}),
              own({"index": 1, "codec_type": "subtitle", "codec_name": "mov_text", "codec_tag_string": "tx3g"})]
    t.eq("a stream that is closed captions of its own — eia_608, or a c608 or c708 track — says so, and its file "
         "carries closed captions, known, though its picture was never read; another subtitle says nothing of them",
         [([x.get("closedCaptions") for x in e["streams"][1:]], e["essence"]["closedCaptions"],
           e["essence"].get("closedCaptionsKnown")) for e in tracks],
         [([True], True, True), ([True], True, True), ([None], False, None)])
    old_record = {"container": {"format": "mov,mp4,m4a,3gp,3g2,mj2"}, "essence": {"closedCaptions": False},
                  "streams": [dict(tracks[2]["streams"][0]), {"index": 1, "type": "subtitle", "codec": "eia_608",
                                                              "dispositions": {}}]}
    of_captions = lambda held: {k: why for k, why in held.items() if k == "closedCaptions"}
    t.eq("and the gate keeps an original whose record, written before it said so, or whose probe has such a stream",
         [of_captions(rec.gate_holds([old_record])),
          of_captions(rec.gate_holds([dict(old_record, streams=old_record["streams"][:1])],
                                     probes=[{"format": {"format_name": "mov,mp4,m4a,3gp,3g2,mj2"},
                                              "streams": [{"index": 0, "codec_type": "video", "codec_name": "h264",
                                                           "disposition": {}, "field_order": "progressive"},
                                                          {"codec_type": "data", "codec_tag_string": "c708"}]}]))],
         [{"closedCaptions": "a stream of its record is closed captions of its own"},
          {"closedCaptions": "a stream of its probe is closed captions of its own"}])
    counted = rec.probed(picture, file=ORIGINAL, captions={0: planned(("windows", [dict(planned()["windows"][0], interlacedFrames=3),
                                                                     *planned()["windows"][1:]]))})
    t.eq("a picture whose field order says progressive but a window of which counted interlaced frames is in "
         "fields",
         (counted["streams"][0]["fieldOrder"], counted["essence"]["interlaced"],
          rec.in_fields([dict(counted, essence=dict(counted["essence"], interlaced=False))])),
         ("progressive", True, "a caption window of its picture counted interlaced frames, or a count it can't be read for"))
    read = lambda *windows: dict(planned(), windows=list(windows), scan=clean, at=GOLDEN_AT)
    windows_only = lambda r: {k: v for k, v in r.items() if k != "scan"}
    reads = [dict(planned(), scan=clean, at=GOLDEN_AT), read(win(0.5, 500.0)),
             read(win(0.1, 100.0, False), win(0.3, 300.0, frames=0)),
             read(dict(win(0.1, 100.0, False), interlacedFrames=48)), {}, None,
             dict(planned(), windows=planned()["windows"][1:], scan=clean, at=GOLDEN_AT),
             read({"at": 0, "start": 0.0, "end": 1000.0, "frames": 25000, "captions": False, "interlacedFrames": 0,
                   "whole": True, "packets": 25000, "leading": 0})]
    t.eq("an original's essence as the read its deletion carries tells it: it knows none where the read is the "
         "plan's six windows, or the whole picture read to its last packet, none shows captions and a scan of every "
         "packet found none; carries them "
         "where one does; says nothing more of a read that failed, of one of five windows without the start (made "
         "before the plan) or of one window; and is in fields where a window counted interlaced frames, or of a "
         "read that has no windows",
         [(e.get("closedCaptions"), e.get("closedCaptionsKnown"), e.get("interlaced"))
          for e in (rec.essence_as_read(unread, r, plan) for r in reads)],
         [(False, True, False), (True, True, False), (False, None, False), (False, None, True), (False, None, True),
          (False, None, False), (False, None, False), (False, True, False)])
    t.eq("a read without a scan, or with one that tells nothing, says nothing more, whatever its windows show none of; "
         "one whose scan found a signature carries captions, though it ended there and no window shows them",
         [(e["closedCaptions"], e.get("closedCaptionsKnown")) for e in (rec.essence_as_read(unread, r, plan) for r in (
             windows_only(reads[0]), windows_only(reads[7]), *(dict(reads[0], scan=s) for s in wrong.values()),
             dict(reads[0], scan={"form": 1, "codec": "h264", "complete": False, "captions": True})))],
         [(False, None)] * (2 + len(wrong)) + [(True, True)])
    hevc_plan = rec.plan_of(hevc, 1000000, ORIGINAL)
    gone = lambda probe, record, r, over: sorted(
        k for k in rec.deletion_gate([rec.essence_as_read(record["essence"], r, over)], {},
                                     rec.gate_holds([record], packages=[proven(**stream_read(rec.film_of(probe)))],
                                                    probes=[probe], reads=[r]))
        if k in ("closedCaptions", "interlaced"))
    keeps = ["closedCaptions"]
    taken = lambda p, **more: dict(rec.probed(p, file=ORIGINAL, **more), file=ORIGINAL)
    t.eq("the gate keeps an original whose packets were not read whole for a caption signature, though a deletion's "
         "read of windows tells none - a whole read of it too -, HEVC as H.264, and one whose record says no "
         "signature was found without the scan that proves it; and lets one go whose scan, the read's, found none",
         [[gone(p, taken(p), windows_only(reads[0]), over), gone(p, taken(p), windows_only(reads[7]), over),
           gone(p, taken(p, signature={0: False}), windows_only(reads[0]), over),
           gone(p, taken(p), dict(reads[0], scan=clean_scan(1000.0, other)), over),
           gone(p, taken(p), dict(reads[0], scan=clean_scan(1000.0, codec)), over)]
          for p, codec, other, over in ((picture, "h264", "hevc", plan), (hevc, "hevc", "h264", hevc_plan))],
         [[keeps, keeps, keeps, keeps, []]] * 2)
    t.eq("and the worst of several reads decides: one that shows captions, or one that failed, beside a clean one",
         [(e.get("closedCaptions"), e.get("closedCaptionsKnown"))
          for e in (rec.essence_as_read(unread, rs, plan) for rs in ([reads[0], reads[1]], [reads[0], reads[2]],
                                                               [reads[0], windows_only(reads[0])], [reads[0], reads[7]]))],
         [(True, True), (False, None), (False, None), (False, True)])
    t.eq("so the gate lets go of captions an original's read tells are none, and keeps them where it shows them "
         "or failed",
         [[k for k in rec.deletion_gate([rec.essence_as_read(unread, r, plan)], {"closedCaptions": False}, {})
           if k == "closedCaptions"] for r in reads[:3]],
         [[], ["closedCaptions"], ["closedCaptions"]])
    carrying = {"closedCaptions": True}
    gate = lambda s, p: [k for k in rec.deletion_gate([s], p, {}) if k == "closedCaptions"]
    cases = [(has, carrying), (has, {"closedCaptions": False}), (none, carrying), (none, {"closedCaptions": False}),
             (failed, carrying), (unread, carrying), (sampled, {"closedCaptions": False})]
    t.eq("so the gate keeps an original that has captions or does not know them, whatever its package carries, "
         "and lets one go that knows it has none",
         [gate(*c) for c in cases],
         [["closedCaptions"], ["closedCaptions"], [], [], ["closedCaptions"], ["closedCaptions"], ["closedCaptions"]])
    validator, rebuild = load_tool(VALIDATOR) if have_jsonschema() else None, load_tool(REBUILD)
    t.eq("the validator and the rebuild compute it the same way",
         [[sorted(g([s], p, {})) for s, p in cases] for g in
          ([validator.deletion_gate] if validator else []) + [rebuild.deletion_gate]],
         [[rec.deletion_gate([s], p, {}) for s, p in cases]] * (2 if validator else 1))
    t.eq("the gate has no permissive default: what it holds beyond the essences is given (held), an essence whose "
         "captions or fields are not exactly false and known keeps the original, and no source at all keeps both",
         [[k for k in rec.deletion_gate([dict(none, **c)], {}, {}) if k in ("closedCaptions", "interlaced")]
          for c in ({"closedCaptionsKnown": "true"}, {"closedCaptionsKnown": 1}, {"closedCaptions": "false"},
                    {"closedCaptions": None}, {"interlaced": None}, {"interlaced": "false"})],
         [["closedCaptions"], ["closedCaptions"], ["closedCaptions"], ["closedCaptions"], ["interlaced"],
          ["interlaced"]])
    held_needed = None
    try:
        rec.deletion_gate([none], {})
    except TypeError as e:
        held_needed = str(e)
    t.ok("deletion_gate without what the records hold is refused", bool(held_needed), held_needed)
    t.eq("and of no source it keeps both", [k for k in rec.deletion_gate([], {}, {}) if k in ("closedCaptions", "interlaced")],
         ["closedCaptions", "interlaced"])
    t.eq("a reader's failed window, captions null, is one that could not be read; null of frames it decoded is "
         "a failed one too",
         rec.caption_windows_of([{"at": 0.3, "start": 30.0, "end": 30.0, "frames": 0, "captions": None},
                                 {"at": 0.5, "start": 50.0, "end": 51.92, "frames": 48, "captions": None}]),
         [{"at": 0.3, "start": 30.0, "end": 30.0, "frames": 0, "captions": False},
          {"at": 0.5, "start": 50.0, "end": 50.0, "frames": 0, "captions": False}])

    # what the picture is as far as fields go: the contract's scan as the transcoder writes it
    idet = {"frames": 1000, "tff": 980, "bff": 0, "progressive": 0, "undetermined": 20, "repeatedTop": 0,
            "repeatedBottom": 0, "matchedCombed": 560, "matchedDetermined": 1000, "matchedRun": 14,
            "cadenceBlocks": 0, "otherBlocks": 200, "blindBlocks": 0,
            "windows": {"film": 0, "video": 5, "whole": 0, "unsure": 0, "detail": 0}}
    contract = {"found": "fields", "judgedBy": "pictures", "fieldOrder": "tb", "done": "deinterlaced-frame",
                "order": "tff", "orderBy": "mark", "orderSeen": True, "frameRate": "25/1",
                "filter": "bwdif=mode=send_frame:parity=tff:deint=all", "idet": idet, "verified": None}
    shapes = [dict(contract, done="deinterlaced-field", frameRate="50/1"), contract,
              dict(contract, found="telecine", done="inverse-telecine", frameRate="24000/1001"),
              dict(contract, found="progressive", done="progressive", filter=None),
              dict(contract, found="field-pictures", judgedBy="bitstream", done="fields-kept", filter=None, idet=None),
              dict(contract, found="mixed", done="field-matched"),
              dict(contract, found="unknown", done="unexamined", filter=None, idet=None),
              dict(contract, found="progressive", judgedBy="mark", fieldOrder="progressive", done="none",
                   order="tff", orderBy="default", orderSeen=False, frameRate="24/1", filter=None, idet=None),
              dict(contract, found="mixed", done="fields-left", filter=None),
              dict(contract, found="unexamined", judgedBy="failed", done="unexamined", idet=None),
              dict(contract, done="deinterlaced"), dict(contract, found="maybe"), {"done": "none"},
              {"found": "fields"}, {"kind": "deinterlaced-field", "frameRate": "50/1"}, "deinterlaced", None]
    blocks = [rec.scan_block(x) for x in shapes]
    t.eq("a manifest's scan is the record's as the transcoder's contract says it: what was done and found, every "
         "word it has, fields-left and a found unexamined among them, and one the record does not know kept as it "
         "is; one that says what was done alone was found unknown, one that says what was found alone did "
         "nothing it names; one that says neither, or is no object, was found unknown and did nothing it names; none is none",
         [(b["done"], b["found"], b["frameRate"]) if b else None for b in blocks],
         [("deinterlaced-field", "fields", "50/1"), ("deinterlaced-frame", "fields", "25/1"),
          ("inverse-telecine", "telecine", "24000/1001"), ("progressive", "progressive", "25/1"),
          ("fields-kept", "field-pictures", "25/1"), ("field-matched", "mixed", "25/1"),
          ("unexamined", "unknown", "25/1"), ("none", "progressive", "24/1"), ("fields-left", "mixed", "25/1"),
          ("unexamined", "unexamined", "25/1"), ("deinterlaced", "fields", "25/1"), ("deinterlaced-frame", "maybe", "25/1"),
          ("none", "unknown", None), (None, "fields", None), (None, "unknown", "50/1"), (None, "unknown", None), None])
    verified = {"ok": False, "why": "fields in the read-through", "sampleDone": "progressive",
                "sampleFound": "progressive", "frames": 5000, "chunksInFields": 3, "otherOrder": 0, "offCadence": 0,
                "repeats": 0, "matchedUnsure": 0, "combedOut": 12, "combedOutRun": 4, "droppedDistinct": 0,
                "uncertainCycles": 0, "seen": 4990, "blindRun": 10, "complete": True}
    no_verified = {k: v for k, v in contract.items() if k != "verified"}
    t.eq("and keeps every word of how it was judged and done, the examination's counts and its windows as the "
         "transcoder writes them, and the read-through of the whole title, each count that is one; a key it does "
         "not know is left out, and so are counts and a read-through it does not give; of a count it gives and that is "
         "none, ok is null",
         (blocks[1], rec.scan_block(dict(contract, idet=dict(idet, tff="980", cadence=0.5)))["idet"],
          rec.scan_block(dict(contract, extra="kept?", judgedBy=3, orderSeen="yes")),
          rec.scan_block(dict(contract, verified=dict(verified, frames=-1, extra=1)))["verified"],
          "idet" in blocks[4], rec.scan_block(dict(contract, idet={"windows": {}}))),
         (no_verified, {k: v for k, v in idet.items() if k != "tff"}, dict(no_verified, judgedBy="3", orderSeen=None),
          {k: v for k, v in dict(verified, ok=None).items() if k != "frames"}, False,
          {k: v for k, v in no_verified.items() if k != "idet"}))
    fields = rec.probed({"format": {"duration": "1.0", "format_name": "mpegts"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "mpeg2video", "height": 576, "field_order": "tb",
         "disposition": {}}]}, captions={0: [{"at": f, "start": 0.0, "end": 0.5, "frames": 12, "captions": False} for f in (0.1, 0.3, 0.5, 0.7, 0.9)]})
    manifest = lambda scan: {"packagedAt": GOLDEN_AT, "packager": "packager-test", "durationMs": 1000,
                             "renditions": {"video": [{"id": "v0", "dir": "hls/v0", "codec": "hvc1.1.6.L93.90",
                                                       "width": 1024, "height": 576, "encoder": "hevc_nvenc"}],
                                            "audio": []},
                             "subtitles": [], **({"scan": scan} if scan is not None else {})}
    records = [rec.package_record("c0ffee00-0000-4000-8000-0000000000ab", manifest(x), [], source=fields)[0]
               for x in (*shapes[:8], None)]
    other = [rec.package_record("c0ffee00-0000-4000-8000-0000000000ab", manifest(x), [], source=fields)[0]
             for x in shapes[8:14]]
    t.eq("a package's record keeps a scan in words the record does not know, and its essence what was done where "
         "it says it",
         [(r["scan"]["found"], r["scan"]["done"], r["essence"].get("scan")) for r in other],
         [("mixed", "fields-left", "fields-left"), ("unexamined", "unexamined", "unexamined"),
          ("fields", "deinterlaced", "deinterlaced"), ("maybe", "deinterlaced-frame", "deinterlaced-frame"),
          ("unknown", "none", "none"), ("fields", None, None)])
    t.eq("the package's record keeps it, and its essence what was done; a manifest without one gives the record "
         "it gave",
         ([r.get("scan") for r in records] == [*blocks[:8], None], [r["essence"].get("scan") for r in records]),
         (True, ["deinterlaced-field", "deinterlaced-frame", "inverse-telecine", "progressive", "fields-kept",
                 "field-matched", "unexamined", "none", None]))
    held = lambda gate, *a: [k for k in gate(*a) if k == "interlaced"]
    t.eq("an original marked as fields is kept whatever was done to make its package progressive: no word of "
         "done lets it go, a film's own frames, whole frames as found and every field a frame among them, nor "
         "does no scan; an original not in fields is no loss of the kind",
         ([held(rec.deletion_gate, [fields["essence"]], r["essence"], {}) for r in records],
          [held(rec.deletion_gate, [fields["essence"]], r["essence"], rec.gate_holds([fields], [r])) for r in records],
          fields["essence"]["interlaced"],
          held(rec.deletion_gate, [dict(fields["essence"], interlaced=False)], records[-1]["essence"], {})),
         ([["interlaced"]] * 9, [["interlaced"]] * 9, True, []))
    whole = rec.probed({"format": {"duration": "1.0", "format_name": "matroska,webm"}, "streams": [
        {"index": 0, "codec_type": "video", "codec_name": "hevc", "height": 576, "field_order": "progressive",
         "disposition": {}},
        {"index": 1, "codec_type": "video", "codec_name": "mjpeg", "height": 300, "disposition": {"attached_pic": 1}}]},
        captions={0: [{"at": f, "start": 0.0, "end": 0.5, "frames": 12, "captions": False}
                      for f in (0.1, 0.3, 0.5, 0.7, 0.9)]})
    order = lambda o: dict(whole, streams=[dict(whole["streams"][0], fieldOrder=o), *whole["streams"][1:]])
    probe_of = lambda o: {"streams": [{"index": 0, "codec_type": "video", "disposition": {},
                                       **({} if o is None else {"field_order": o})},
                                      {"index": 1, "codec_type": "video", "codec_name": "png",
                                       "disposition": {"attached_pic": 1}}]}
    readings = [
        ([fields], [], []), ([order("bb")], [], []), ([order("unknown")], [], []), ([order(None)], [], []),
        ([order("Progressive ")], [], []), ([whole], [], [probe_of("tt")]), ([whole], [], [probe_of(None)]),
        ([whole], [], [probe_of("progressive")]),
        *[([whole], [r], []) for r in records],
        ([whole], [records[3], records[0]], []), ([whole], [dict(records[3], scan=dict(blocks[3], found="maybe"))], []),
        ([whole, fields], [], []), ([], [], [])]
    progressive_only = "the scan of a package of the title found progressive without its whole title read through"
    t.eq("an original is in fields read widely: its record's mark, a picture of its record or its probe whose field "
         "order is not exactly progressive (written otherwise, unknown, and none given, which is how ffprobe's JSON "
         "says unknown), or any package of the title, of other sources too, whose scan doesn't let it go - any "
         "found but progressive, and progressive without the whole title read through -, whatever it did; an "
         "attached picture and a package without a scan say nothing",
         [rec.in_fields(*x) for x in readings],
         ["its record is marked interlaced", "its record's field order is 'bb'", "its record's field order is 'unknown'",
          "its record's field order is 'unknown'", "its record's field order is 'Progressive '",
          "its probe's field order is 'tt'", "its probe's field order is 'unknown'", None,
          "the scan of a package of the title found 'fields'", "the scan of a package of the title found 'fields'",
          "the scan of a package of the title found 'telecine'", progressive_only,
          "the scan of a package of the title found 'field-pictures'", "the scan of a package of the title found 'mixed'",
          "the scan of a package of the title found 'unknown'", progressive_only, None, progressive_only,
          "the scan of a package of the title found 'maybe'", "its record is marked interlaced", None])
    t.eq("the essence's mark stays the record's field order of tt, bb, tb or bt alone",
         [rec.probed({"format": {"duration": "1.0"}, "streams": [
             {"index": 0, "codec_type": "video", "codec_name": "hevc", "height": 576, "disposition": {},
              **({} if o is None else {"field_order": o})}]})["essence"]["interlaced"]
          for o in ("tt", "bb", "tb", "bt", "progressive", "unknown", None)],
         [True, True, True, True, False, False, False])
    t.eq("an unmarked original of progressive pictures is kept where one package found fields in it, whatever that "
         "package did, where one found progressive without the whole title read through, and where no package has a scan",
         [held(rec.deletion_gate, [whole["essence"]], r["essence"], rec.gate_holds([whole], [r])) for r in records],
         [["interlaced"]] * 9)
    readers = ([validator] if validator else []) + [rebuild]
    probes_now = [{"format": {"format_name": f}, "streams": [dict(picture["streams"][0], codec_name=c), *more]}
                  for f, c, more in (("asf", "h264", ()), ("matroska,webm", "vc1", ()), ("mpegts", "h264", (data,)),
                                     ("matroska,webm", "h264", (cover,)), ("mov,mp4,m4a,3gp,3g2,mj2", "h264",
                                                                         ({"codec_type": "data", "codec_tag_string": "tmcd"},)))]
    lists = [*offs, whole, fields, old_record, counted]
    t.eq("the validator and the rebuild read fields, the closed list, caption streams and a deletion's read the "
         "same way, and hold an original the same way",
         ([[g.in_fields(*x) for x in readings] for g in readers],
          [[g.gate_holds([x]) for x in lists] for g in readers],
          [[g.off_list(p) for p in probes_now] for g in readers],
          [[g.record_off_list(x) for x in lists] for g in readers],
          [[g.essence_as_read(unread, r, plan) for r in reads] for g in readers],
          [[held(g.deletion_gate, [fields["essence"]], r["essence"], {}) for r in records] for g in readers],
          [[sorted(g.deletion_gate([s["essence"] for s in x[0]], records[-1]["essence"], g.gate_holds(*x)))
            for x in readings] for g in readers]),
         ([[rec.in_fields(*x) for x in readings]] * len(readers),
          [[rec.gate_holds([x]) for x in lists]] * len(readers),
          [[rec.off_list(p) for p in probes_now]] * len(readers),
          [[rec.record_off_list(x) for x in lists]] * len(readers),
          [[rec.essence_as_read(unread, r, plan) for r in reads]] * len(readers),
          [[["interlaced"]] * 9] * len(readers),
          [[sorted(rec.deletion_gate([s["essence"] for s in x[0]], records[-1]["essence"], rec.gate_holds(*x)))
            for x in readings]] * len(readers)))

# The plan every reader of closed captions reads its windows by, pinned: a copy that differs fails the build.
PLAN = os.path.join(TOOLS, "..", "library", "v2", "caption-windows.json")
PLAN_SHA256 = "8da5cf063abf1de5d00f9da924a3c0cf48931726d64ff3df9ea6cf42aa996590"
GATE_BLOCK = ("# ==== the deletion gate, shared ====", "# ==== the deletion gate, shared: end ====")


def test_plan_and_gate(t):
    """The plan of caption windows is the file's bytes, pinned; the shared gate block is the same text in the record
    logic, the validator and the rebuild, their lists the same; the chapter track of an MP4 is on the lists only
    where all five of its conditions hold; and a read-through of a scan is complete only where it counts up."""
    rec = load_tool(RECORDS)
    plan = open(PLAN, "rb").read()
    t.eq("the plan of caption windows is the file library/v2/caption-windows.json, byte for byte, at its pinned "
         "sha256, and the record logic reads nothing else for it",
         (rec.CAPTION_PLAN_JSON.encode("utf-8") == plan, hashlib.sha256(plan).hexdigest()), (True, PLAN_SHA256))
    t.eq("and its constants are the plan's: the start and 10 to 90 %, 30 s of tail that never caps the start and "
         "never half the span, a rate of 1 frame a second at least, 48 packets of which a window decodes half and "
         "24 frames at least, the gop of the first 1200 packets, a frame step and 0.5 s of tolerance on every side, a window's slack of max(10 s, gop "
         "+ 0.5 s) and 30 s before its place where no keyframe lies between, the reach of 48 frame steps, the gop "
         "and 0.5 s, the bounds - one thread, 1280 MiB, 600 s of CPU and 180 s of wall time a read, the reader's "
         "timeout among them -, a whole read of a short picture",
         (rec.CAPTION_WINDOWS, rec.CAPTION_TAIL_S, rec.CAPTION_PLAN["minRate"], rec.CAPTION_PACKETS,
          rec.CAPTION_PLAN["minFrames"], rec.CAPTION_PLAN["packetsShare"], rec.CAPTION_MIN_FRAMES,
          rec.CAPTION_GOP_PACKETS, {k: v for k, v in rec.CAPTION_PLAN["endTolerance"].items() if k != "words"},
          {k: v for k, v in rec.CAPTION_PLAN["placeSlack"].items() if k != "words"},
          {k: v for k, v in rec.CAPTION_PLAN["shortReach"].items() if k != "words"}, rec.CAPTION_TIMEOUT,
          rec.CAPTION_BOUNDS, sorted(rec.CAPTION_PLAN["words"]),
          [k for k in ("short", "span", "startCapped") if k in rec.CAPTION_PLAN]),
         ((0.0, 0.1, 0.3, 0.5, 0.7, 0.9), 30.0, 1, 48, 24, 0.5, 24, 1200, {"frameSteps": 1, "s": 0.5},
          {"s": 10, "gopPlus": 0.5, "backS": 30}, {"packets": 48, "gop": True, "s": 0.5}, 180,
          {"threads": 1, "addressSpaceMiB": 1280, "cpuS": 600, "timeoutS": 180},
          ["end", "frameStep", "picture", "wholeComplete"], []))
    t.eq("and its scan of every packet is the plan's: the codecs whose signatures it knows - every film codec on the "
         "closed lists -, the signatures, one thread, 1280 MiB, two hours of CPU, 120 s without a byte and six hours "
         "at most",
         (rec.CAPTION_SCAN is rec.CAPTION_PLAN["scan"], rec.CAPTION_SCAN["form"], sorted(rec.CAPTION_SCAN["codecs"]),
          sorted(rec.CAPTION_SCAN["codecs"]) == sorted(rec.VIDEO_CODECS),
          {c: rec.CAPTION_SCAN["signatures"][k] for c, k in rec.CAPTION_SCAN["codecs"].items()},
          rec.CAPTION_SCAN["bounds"]),
         (True, 5, ["av1", "h264", "hevc", "mpeg1video", "mpeg2video"], True,
          {"av1": ["b500314741393403", "b500314741393404", "b500314741393405"],
           **dict.fromkeys(("h264", "hevc"), ["b500314741393403", "b500314741393404", "b500314741393405", "04..b5002f03"]),
           **dict.fromkeys(("mpeg1video", "mpeg2video"), ["000001b24741393403", "000001b2434301f8", "000001b20301",
                                                          "000001b20381", "000001b20502", "000001b2bb02", "000001b29902",
                                                          "000001b24741393404", "000001b24741393405", "000001b20209",
                                                          "000001b20602", "000001b273522106"])},
          {"threads": 1, "addressSpaceMiB": 1280, "cpuS": 7200, "stallS": 120, "timeoutS": 21600}))
    stream = {"codec_type": "video", "disposition": {}, "start_time": "2.5", "duration": "100.0",
              "avg_frame_rate": "25/1", "r_frame_rate": "50/1"}
    drop = lambda *keys: {k: v for k, v in stream.items() if k not in keys}
    span_of = lambda p: p and {k: v for k, v in p.items() if k in ("start", "end", "step")}
    of = lambda st, fmt=None, ms=None: span_of(rec.plan_of({"format": fmt or {}, "streams": [st]}, ms))
    t.eq("the plan names the picture's codec as the stored probe gives it, and none where it gives none",
         [rec.plan_of({"format": {}, "streams": [st]})["codec"]
          for st in (dict(stream, codec_name="hevc"), stream)], ["hevc", None])
    t.eq("the plan's span is what the gate knows without reading: the stored probe's picture start_time + duration, "
         "the format's start_time where the picture gives none; where it gives no duration, the record's "
         "container.durationMs before the format's duration, which counts only where the record gives none; its "
         "frame step one over avg_frame_rate, or r_frame_rate where that is exactly 0/0 and nowhere else; none "
         "without a start, a length or a frame rate - no plan where the probe states no rate, or no avg_frame_rate "
         "-, of no picture or of no probe",
         [of(stream), of(drop("start_time"), {"start_time": "1.0"}), of(drop("duration"), None, 60000),
          of(drop("duration"), {"duration": "999.0"}, 60000), of(drop("duration"), {"duration": "50.0"}),
          of(drop("avg_frame_rate")),
          of(drop("start_time")), of(drop("duration")), of(drop("avg_frame_rate", "r_frame_rate")),
          of(dict(stream, avg_frame_rate="0/0")), of(dict(stream, codec_name="png", disposition={"attached_pic": 1})),
          rec.plan_of(None), rec.plan_of({"streams": "x"})],
         [{"start": 2.5, "end": 102.5, "step": 0.04}, {"start": 1.0, "end": 101.0, "step": 0.04},
          {"start": 2.5, "end": 62.5, "step": 0.04}, {"start": 2.5, "end": 62.5, "step": 0.04},
          {"start": 2.5, "end": 52.5, "step": 0.04}, None, None, None, None,
          {"start": 2.5, "end": 102.5, "step": 0.02}, None, None, None])
    film = {"index": 1, "codec_type": "video", "codec_name": "h264", "disposition": {}, "start_time": "0.000000",
            "duration": "100.0", "avg_frame_rate": "25/1"}
    tagged = {"index": 0, "codec_type": "video", "codec_name": "mjpeg", "disposition": {}, "nb_frames": "1",
              "avg_frame_rate": "90000/1", "start_time": "0.000000",
              "tags": {"filename": "cover.jpg", "mimetype": "image/jpeg"}}
    pictures = [{"streams": [tagged, film]},
                {"streams": [dict(tagged, codec_name="png", tags={}, disposition={"attached_pic": 1}), film]},
                {"streams": [dict(film, index=0), film]},
                {"streams": [dict(tagged, codec_name="webp", tags={"filename": "cover.webp", "mimetype": "image/webp"}),
                             film]},
                {"streams": [dict(tagged, tags={"filename": "cover.jpg"}), film]},
                {"streams": [dict(tagged, tags={"mimetype": "image/jpeg"}), film]},
                {"streams": [dict(tagged, nb_frames="2400"), film]},
                {"streams": [dict(tagged, tags=dict(tagged["tags"], DURATION="00:00:05.000000000")), film]},
                {"streams": [tagged]}]
    t.eq("the plan's picture is the probe's film by the closed lists' cover rule - marked (attached_pic, or both a "
         "filename and a mimetype tag), a cover's codec (mjpeg, png, bmp), at most one frame and no length of its "
         "own -, wherever a cover lies: an mjpeg cover marked by its tags alone before the film, and a png marked "
         "attached_pic, leave the film's plan; two streams that could each be the picture - two films, a webp "
         "with a filename and an image/* mimetype, an mjpeg with only a filename or only a mimetype, a tagged "
         "image of 2400 frames or with a DURATION tag, each beside the film - and a file of a cover alone have none; "
         "the reader reads that film too",
         ([span_of(rec.plan_of(p)) for p in pictures], [(rec.picture_stream(p) or {}).get("index") for p in pictures]),
         ([{"start": 0.0, "end": 100.0, "step": 0.04}, {"start": 0.0, "end": 100.0, "step": 0.04}]
          + [None] * 7, [1, 1] + [None] * 7))
    t.eq("the start window lies at the start itself, never capped by the tail; the others at their share of the "
         "span, at most 30 s short of its end and never before its start",
         [rec.plan_places({"start": s0, "end": e0, "step": 0.04}) for s0, e0 in ((0.0, 120.0), (5.0, 25.0),
                                                                               (10.0, 1010.0), (0.0, 40.0))],
         [[0.0, 12.0, 36.0, 60.0, 84.0, 90.0], [5.0] * 6, [10.0, 110.0, 310.0, 510.0, 710.0, 910.0],
          [0.0, 4.0, 10.0, 10.0, 10.0, 10.0]])
    t.eq("a picture is too short for six windows where two places lie closer than 48 frame steps, the gop and "
         "0.5 s: of 300 s at 24 frames a second its places lie 30 s apart, which a gop of 27.6 s reaches and one "
         "of 27.4 s does not; of 40 s, two places fall on one another whatever the gop",
         [rec.plan_short({"start": 0.0, "end": 300.0, "step": 1 / 24}, g) for g in (27.4, 27.6, 0.0)]
         + [rec.plan_short({"start": 0.0, "end": 40.0, "step": 1 / 24}, 0.0)],
         [False, True, False, True])
    blocks = {}
    for name, path in (("record logic", RECORDS), ("validator", VALIDATOR), ("rebuild", REBUILD)):
        text = open(path, encoding="utf-8").read()
        blocks[name] = text[text.index(GATE_BLOCK[0]):text.index(GATE_BLOCK[1])] if GATE_BLOCK[0] in text else None
    t.ok("the shared gate block is the same text in the record logic, the validator and the rebuild",
         blocks["record logic"] is not None and blocks["record logic"] == blocks["validator"] == blocks["rebuild"],
         [k for k, v in blocks.items() if v != blocks["record logic"]])
    lists = ("CONTAINERS", "VIDEO_CODECS", "SCANNED_CODECS", "COVER_CODECS", "CAPTION_CODECS", "CAPTION_TAGS",
             "SUBTITLE_CODECS", "DATA_CODECS", "DATA_TAGS", "CHAPTER_CONTAINER", "CHAPTER_CODEC", "CHAPTER_TAG",
             "VBI_HEIGHTS", "CAPTION_PLAN", "LOSS_FLAGS", "LOSS_COUNTS", "LOSS_LANGUAGES", "WHOLE_FRAMES")
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    t.eq("and so are the lists and the plan each of them reads",
         [[getattr(m, k, None) for k in lists] for m in readers], [[getattr(rec, k) for k in lists]] * len(readers))

    chapters = [{"id": i, "start_time": str(i * 60.0), "end_time": str(i * 60.0 + 60), "tags": {"title": f"C{i}"}}
                for i in range(3)]
    track = {"index": 2, "codec_type": "data", "codec_name": "bin_data", "codec_tag_string": "text", "nb_frames": "3",
             "disposition": {}}
    film = {"index": 0, "codec_type": "video", "codec_name": "h264", "height": 1080, "field_order": "progressive",
            "disposition": {}}
    sound = {"index": 1, "codec_type": "audio", "codec_name": "aac", "channels": 2, "disposition": {}}
    mp4 = lambda *more, fmt="mov,mp4,m4a,3gp,3g2,mj2", marks=chapters: {
        "format": {"format_name": fmt, "duration": "180.0"}, "streams": [film, sound, *more], "chapters": marks}
    cases = [("an MP4's chapter track, every condition met", mp4(track)),
             ("in Matroska", mp4(track, fmt="matroska,webm")),
             ("a codec other than bin_data", mp4(dict(track, codec_name="none"))),
             ("a tag other than text", mp4(dict(track, codec_tag_string="mp4s"))),
             ("no tag", mp4({k: v for k, v in track.items() if k != "codec_tag_string"})),
             ("no chapters", mp4(track, marks=[])), ("no chapters, and a count of none", mp4(dict(track, nb_frames="0"), marks=[])),
             ("a count other than the chapters'", mp4(dict(track, nb_frames="2"))),
             ("no count", mp4({k: v for k, v in track.items() if k != "nb_frames"})),
             ("a second such stream", mp4(track, dict(track, index=3))),
             ("a count ' 3'", mp4(dict(track, nb_frames=" 3"))), ("a count '+3'", mp4(dict(track, nb_frames="+3"))),
             ("a count '1_0'", mp4(dict(track, nb_frames="1_0"), marks=[dict(chapters[0], id=i) for i in range(10)])),
             ("the tag TEXT", mp4(dict(track, codec_tag_string="TEXT")))]
    t.eq("a data stream is the file's chapter track, and on the lists, only where all of these hold in the probe: "
         "the MP4 family, codec bin_data, tag text, the file has chapters, its sample count is their number, and "
         "it is the file's only such stream; a probe without the tag or the count leaves it off",
         [(label, rec.off_list(p)) for label, p in cases],
         [("an MP4's chapter track, every condition met", []),
          ("in Matroska", ["stream:data:bin_data"]), ("a codec other than bin_data", ["stream:data:text"]), ("a tag other than text", ["stream:data:bin_data"]),
          ("no tag", ["stream:data:bin_data"]), ("no chapters", ["stream:data:bin_data"]),
          ("no chapters, and a count of none", ["stream:data:bin_data"]),
          ("a count other than the chapters'", ["stream:data:bin_data"]), ("no count", ["stream:data:bin_data"]),
          ("a second such stream", ["stream:data:bin_data", "stream:data:bin_data"]),
          ("a count ' 3'", ["stream:data:bin_data"]), ("a count '+3'", ["stream:data:bin_data"]),
          ("a count '1_0'", ["stream:data:bin_data"]), ("the tag TEXT", ["stream:data:bin_data"])])
    written = rec.probed(mp4(track))
    t.eq("the record of a file with its chapter track keeps no offList entry for it; one written before, which "
         "keeps no offList, can't tell the track and is kept",
         (written["offList"], rec.record_off_list({k: v for k, v in written.items() if k != "offList"})),
         ([], ["stream:data:bin_data"]))

    full = {"ok": True, "complete": True, "why": None, "sampleDone": "progressive", "sampleFound": "progressive",
            "frames": 1000, "packets": 1002, "leading": 2}
    through = [full, dict(full, frames=999), {k: v for k, v in full.items() if k != "leading"},
               {k: v for k, v in full.items() if k != "packets"}, dict(full, leading=-1), dict(full, leading=2.0),
               dict(full, complete=False), dict(full, ok=False), dict(full, leading=0), None,
               {k: v for k, v in dict(full, frames=1002).items() if k != "leading"}, dict(full, frames=1001),
               dict(full, frames=1002), dict(full, frames=1003), dict(full, frames=0, packets=0, leading=0),
               dict(full, frames=984, packets=1000, leading=16), dict(full, frames=983, packets=1000, leading=17)]
    t.eq("a scan's read-through of the whole title is complete by the plan's one range for a read of a whole picture: "
         "every packet decoded, but at most the stream's own leading pictures - packets - leading <= frames <= packets, "
         "at most 16 leading - and says ok and complete: with some or all of the leading pictures too, it is; one frame "
         "short, one too many, no frame, no leading (a scan from before the rule) - though its frames are every packet -, "
         "no packets, a leading below 0, above 16 or no whole number, or not ok or complete, is not",
         [rec.read_through(v) for v in through], [True, False, False, False, False, False, False, False, False, False,
                                                  False, True, True, False, False, True, False])
    scan = {"found": "progressive", "done": "progressive", "verified": full}
    t.eq("so a scan lets its title's originals go the ordinary way only where it found exactly progressive, did "
         "progressive or none, and read the whole title through to its last packet",
         [rec.scan_holds({"scan": x}) is None for x in (scan, dict(scan, done="none"), dict(scan, done="fields-kept"),
                                                        dict(scan, verified=through[1]), dict(scan, verified=through[2]),
                                                        dict(scan, found="Progressive"), {"found": "progressive"})],
         [True, True, False, False, False, False, False])
    t.eq("a manifest's read-through keeps its leading pictures and its packets",
         {k: rec.scan_block(dict(scan, judgedBy="pictures"))["verified"].get(k) for k in ("leading", "packets")},
         {"leading": 2, "packets": 1002})
    # a record's essence is no proof of itself: where it says it knows it has no captions, its picture must bear it out
    # a picture of 1000 s from 0 at 25 frames a second, as its kept probe gives it
    probe = {"format": {"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"},
             "streams": [{"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive",
                          "disposition": {}, "start_time": "0.000000", "avg_frame_rate": "25/1"}]}
    six = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
           for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(rec.plan_of(probe, 1000000)))]
    claims = lambda streams: {"file": ORIGINAL, "streams": streams, "offList": [], "container": {"durationMs": 1000000},
                              "essence": {"closedCaptions": False, "closedCaptionsKnown": True, "interlaced": False}}
    picture = lambda **more: dict({"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive",
                                   "dispositions": {}, "captionWindows": six, "captionSpan": {"start": 0.0, "end": 1000.0},
                                   "captionGop": 1.0, **WINDOWS_OF}, **more)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    clean = clean_scan(1000.0)
    scanned = lambda **more: picture(**dict({"captionSignature": False, "captionScan": clean}, **more))
    of_codec = lambda codec: dict(probe, streams=[dict(probe["streams"][0], codec_name=codec)])
    held = [[m.gate_holds([r], (), [p]).get("closedCaptions") for r, p in (
        (claims([scanned()]), probe), (claims([scanned(captionWindows=six[:1])]), probe),
        (claims([scanned(captionWindows=[dict(w, captions=w["at"] == 0.5) for w in six])]), probe),
        (claims([picture(captionSignature=True)]), probe),
        (claims([scanned(codec="hevc", captionScan=clean_scan(1000.0, "hevc"))]), of_codec("hevc")),
        (dict(claims([scanned()]), streams={"0": scanned()}), probe),
        (claims([scanned(captionSpan={"start": 0.0, "end": 990.0})]), probe), (claims([scanned()]), None),
        (claims([scanned()]), dict(probe, streams=[{k: v for k, v in probe["streams"][0].items() if k != "avg_frame_rate"}])))]
            for m in readers]
    bare = "its essence says it knows its closed captions, which its record's streams don't bear out"
    carries, unreadable = "its record's picture carries closed captions", "its record's scan of its picture's packets can't be read"
    t.eq("the gate holds the captions of a record whose essence says it knows it has none where its picture doesn't "
         "bear that out by the plan over the span its probe gives - one window at its start, a span that is not the "
         "probe's, no probe, a probe without a frame rate -, or carries them - a window that shows them, a signature "
         "found -, and of one whose streams are no list; never of one whose six windows and whose packets, read "
         "whole, bear it out, H.264 or HEVC; the same in all three copies",
         held, [[None, bare, carries, carries, None, "its record's streams can't be read", bare, bare, bare]] * len(readers))
    ended = {"form": 5, "codec": "h264", "complete": False, "captions": True}
    weaker = [("windows alone, a record of logic before 12", picture(), probe, bare),
              ("a whole read alone", picture(captionWindows=[{"at": 0, "start": 0.0, "end": 1000.0, "frames": 25000,
                                                              "captions": False, "whole": True, "packets": 25000,
                                                              "leading": 0}]), probe, bare),
              ("an old HEVC record: its signature said not there", picture(codec="hevc", captionSignature=False),
               of_codec("hevc"), bare),
              ("a scan cut short", scanned(captionScan=dict(clean, complete=False)), probe, bare),
              ("a scan cut short that keeps no counts", scanned(captionScan=dict(ended, captions=False)), probe, bare),
              ("a scan of too few packets", scanned(captionScan=dict(clean, packets=24986)), probe, bare),
              ("a scan that ends before the picture", scanned(captionScan=clean_scan(999.4, packets=25000)), probe, bare),
              ("a scan that starts after it", scanned(captionScan=clean_scan(1000.0, start=0.6, packets=25000)), probe, bare),
              ("a scan of another form", scanned(captionScan=dict(clean, form=6)), probe, bare),
              ("a scan of another codec", scanned(captionScan=clean_scan(1000.0, "hevc")), probe, bare),
              ("a codec the plan knows no signature of", scanned(codec="vp9", captionScan=clean_scan(1000.0, "vp9")),
               of_codec("vp9"), bare),
              ("a scan that found captions no window shows", scanned(captionScan=ended, captionSignature=True), probe, carries),
              ("a scan that found captions, its signature said not there", scanned(captionScan=ended), probe, carries),
              ("a scan of a file of another size", scanned(captionScan=dict(clean, sizeBytes=clean["sizeBytes"] + 1)), probe, bare),
              ("a scan of a file of another qh1", scanned(captionScan=dict(clean, qh1="sha256:" + "5b" * 32)), probe, bare),
              ("a scan that names no size", scanned(captionScan={k: v for k, v in clean.items() if k != "sizeBytes"}), probe, unreadable),
              ("a scan that names no qh1", scanned(captionScan={k: v for k, v in clean.items() if k != "qh1"}), probe, unreadable),
              ("a scan whose qh1 is none", scanned(captionScan=dict(clean, qh1="5a" * 32)), probe, unreadable),
              ("a scan that says more than a scan does", scanned(captionScan=dict(clean, partial=True)), probe, unreadable),
              ("a scan with no codec", scanned(captionScan={k: v for k, v in clean.items() if k != "codec"}), probe, unreadable),
              ("a scan that is null", scanned(captionScan=None), probe, unreadable),
              ("a complete scan of no span", scanned(captionScan=dict(clean, span=None)), probe, unreadable),
              ("a signature that is no boolean", scanned(captionSignature="false"), probe,
               "its record's captionSignature of its picture is no boolean")]
    t.eq("windows are samples: of a record whose essence says it knows it has no captions, the gate keeps the "
         "original wherever the scan of every packet is missing, was cut short, does not cover the picture, is of "
         "another form or codec, or can't be read, however its windows look; the same in all three copies",
         [[(n, m.gate_holds([claims([p])], (), [of]).get("closedCaptions")) for n, p, of, _ in weaker] for m in readers],
         [[(n, why) for n, _, _, why in weaker]] * len(readers))
    whose = [ORIGINAL, None, {}, {"sizeBytes": ORIGINAL["sizeBytes"]}, {"fixity": ORIGINAL["fixity"]},
             dict(ORIGINAL, sizeBytes=str(ORIGINAL["sizeBytes"])), dict(ORIGINAL, fixity={"qh1": None}), dict(ORIGINAL, fixity="x")]
    t.eq("no scan speaks for a file its record gives no size or no qh1 of: only one of the very file the record "
         "describes lets the original go; the same in all three copies",
         [[m.gate_holds([dict(claims([scanned()]), file=f)], (), [probe]).get("closedCaptions") is None for f in whose]
          for m in readers], [[True] + [False] * 7] * len(readers))
    # what the container says of its pictures, against the packets a scan read
    counted = lambda **more: dict(probe, streams=[dict(probe["streams"][0], **more)])
    told = [("no count", counted(), None), ("as many", counted(nb_frames="25000"), None),
            ("fewer", counted(nb_frames="24000"), None), ("one more", counted(nb_frames="25001"), bare),
            ("one more, by a tag", counted(tags={"NUMBER_OF_FRAMES-eng": "25001"}), bare),
            ("one more, by a tag in lower case beside a count that fits",
             counted(nb_frames="25000", tags={"number_of_frames": "25001"}), bare),
            ("a count that can't be read", counted(nb_frames="N/A"), bare), ("one of no text", counted(nb_frames=[25000]), bare),
            ("one past 64 bits", counted(nb_frames=str(2 ** 63)), bare)]
    t.eq("where the container says how many pictures it holds, a scan of fewer packets than that did not read them all, "
         "though they cover the span: the original is kept, and so it is where a count can't be read; the same in all "
         "three copies",
         [[(n, m.gate_holds([claims([scanned()])], (), [p]).get("closedCaptions")) for n, p, _ in told] for m in readers],
         [[(n, why) for n, _, why in told]] * len(readers))
    # the deletion's own read stands for the scan its record lacks, of a version of one source alone
    of_read = lambda scan=None, **more: dict({"windows": six, "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF},
                                             **({} if scan is None else {"scan": scan}), **more)
    plan_ = rec.plan_of(probe, 1000000, ORIGINAL)
    old, new = claims([picture()]), claims([scanned()])
    goes = lambda m, sources, *reads: "closedCaptions" not in m.deletion_gate(
        [m.essence_as_read(s["essence"], list(reads), plan_) for s in sources], {},
        m.gate_holds(sources, (), [probe] * len(sources), list(reads)))
    t.eq("a deletion's read with a scan that tells none lets go of an original whose record knows its windows alone, "
         "and one of windows alone does not; nor does it where a second read has none, a scan was cut short, the "
         "record's own windows don't tell none, or the version has another source; nor does a clean read undo a scan "
         "that found captions; the same in all three copies",
         [[goes(m, [old], of_read(clean)), goes(m, [new], of_read(clean)), goes(m, [new]), goes(m, [old]),
           goes(m, [old], of_read()), goes(m, [new], of_read()),
           goes(m, [old], of_read(clean), of_read()), goes(m, [old], of_read(dict(clean, complete=False))),
           goes(m, [claims([picture(captionWindows=six[:1])])], of_read(clean)), goes(m, [old, old], of_read(clean)),
           goes(m, [claims([scanned(captionScan=ended)])], of_read(clean)), goes(m, [new], of_read(ended)),
           goes(m, [new], of_read({"complete": True}))] for m in readers],
         [[True, True, True, False, False, True] + [False] * 7] * len(readers))


def test_unclear_read(t):
    """A read that was made and does not say clearly that there are no closed captions takes "known" away, whatever
    the record and every other read say; and so does a scan its record keeps."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    probe = {"format": {"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"},
             "streams": [{"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive",
                          "disposition": {}, "start_time": "0.000000", "avg_frame_rate": "25/1"}]}
    plan, clean = rec.plan_of(probe, 1000000, ORIGINAL), clean_scan(1000.0)
    six = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
           for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))]
    record = lambda known, **more: {
        "file": ORIGINAL, "offList": [], "container": {"durationMs": 1000000},
        "streams": [dict({"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive", "dispositions": {},
                          "captionWindows": six, "captionSpan": {"start": 0.0, "end": 1000.0}, "captionGop": 1.0, **WINDOWS_OF},
                         **more)],
        "essence": {"closedCaptions": False, "interlaced": False, **({"closedCaptionsKnown": True} if known else {})}}
    knows, unasked = record(True, captionScan=clean, captionSignature=False), record(False)
    of = lambda **more: dict({"windows": six, "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF}, **more)
    ended = {"form": 5, "codec": "h264", "complete": False, "captions": False}
    unclear = {"cut short": ended, "of 100 s": clean_scan(100.0), "of too few packets": dict(clean, packets=24000),
               "as another codec": clean_scan(1000.0, "hevc"), "of another form": dict(clean, form=6),
               "without the file's sha256": {k: v for k, v in clean.items() if k != "sha256"},
               "that never looked for HDR10+": {k: v for k, v in clean.items() if k != "hdr10plus"},
               "of another file": dict(clean, qh1="sha256:" + "5b" * 32), "that can't be read": {"complete": True},
               "that doesn't say where it ends": clean_scan(1000.0, endsAt=None), "that ends before its file": dict(clean, endsAt=clean["sizeBytes"] - 1),
               "whose first frame is a text": dict(clean, firstFrame="bt709"), "whose first frame is none": dict(clean, firstFrame=None), "is of three words": dict(clean, firstFrame={k: None for k in ("primaries", "transfer", "matrix")}),
               "says more": dict(clean, firstFrame=dict(NO_WORD, range="tv")), "names its transfer by a number": dict(clean, firstFrame=dict(NO_WORD, transfer=16)), "its side data as a text": dict(clean, firstFrame=dict(NO_WORD, sideData="Stereo 3D")),
               "an entry of it by a number": dict(clean, firstFrame=dict(NO_WORD, sideData=[1])), "that says its chapters as a text": dict(clean, chapters="0"), "that says none of them": dict(clean, chapters=None),
               "that ends past it": dict(clean, endsAt=clean["sizeBytes"] + 1), "that says it as a text": dict(clean, endsAt=str(clean["sizeBytes"])),
               "that is null": None}
    keeps = lambda m, r, *reads: "closedCaptions" in m.deletion_gate(
        [m.essence_as_read(r["essence"], list(reads), plan)], {}, m.gate_holds([r], [proven()], [probe], list(reads)))
    t.eq("an original whose record knows by its windows and its scan that it has no closed captions goes, with no read of "
         "its deletion, with a clean one, and with one of windows alone that tell none; the same in all three copies",
         [[keeps(m, knows), keeps(m, knows, of(scan=clean)), keeps(m, knows, of())] for m in readers],
         [[False] * 3] * len(readers))
    t.eq("it is kept where the deletion's own scan did not say so clearly, alone, beside a clean read, before it or after "
         "it; the same in all three copies",
         [{n: (keeps(m, knows, of(scan=s)), keeps(m, knows, of(scan=clean), of(scan=s)), keeps(m, knows, of(scan=s), of(scan=clean)))
           for n, s in unclear.items()} for m in readers], [dict.fromkeys(unclear, (True,) * 3)] * len(readers))
    said = lambda *reads: rec.essence_as_read(knows["essence"], list(reads), plan).get("closedCaptionsKnown")
    t.eq("and the essence such a read leaves knows nothing, by itself: that is what a reader of the essences alone goes by",
         [said(of(scan=clean)), said(of()), *(said(of(scan=clean), of(scan=s)) for s in unclear.values()),
          said(of(windows=six[:5])), said(of(windows=[dict(six[0], frames=0, end=0.0), *six[1:]], scan=clean)), said({}), said(None, of())],
         [True, True] + [None] * (len(unclear) + 4))
    t.eq("a scan the record itself keeps that did not end clearly holds its original too, though a deletion's read is clean "
         "and its essence claims nothing; one whose record was never scanned goes by that read; the same in all three copies",
         [[keeps(m, unasked, of(scan=clean)), *(keeps(m, record(False, captionScan=s), of(scan=clean)) for s in unclear.values())]
          for m in readers], [[False] + [True] * len(unclear)] * len(readers))
    # so a writer keeps none that was cut short, and one of an older form counts as none
    source = lambda scan: rec.source_record(
        "00000000-0000-4000-8000-000000000000", "a.mkv", ORIGINAL["sizeBytes"], taken_at="2026-12-23T00:00:00Z",
        taken_by="test", library_path="a/a.mkv", qh1=ORIGINAL["fixity"]["qh1"], probe=probe, captions={0: of()},
        signature={0: scan} if scan is not None else None)[0]
    kept = {n: source(s) for n, s in (("none", None), ("cut short", ended), ("cut short, with its counts",
                                                                              clean_scan(1000.0, complete=False)),
                                      ("found", dict(ended, captions=True)), ("clean", clean))}
    t.eq("a source record keeps a scan that was complete or that found captions, and is without one that was cut short and "
         "found none as if it had not been made: a later clean read lets its original go",
         ({n: (r["streams"][0].get("captionScan"), r["streams"][0].get("captionSignature")) for n, r in kept.items()},
          kept["cut short"] == kept["none"] == kept["cut short, with its counts"],
          [keeps(m, kept["cut short"], of(scan=clean)) for m in readers], [keeps(m, kept["cut short"], of()) for m in readers]),
         ({"none": (None, None), "cut short": (None, None), "cut short, with its counts": (None, None),
           "found": (dict(ended, captions=True), True), "clean": (clean, False)}, True,
          [False] * len(readers), [True] * len(readers)))
    # the plan's form is 5: scans of form 1, as those before it, without HDR10+ and the file's sha256, of form 2, which looked into
    # no attachments, of form 4, which said nothing of the starts, and of form 6
    first = {k: v for k, v in dict(clean, form=1).items() if k not in ("hdr10plus", "sha256")}
    older = record(True, captionScan=first, captionSignature=False)
    second = [[keeps(m, record(True, captionScan=dict(clean, form=2)), of(scan=clean)), keeps(m, record(True, captionScan=dict(clean, form=2))),
               keeps(m, unasked, of(scan=dict(clean, form=2)))] for m in readers]
    t.eq("so does one of form 2, though it can say where what it read ends", second, [[False, True, True]] * len(readers))
    fourth = {k: v for k, v in dict(clean, form=4).items() if k not in ("starts", "subtitles")}
    t.eq("and one of form 4, with the lines it counted or without: it says nothing of the starts, so a new scan is made",
         [[(m.scan_outdated(x), keeps(m, record(True, captionScan=x), of(scan=clean)), keeps(m, record(True, captionScan=x)), keeps(m, unasked, of(scan=x)))
           for x in (fourth, dict(fourth, subtitles=[]))] for m in readers], [[(True, False, True, True)] * 2] * len(readers))
    part = {"starts": {k: v for k, v in clean.items() if k != "starts"}, "subtitles": {k: v for k, v in clean.items() if k != "subtitles"}}
    t.eq("a complete scan of form 5 says both, of a file without a subtitle too; one that leaves one out can't be read, and holds the original. One that ended early needs neither",
         [([(m.scan_of(x), keeps(m, unasked, of(scan=x)), keeps(m, record(False, captionScan=x), of(scan=clean))) for x in part.values()], m.scan_of(ended)) for m in readers],
         [([(None, True, True)] * 2, ended)] * len(readers))
    got = [[keeps(m, older, of(scan=clean)), keeps(m, record(False, captionScan=dict(ended, form=1)), of(scan=clean)),
            keeps(m, unasked, of(scan=clean), of(scan=first)),
            keeps(m, older), keeps(m, unasked, of(scan=first)),
            keeps(m, record(False, captionScan=dict(clean, form=6)), of(scan=clean)),
            keeps(m, record(False, captionScan=dict(ended, form=1, captions=True)), of(scan=clean)),
            keeps(m, record(False, captionScan=dict(clean, packets=None)), of(scan=clean))] for m in readers]
    t.eq("a scan of an older form that found none counts as no scan: in a record it does not hold the original against a "
         "clean read of today's form, and by itself, in a record or a read, it lets none go; one of a newer form, one that found "
         "captions and one that can't be read hold it as ever; the same in all three copies",
         got, [[False, False, True, True, True, True, True, True]] * len(readers))


def test_windows_of_the_file(t):
    """Windows count for the file they name: the record's or a read's, of its size and its qh1, both the record's file's.
    A scan of the very file beside them proves nothing of the windows."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    probe = {"format": {"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"},
             "streams": [{"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive",
                          "disposition": {}, "start_time": "0.000000", "avg_frame_rate": "25/1"}]}
    plan, clean = rec.plan_of(probe, 1000000, ORIGINAL), clean_scan(1000.0)
    six = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
           for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))]
    span = {"start": 0.0, "end": 1000.0}
    windows = {"captionWindows": six, "captionSpan": span, "captionGop": 1.0}
    record = lambda known=True, **more: {
        "file": ORIGINAL, "offList": [], "container": {"durationMs": 1000000},
        "streams": [dict({"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive", "dispositions": {}},
                         **more)],
        "essence": {"closedCaptions": False, "interlaced": False, **({"closedCaptionsKnown": True} if known else {})}}
    read = lambda **more: dict({"windows": six, "span": span, "gop": 1.0, "scan": clean}, **more)
    lost = lambda m, r, *reads: [k for k in m.deletion_gate(
        [m.essence_as_read(r["essence"], list(reads), plan)], {}, m.gate_holds([r], [proven()], [probe], list(reads)))
        if k in ("closedCaptions", "interlaced")]
    another = "sha256:" + "5b" * 32
    files = {"its own": READ_OF, "none": {}, "of another size": dict(READ_OF, sizeBytes=READ_OF["sizeBytes"] + 1),
             "of another qh1": dict(READ_OF, qh1=another), "its size alone": {"sizeBytes": READ_OF["sizeBytes"]},
             "its qh1 alone": {"qh1": READ_OF["qh1"]}, "its size as a text": dict(READ_OF, sizeBytes=str(READ_OF["sizeBytes"])),
             "nulls": {"sizeBytes": None, "qh1": None}}
    of_picture = lambda file: {{"sizeBytes": "captionSizeBytes", "qh1": "captionQh1"}[k]: v for k, v in file.items()}
    captions, both = ["closedCaptions"], ["closedCaptions", "interlaced"]
    t.eq("windows beside a clean scan of the very file let an original go only where they name that file, by its size and "
         "its qh1: a record's that name none keep its captions, a record's that name another, or by half, keep both of the "
         "gate's own keys, and so does a clean read of its deletion not undo them; a read's that name none, or another, "
         "keep the captions; the same in all three copies",
         [{n: (lost(m, record(**windows, captionScan=clean, **of_picture(f))),
               lost(m, record(False, **windows, **of_picture(f)), read(**READ_OF)), lost(m, record(False), read(**f)))
           for n, f in files.items()} for m in readers],
         [{"its own": ([], [], []), "none": (captions, [], captions),
           **dict.fromkeys(list(files)[2:], (both, both, captions))}] * len(readers))
    t.eq("a record of windows alone that name no file, as every one before is, goes by a read that names it and scans it",
         [[lost(m, record(**windows)), lost(m, record(**windows), read(**READ_OF)), lost(m, record(**windows), read())]
          for m in readers], [[captions, [], captions]] * len(readers))
    other_file = dict(record(**windows, captionScan=clean, **WINDOWS_OF), file=dict(ORIGINAL, fixity={"qh1": None}))
    t.eq("and none speak for a record that gives no qh1 of its file", [lost(m, other_file) for m in readers],
         [both] * len(readers))
    bare = [{k: v for k, v in w.items() if k != "interlacedFrames"} for w in six]
    whole = {"at": 0, "start": 0.0, "end": 1000.0, "frames": 25000, "captions": False, "whole": True, "packets": 25000,
             "leading": 0}
    counts = {"in every window": six, "in none": bare, "in all but the last": six[:-1] + bare[-1:],
              "in all but the first": bare[:1] + six[1:], "in a whole read": [dict(whole, interlacedFrames=0)],
              "not in a whole read": [whole]}
    named = dict(windows, **WINDOWS_OF, captionScan=clean)
    t.eq("windows let an original go only where each of them counts its interlaced frames, a whole read too: one that "
         "leaves the count out does not say that its frames are whole, in the record or in the read of its deletion; "
         "the same in all three copies",
         [{n: (lost(m, record(**dict(named, captionWindows=w))), lost(m, record(False), read(windows=w, **READ_OF)))
           for n, w in counts.items()} for m in readers],
         [{n: ([], []) if n in ("in every window", "in a whole read") else (captions, captions) for n in counts}] * len(readers))


def test_frames_of_the_file(t):
    """An original goes only where a package of its title carries the scan of a read-through of that very file, every
    frame of it, that found it progressive: fields between two windows are seen by nothing else."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    film = {"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive", "disposition": {},
            "start_time": "0.000000", "avg_frame_rate": "25/1"}
    probe = lambda **more: {"format": {"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"},
                            "streams": [dict(film, **more)]}
    record = lambda file=ORIGINAL: {
        "file": file, "offList": [], "container": {"durationMs": 1000000},
        "streams": [{"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive", "dispositions": {}}],
        "essence": {"closedCaptions": False, "interlaced": False}}
    without = lambda *keys: {"scan": dict(proven()["scan"], verified={
        k: v for k, v in proven()["scan"]["verified"].items() if k not in keys})}
    another = "sha256:" + "5b" * 32
    goes = {"a read-through of every frame of it": [proven()], "beside a package without a scan": [{}, proven()],
            "two leading pictures": [proven(packets=25002, frames=25000, leading=2)],
            "16 of them": [proven(frames=24984, leading=16)], "whole frames as found": [proven(more={"done": "progressive"})],
            "two leading pictures the decoder gave out": [proven(packets=25002, frames=25002, leading=2)],
            "packets that cover the picture within the tolerance": [proven(packets=24987)],
            "beside one of another file": [proven(sizeBytes=1), proven()]}
    kept = {"no package": [], "a package without a scan": [{"essence": {}}], "a scan that is null": [{"scan": None}],
            "no read-through": [{"scan": {"found": "progressive", "done": "none"}}],
            "a sample alone": [{"scan": {"found": "progressive", "done": "none", "verified": None,
                                         "idet": {"tff": 0, "bff": 0, "progressive": 1000}}}],
            "no file named": [without("sizeBytes", "qh1")], "its size alone": [without("qh1")], "its qh1 alone": [without("sizeBytes")],
            "of another size": [proven(sizeBytes=ORIGINAL["sizeBytes"] + 1)], "of another qh1": [proven(qh1=another)],
            "a size as a text": [proven(sizeBytes=str(ORIGINAL["sizeBytes"]))],
            "chunks in fields not said": [without("chunksInFields")], "null of them": [proven(chunksInFields=None)],
            "false of them": [proven(chunksInFields=False)], "one of them": [proven(chunksInFields=1)],
            "one packet too few for the picture": [proven(packets=24986)], "a picture not decoded": [proven(frames=24999)],
            "17 leading pictures": [proven(packets=25017, frames=25000, leading=17)], "cut short": [proven(complete=False)],
            "not borne out": [proven(ok=False)], "deinterlaced": [proven(more={"done": "deinterlaced-frame"})],
            "a film made whole": [proven(more={"done": "inverse-telecine"})], "marked in fields": [proven(more={"fieldOrder": "tt"})],
            "found otherwise": [proven(more={"found": "mixed"})], "no field order given": [proven(more={"fieldOrder": None})],
            "beside one that found fields": [proven(), proven(more={"found": "fields"})],
            "two halves of a proof": [without("qh1"), without("sizeBytes")]}
    holds = lambda m, packages, p=probe(), sources=(record(),), probes=None: "interlaced" in m.gate_holds(
        list(sources), packages, probes or [p] * len(sources))
    t.eq("fields let an original go where a package of the title carries the scan of a read-through of that very file "
         "that found it progressive to its last packet; the same in all three copies",
         [{n: holds(m, x) for n, x in goes.items()} for m in readers], [dict.fromkeys(goes, False)] * len(readers))
    t.eq("and keep it where none does: no scan, a sample alone, a file it doesn't name or another's, fewer packets than "
         "the picture has, chunks in fields it counted or doesn't say, or a source made over; the same in all three copies",
         [{n: holds(m, x) for n, x in kept.items()} for m in readers], [dict.fromkeys(kept, True)] * len(readers))
    counts = {"25000": False, "25001": True, "N/A": True}
    t.eq("a read-through of fewer packets than the container says it holds pictures did not read them all, and one of a "
         "count that can't be read can't be held to it; nor is there a proof for an original without a plan, or whose "
         "record gives no qh1; the same in all three copies",
         [({n: holds(m, [proven()], probe(nb_frames=n)) for n in counts}, holds(m, [proven()], probe(avg_frame_rate="N/A")),
           holds(m, [proven()], sources=[record(dict(ORIGINAL, fixity={}))])) for m in readers],
         [(counts, True, True)] * len(readers))
    second = dict(ORIGINAL, sizeBytes=5 << 30, fixity={"qh1": another})
    t.eq("each source of a version needs its own: one of two proven keeps both, and both proven, by two packages, go; "
         "the same in all three copies",
         [[holds(m, packages, sources=[record(), record(second)]) for packages in (
             [proven()], [proven(second)], [proven(), proven(second)])] for m in readers], [[True, True, False]] * len(readers))
    kept_of = lambda **more: {k: v for k, v in rec.scan_block(proven(**more)["scan"])["verified"].items() if k in ("sizeBytes", "qh1")}
    t.eq("a package's record keeps the size and the qh1 its manifest's read-through names, and leaves out what is none",
         [kept_of(), kept_of(qh1=None), kept_of(qh1="5b" * 32), kept_of(sizeBytes="1"), kept_of(sizeBytes=-1, qh1=["x"])],
         [READ_OF, {"sizeBytes": READ_OF["sizeBytes"]}, {"sizeBytes": READ_OF["sizeBytes"]}, {"qh1": READ_OF["qh1"]}, {}])


def test_values_of_a_read_through(t):
    """Every value of a scan has one meaning and one limit, written in package.schema.json: the proof needs each of them,
    one missing is no proof, and one that says otherwise keeps the title whatever another package proves."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    film = {"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive", "disposition": {},
            "start_time": "0.000000", "avg_frame_rate": "25/1"}
    probe = lambda **more: {"format": {"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"},
                            "streams": [dict(film, **more)]}
    record = {"file": ORIGINAL, "offList": [], "container": {"durationMs": 1000000},
              "streams": [{"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive", "dispositions": {}}],
              "essence": {"closedCaptions": False, "interlaced": False}}
    holds = lambda m, packages, p=probe(), r=record: "interlaced" in m.gate_holds([r], packages, [p])
    second = dict(record, streams=[dict(record["streams"][0], index=2, codec="hevc")])
    whole = proven()["scan"]
    of_idet = lambda windows=(), **more: proven(more={"idet": dict(whole["idet"], windows=dict(whole["idet"]["windows"], **dict(windows)), **more)})
    said = lambda **more: proven(more=more)
    # what still is a proof: each value at its limit, and those that say nothing of whole frames left out or as they come
    goes = {"as the transcoder says whole frames": proven(), "marked as whole": said(done="progressive", filter="setfield=prog"),
            "no misreading at all": proven(combedOut=0, combedOutRun=0, repeats=0, more={
                "idet": dict(whole["idet"], tff=0, progressive=950, repeatedBottom=0)}),
            "45 of 22500 judged frames comb": proven(combedOut=45), "a stretch of 49 frames not judged": proven(blindRun=49),
            "125 of 25000 fields again": proven(repeats=125), "half of the frames judged": proven(determined=12500, combedOut=25),
            "every frame judged": proven(determined=25000), "a sample's window edges": of_idet(tff=13, progressive=937),
            "a sample's repeats at them": of_idet(repeatedTop=11), "no cadence blocks said": {"scan": dict(whole, verified={
                k: v for k, v in whole["verified"].items() if k != "offCadence"})},
            "no blocks of the sample said": {"scan": dict(whole, idet={k: v for k, v in whole["idet"].items() if k not in (
                "matchedDetermined", "matchedRun", "cadenceBlocks", "otherBlocks", "blindBlocks")})},
            "45 combed after the field matching": of_idet(matchedCombed=45), "a cadence block for a repeat": of_idet(cadenceBlocks=1),
            "one whole window": of_idet({"whole": 1}),
            "a third of a second longer than the original": proven(packets=25013), "a third shorter": proven(packets=24987),
            "the rate as another ratio of it": said(frameRate="25000/1000")}
    # what speaks against whole frames, in the scan's own words: no other package's proof lets the title go beside it
    against = {
        "a chunk in fields": proven(chunksInFields=1), "one the other way": proven(otherOrder=1), "one a matching left combed": proven(matchedUnsure=1),
        "a frame combed in a run": proven(seen=1), "every frame combed in runs": proven(seen=24990),
        "50 frames nobody judged": proven(blindRun=50), "2600 of them": proven(blindRun=2600), "every frame": proven(blindRun=25000),
        "46 of 22500 judged frames comb": proven(combedOut=46), "three of a thousand judged": proven(packets=25000, determined=1000, combedOut=3),
        "two combed in a row": proven(combedOutRun=2), "combed frames without a run": proven(combedOutRun=0),
        "a run without combed frames": proven(combedOut=0), "126 of 25000 fields again": proven(repeats=126),
        "more cadence blocks than there are": proven(offCadence=5001), "a frame dropped that was no copy": proven(droppedDistinct=1),
        "a cycle that dropped one": proven(uncertainCycles=1), "under half of the frames judged": proven(determined=12499, combedOut=1),
        "more judged than there are": proven(determined=25001), "a frame the decoder marks as interlaced": proven(interlacedFrames=1),
        "a sample that found fields": proven(sampleFound="fields"), "one that found nothing sure": proven(sampleFound="unknown"),
        "another thing to be done": proven(sampleDone="progressive"), "a reason why not": proven(why="the output is combed"),
        "an empty one": proven(why=""), "a guess by the mark": said(judgedBy="mark"), "nothing read": said(judgedBy="failed"),
        "marked in fields": said(fieldOrder="tt"), "a mark no one knows": said(fieldOrder="unknown"), "an order taken": said(order="tff"),
        "an order named": said(orderBy="mark"), "an order seen": said(orderSeen=True), "deinterlaced after all": said(filter="bwdif=mode=send_frame:parity=tff:deint=all"),
        "field-matched after all": said(filter="fieldmatch,decimate"), "a filter beside the mark": said(filter="setfield=prog,yadif"),
        "480 combed of 1000 sampled": of_idet(tff=480, progressive=470), "one more than the edges": of_idet(tff=14, progressive=936),
        "repeats in the sample": of_idet(repeatedTop=12), "a window of film": of_idet({"film": 1}), "one of video": of_idet({"video": 1}),
        "46 combed after the field matching": of_idet(matchedCombed=46), "all of them": of_idet(matchedCombed=1000),
        "more cadence blocks than repeats": of_idet(cadenceBlocks=2), "a pulldown's, no field repeated": of_idet(
            cadenceBlocks=200, otherBlocks=0, repeatedBottom=0), "six windows": of_idet({"whole": 6}),
        "240 windows": of_idet({"whole": 240}), "a sample of 1001 frames": of_idet(frames=1001, progressive=950),
        "one not sure": of_idet({"unsure": 1}), "one of detail": of_idet({"detail": 1}), "no whole window": of_idet({"whole": 0}, tff=0, progressive=950),
        "a sample that does not add up": of_idet(progressive=940), "a sample of no frame": of_idet(
            frames=0, tff=0, progressive=0, undetermined=0, repeatedBottom=0)}
    # what can't be read says otherwise too, wherever a count or a word belongs
    counts = ("chunksInFields", "otherOrder", "matchedUnsure", "seen", "blindRun", "combedOut", "combedOutRun", "repeats",
              "offCadence", "droppedDistinct", "uncertainCycles", "determined", "interlacedFrames")
    odd = {**{f"{k} {v!r}": proven(**{k: v}) for k in counts for v in (None, False, "0", 0.0, -1, 1 << 63, [], {})},
           **{f"idet.{k} {v!r}": of_idet(**{k: v}) for k in rec.SCAN_COUNTS for v in (None, False, "0", 0.0, -1)},
           **{f"idet.windows.{k} {v!r}": of_idet({k: v}) for k in rec.SCAN_WINDOWS for v in (None, False, "0", 0.0, -1)},
           **{f"idet {v!r}": said(idet=v) for v in (False, 0, "x", [], [0])}, "idet.windows a list": of_idet() and proven(
               more={"idet": dict(whole["idet"], windows=[5])}),
           **{f"{k} {v!r}": said(**{k: v}) for k in ("judgedBy", "fieldOrder", "order", "orderBy", "filter") for v in (0, False, "", [], {})},
           **{f"orderSeen {v!r}": said(orderSeen=v) for v in (0, "false", "", [])},
           **{f"{k} {v!r}": proven(**{k: v}) for k in ("why", "sampleFound", "sampleDone") for v in (0, False, "", [])}}
    # what is not said, or said of another stream or another form, proves nothing and holds nothing
    drop = lambda doc, key: {k: v for k, v in doc.items() if k != key}
    unsaid = {**{f"no {k}": {"scan": dict(whole, verified=drop(whole["verified"], k))} for k in whole["verified"]
                 if k not in ("offCadence", "ok", "complete", "frames", "packets", "leading")},
              **{f"no {k}": {"scan": drop(whole, k)} for k in ("judgedBy", "fieldOrder", "order", "orderBy", "orderSeen", "frameRate", "filter", "idet")},
              **{f"{k} null": said(**{k: None}) for k in ("judgedBy", "fieldOrder", "orderSeen", "frameRate")},
              **{f"{k} null": proven(**{k: None}) for k in ("form", "streamIndex", "codec", "sampleFound", "sampleDone", "sizeBytes", "qh1")},
              **{f"no idet.{k}": said(idet=drop(dict(whole["idet"], tff=0, progressive=950), k)) for k in ("frames", "tff", "bff", "progressive", "undetermined",
                                                                              "repeatedTop", "repeatedBottom", "matchedCombed", "windows")},
              "packets too few": proven(packets=24986), "packets too many": proven(packets=25014), "twice as many": proven(packets=50000),
              **{f"no idet.windows.{k}": said(idet=dict(whole["idet"], windows=drop(whole["idet"]["windows"], k))) for k in rec.SCAN_WINDOWS},
              **{f"form {v!r}": proven(form=v) for v in (0, 2, "1", True, 1.0)},
              **{f"stream {v!r}": proven(streamIndex=v) for v in (1, "0", False, 0.0, -1)},
              **{f"codec {v!r}": proven(codec=v) for v in ("hevc", "H264", "", 0, ["h264"])},
              **{f"frame rate {v!r}": said(frameRate=v) for v in ("24000/1001", "50/1", "25", "25/0", "0/0", "", 25, "25003/1000")}}
    t.eq("a scan every value of which is what package.schema.json says a proof needs, at its limit too, lets the original "
         "go; a value that says nothing of whole frames - cadence blocks, a field matching not done - may be left out; the "
         "same in all three copies",
         [{n: holds(m, [x]) for n, x in goes.items()} for m in readers], [dict.fromkeys(goes, False)] * len(readers))
    for what, cases, beside in (
            ("a value that says otherwise - fields, frames nobody judged, frames dropped, another filter, a sample that "
             "found them - keeps the original, whatever ok and complete say and whatever another package proves", against, True),
            ("so does one that can't be read, each count and each word", odd, True),
            ("a value that is not given, a read of another stream, codec or form and a package of another frame rate "
             "prove nothing; the proof of another package stands beside them", unsaid, False)):
        t.eq(f"{what}; the same in all three copies",
             [[n for n, x in cases.items() if (holds(m, [x]), holds(m, [x, proven()]), holds(m, [proven(), x])) != (True, beside, beside)]
              for m in readers], [[]] * len(readers))
    # a long title may count more misread frames than its whole sample has: the sample has caps of its own
    frames, long = 345600, dict(record, container={"durationMs": 6912000})
    of_long = lambda of=(), windows=(), **more: proven(packets=frames, **dict({"combedOut": 480, "repeats": 1728}, **more), more={
        "frameRate": "50/1", "idet": dict(whole["idet"], windows=dict(whole["idet"]["windows"], **dict(windows)), **dict(of))})
    samples = {"two frames misread": ({}, False), "45 comb": (dict(tff=30, bff=15, progressive=905), False),
               "46 comb": (dict(tff=31, bff=15, progressive=904), True), "480 comb beside 490 whole": (dict(tff=480, progressive=490, undetermined=30), True),
               "300 comb": (dict(tff=300, progressive=650), True), "45 repeat a field": (dict(repeatedTop=23, repeatedBottom=22), False),
               "46 repeat one": (dict(repeatedTop=23, repeatedBottom=23), True),
               "a 3:2 pulldown": (dict(tff=400, progressive=550, repeatedTop=200, repeatedBottom=200, cadenceBlocks=200, otherBlocks=0), True),
               "a 3:2 pulldown, no frame of it combed": (dict(repeatedTop=200, repeatedBottom=200, cadenceBlocks=200, otherBlocks=0), True),
               "one field in every 12 frames repeated": (dict(repeatedTop=42, repeatedBottom=41), True),
               "fields a matching alone shows": (dict(matchedCombed=560), True)}
    long_probe = probe(avg_frame_rate="50/1", nb_frames=str(frames))
    long_probe["format"]["duration"] = "6912.0"
    t.eq(f"a title of {frames} frames, 480 of them misread and 1728 repeating a field, is held to its sample all the same: at "
         "most 45 frames of it comb, 45 comb after the field matching and 45 repeat a field; one of more keeps the title, "
         "another package's proof beside it; the same in all three copies",
         [{n: (holds(m, [of_long(of)], long_probe, long), holds(m, [of_long(of), of_long()], long_probe, long))
           for n, (of, _) in samples.items()} for m in readers], [{n: (want, want) for n, (_, want) in samples.items()}] * len(readers))
    t.eq("the proof is held to the original's own stream and rate, as its kept probe gives them: 24000/1001 is 23.976, "
         "and not 24; and a probe that gives its film no index has no proof; the same in all three copies",
         [[holds(m, [proven(packets=23977, streamIndex=2, codec="hevc", more={"frameRate": r})],
                 probe(index=2, codec_name="hevc", avg_frame_rate="24000/1001"), second) for r in ("24000/1001", "23976/1000", "24/1")]
          + [holds(m, [proven()], probe(index=v)) for v in (None, "0", -1)] for m in readers],
         [[False, False, True, True, True, True]] * len(readers))
    # an examination says 0 of nothing it did not count
    early = {"ok": False, "complete": False, "why": "the read ended early", "seen": 0, "blindRun": 0, "frames": 0}
    t.eq("a read-through that failed holds the original, its zeros with it; the same in all three copies",
         [holds(m, [{"scan": dict(whole, verified=early)}, proven()]) for m in readers], [True] * len(readers))
    # the package's record keeps them all, and says of a manifest that leaves a word out only what it said
    manifest = lambda scan: rec.scan_block(json.loads(json.dumps(scan)))
    lacks = {k: manifest(drop(whole, k)) for k in ("order", "orderBy", "filter", "frameRate", "judgedBy", "fieldOrder")}
    lacks["why"] = manifest(dict(whole, verified=drop(whole["verified"], "why")))
    t.eq("a package's record keeps every value its manifest gives of a proof as it is, and is one; where the manifest "
         "leaves out a word that would read as null - nothing done -, the record gives the read-through no form, and is none",
         (manifest(whole) == whole, holds(rec, [{"scan": manifest(whole)}]),
          {k: ("form" in x["verified"], holds(rec, [{"scan": x}])) for k, x in lacks.items()},
          [manifest(proven(codec=c)["scan"])["verified"].get("codec") for c in ("hevc", "", None, 1)]),
         (True, False, {k: (False, True) for k in lacks}, ["hevc", None, None, None]))
    # a value the manifest gives and the record can't keep is not one it never gave: the record answers as the scan does
    given = {**against, **odd, **{f"{k} {v!r}": {"scan": dict(whole, verified=dict(whole["verified"], **{k: v}))} for k in ("seen", "chunksInFields", "frames", "packets", "leading") for v in (
        "500", 500.0, "3", -1, None)}, "a filter in a list": said(filter=["bwdif"]), "orderSeen yes": said(orderSeen="yes"),
             "idet.tff '480'": of_idet(tff="480"), "idet null": said(idet=None), "a scan that is a text": {"scan": "progressive"},
             "one that says nothing": {"scan": {"kind": "x"}}, "an empty scan": {"scan": {}}, "a list": {"scan": [whole]}}
    t.eq("the record of a manifest's scan (scan_block) keeps the title beside another package's proof wherever the scan itself "
         "does: a count or a word it gives that can't be read makes the read-through's ok null; and of one that is no proof, "
         "neither is its record",
         ([n for n, x in given.items() if not holds(rec, [x, proven()]) or not holds(rec, [{"scan": rec.scan_block(x["scan"])}, proven()])],
          [n for n, x in unsaid.items() if holds(rec, [{"scan": rec.scan_block(x["scan"])}, proven()])
           or not holds(rec, [{"scan": rec.scan_block(x["scan"])}])],
          [rec.scan_block(proven(seen=v)["scan"])["verified"]["ok"] for v in ("500", 500.0, "3", -1, 0)]),
         ([], [], [None, None, None, None, True]))
    # what the schema says is what the gate takes: every value of the record, and every limit in its description
    with open(os.path.join(os.path.dirname(TOOLS), "library", "v2", "package.schema.json"), encoding="utf-8") as f:
        scan = json.load(f)["properties"]["scan"]["properties"]
    read, sample, limits = scan["verified"]["properties"], scan["idet"]["properties"], rec.FIELDS_PROOF
    needed = [k for k, v in {**scan, **read, **sample, **sample["windows"]["properties"]}.items() if k != "verified"
              and "The proof: " not in v["description"] and "No part of the proof" not in v["description"]]
    t.eq("package.schema.json says of every value of a scan what it means, and what the proof needs of it or that it is no "
         "part of it; and names each limit the gate takes",
         (sorted(set(needed) - set(sample)), sorted(set(read) - {"qh1", "sha256", "codec", *rec.VERIFIED_COUNTS, *rec.VERIFIED_WORDS, *rec.VERIFIED_FLAGS}),
          [k for k, text in {"form": f"The proof: {limits['form']}.", "blindRun": f"at most {limits['blindRun']}.",
                             "combedOut": f"at most {limits['combedFrames']}, or at most {limits['combedShare'] * 100:g} % of determined",
                             "combedOutRun": f"at most {limits['combedRun']},", "repeats": f"at most {limits['repeatShare'] * 100:g} % of frames",
                             "leading": f"at most {rec.CAPTION_PLAN['wholeLeadingMax']}.", "determined": "half of frames at least"}.items()
           if text not in read[k]["description"]], limits["determinedShare"],
          f"at most {limits['windowEdges']} frames a window" in scan["idet"]["description"]
          and all(f"at most {limits['windows'] * limits['windowCombed']}." in sample[k]["description"] for k in ("tff", "repeatedTop", "matchedCombed"))
          and f"1 to {limits['windows'] * limits['windowFrames']}." in sample["frames"]["description"]
          and f"1 to {limits['windows']}." in sample["windows"]["properties"]["whole"]["description"]
          and all("no proof." in {**read, **scan}[k]["description"] for k in ("streamIndex", "codec", "sizeBytes", "qh1", "frameRate", "packets")),
          all(f in scan["filter"]["description"] for f in rec.FIELDS_FILTERS), rec.RATE_SLACK == 1 / 10000),
         ([], [], [], 0.5, True, True, True))


def test_signature_beside_a_scan(t):
    """captionSignature says in one word what the scan beside it says: any word but false, beside a clean scan, says
    otherwise, and the captions are not known."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    plan = {"start": 0.0, "end": 1000.0, "told": False, "step": 0.04, "codec": "h264", "pictures": 0, "file": rec.file_recorded(ORIGINAL), "sha256": []}
    picture = {"index": 0, "type": "video", "codec": "h264", "dispositions": {}, "captionSpan": {"start": 0.0, "end": 1000.0},
               "captionWindows": [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
                                  for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))],
               "captionGop": 1.0, **WINDOWS_OF, "captionScan": clean_scan(1000.0)}
    t.eq("beside clean windows and a clean scan, no captionSignature or false knows there are no closed captions; null, "
         "0, a text and an empty one do not, though none of them says there are any; the same in all three copies",
         [[m.captions_known([picture], [], plan)] + [m.captions_known([dict(picture, captionSignature=v)], [], plan)
                                                     for v in (False, None, 0, "false", "")] for m in readers],
         [[True, True, False, False, False, False]] * len(readers))


def test_said_anywhere(t):
    """A field of any record of the title that says closed captions are there keeps the original, whatever the rest
    says: its windows, its scan and its deletion's read, all clean, among them."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    film = {"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive", "disposition": {},
            "start_time": "0.000000", "avg_frame_rate": "25/1"}
    sound = {"index": 1, "codec_type": "audio", "codec_name": "aac", "disposition": {}}
    probe = lambda more=(), of_sound=(): {
        "format": {"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"},
        "streams": [dict(film, **dict(more)), dict(sound, **dict(of_sound))]}
    plan, clean = rec.plan_of(probe(), 1000000, ORIGINAL), clean_scan(1000.0)
    six = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
           for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))]
    record = lambda more=(), *others, **essence: {
        "file": ORIGINAL, "offList": [], "container": {"durationMs": 1000000},
        "streams": [dict({"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive", "dispositions": {},
                          "captionWindows": six, "captionSpan": {"start": 0.0, "end": 1000.0}, "captionGop": 1.0,
                          **WINDOWS_OF, "captionSignature": False, "captionScan": clean}, **dict(more)), *others],
        "essence": dict({"closedCaptions": False, "closedCaptionsKnown": True, "interlaced": False}, **essence)}
    package = lambda of_picture=(), **essence: {"essence": dict({"closedCaptions": False}, **essence),
                                                "renditions": {"video": [{"codec": "hevc"}, dict({"codec": "hevc"}, **dict(of_picture))]}}
    cover = {"index": 1, "type": "video", "codec": "mjpeg", "dispositions": {"attachedPic": True}}
    silent = {"nothing": (record(), probe(), []), "a package that says none": (record(), probe(), [package()]),
              "said to be none": (record({"closedCaptions": False}), probe({"closed_captions": 0}), [package({"closedCaptions": False})]),
              "a probe's none as a text": (record({"closedCaptions": None}), probe({"closed_captions": "0"}), []),
              "other side data": (record(), probe({"side_data_list": [{"side_data_type": "Mastering display metadata"}]}), [])}
    told = {"the record's picture": (record({"closedCaptions": True}), probe(), []),
            "as a number": (record({"closedCaptions": 1}), probe(), []),
            "its dispositions": (record({"dispositions": {"captions": True}}), probe(), []),
            "a second picture's signature": (record((), dict(cover, captionSignature=True)), probe(), []),
            "a second picture's window": (record((), dict(cover, captionWindows=[dict(six[0], captions=True)])), probe(), []),
            "another stream": (record((), {"index": 1, "type": "audio", "codec": "aac", "closedCaptions": True}), probe(), []),
            "the essence": (record(closedCaptions=True), probe(), []),
            "the probe's film": (record(), probe({"closed_captions": 1}), []),
            "the probe's film, as a text": (record(), probe({"closed_captions": "1"}), []),
            "the probe's film's disposition": (record(), probe({"disposition": {"captions": 1}}), []),
            "the probe's film's side data": (record(), probe({"side_data_list": [{"side_data_type": rec.CAPTION_SIDE_DATA}]}), []),
            "another stream of the probe": (record(), probe((), {"closed_captions": 1}), []),
            "a package's essence": (record(), probe(), [package(closedCaptions=True)]),
            "a package's rendition": (record(), probe(), [package({"closedCaptions": True})]),
            "a package's rendition's window": (record(), probe(), [package({"captionWindows": [dict(six[0], captions=True)]})])}
    read = {"windows": six, "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF, "scan": clean}
    keeps = lambda m, r, p, packages, *reads: [k for k in m.deletion_gate(
        [m.essence_as_read(r["essence"], list(reads), plan)], {}, m.gate_holds([r], [*packages, proven()], [p], list(reads)))
        if k in m.CARRIED_KEYS]
    t.eq("an original of clean windows and a clean scan goes where no field of its record, its probe or its title's "
         "packages says closed captions; the same in all three copies",
         [{n: (keeps(m, *x), keeps(m, *x, read)) for n, x in silent.items()} for m in readers],
         [dict.fromkeys(silent, ([], []))] * len(readers))
    t.eq("and is kept where any of them says so, a clean read of its deletion beside it or not; the same in all three copies",
         [{n: (keeps(m, *x), keeps(m, *x, read)) for n, x in told.items()} for m in readers],
         [dict.fromkeys(told, (["closedCaptions"],) * 2)] * len(readers))


def test_another_probe(t):
    """A probe kept beside a record that is of another file than it, by its size, its container or its own bytes, lets
    nothing go: the plan's span, the film and its field order are its word."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    probe = lambda **fmt: {
        "format": dict({"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"}, **fmt),
        "streams": [{"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive", "disposition": {},
                     "start_time": "0.000000", "avg_frame_rate": "25/1"}]}
    plan = rec.plan_of(probe(), 1000000, ORIGINAL)
    record = {"file": ORIGINAL, "offList": [], "container": {"durationMs": 1000000, "format": "matroska,webm"},
              "streams": [{"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive", "dispositions": {},
                           "captionWindows": [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
                                              for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))],
                           "captionSpan": {"start": 0.0, "end": 1000.0}, "captionGop": 1.0, **WINDOWS_OF, "captionSignature": False,
                           "captionScan": clean_scan(1000.0)}],
              "essence": {"closedCaptions": False, "closedCaptionsKnown": True, "interlaced": False}}
    size, both = ORIGINAL["sizeBytes"], ["closedCaptions", "interlaced"]
    cases = [("no size", probe(), []), ("the record's size", probe(size=str(size)), []), ("another", probe(size=str(size - 1)), both),
             ("one that can't be read", probe(size="N/A"), both), ("another container on the lists", probe(format_name="mpegts"), both)]
    t.eq("a probe whose size or container is not its record's is of another file, and keeps the original for both of the "
         "gate's own keys; the same in all three copies",
         [[(n, sorted(m.gate_holds([record], [proven()], [p]))) for n, p, _ in cases] for m in readers],
         [[(n, want) for n, _, want in cases]] * len(readers))
    with tempfile.TemporaryDirectory() as tmp:
        sid = str(uuid.uuid4())
        path = os.path.join(tmp, "sources", sid, "ffprobe.json")
        jwrite(path, probe())
        jwrite(os.path.join(tmp, "versions", str(uuid.uuid4()), "package.json"), proven())
        of = dict(record, sourceId=sid, probe={"sha256": "sha256:" + digest(path)})
        gates = [lambda m: m.title_gate(tmp, [of], os.path.join(tmp, "versions", "none"), [[]]),
                 lambda m: m.title_gate(tmp, None, [of], None, None)]
        said = lambda: [(sorted(k for k in gate(m) if k in both), m.plan_for(tmp, of) == plan, m.plan_for(tmp, of))
                        for m, gate in zip(readers[1:], gates)]
        before = said()
        jwrite(path, probe(tags={}))
        t.eq("and a probe whose bytes are not the ones its record names (probe.sha256) is no probe of it: the rebuild and "
             "the validator take no plan from it, and keep the original", (before, said()),
             ([([], True, plan)] * len(readers[1:]), [(both, False, None)] * len(readers[1:])))


def changed(doc, change):
    """A copy of the record doc that change made otherwise."""
    doc = copy.deepcopy(doc)
    change(doc)
    return doc


def test_essence_computed(t):
    """What an original and its package carry is computed from their records: a stated essence that is not what its own
    record says, a record that is not its probe's and a package that does not stand keep the original, and nobody may
    accept that."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    source, probe, package = whole_title(rec)
    t.eq("a package that carries everything of an original read whole lets it go: the gate names nothing; the same in all "
         "three copies", [m.version_gate(version_of((source, probe)), [source], package, None, [package], [probe], [[]]) for m in readers], [{}] * len(readers))
    t.eq("the keys no deletion accepts", [sorted(m.NEVER_ACCEPTED) for m in readers],
         [["closedCaptions", "copiedPicture", "duration", "interlaced", "package", "pictures", "records", "soundStart", "sources"]] * len(readers))
    sound = lambda i, language: {"index": i, "codec_type": "audio", "codec_name": "aac", "profile": "LC", "channels": 2,
                                 "disposition": {}, "tags": {"language": language}}
    japanese = whole_title(rec, lambda p: p["streams"].append(sound(3, "jpn")))
    three = ("fonts", "chapters", "maxVideoHeight")
    of_source = {
        "a sound its probe lists and it doesn't": (source, japanese[1]),
        "a stream it lists and its probe doesn't": (japanese[0], probe),
        "a stream of another kind than its probe's": (changed(source, lambda s: s["streams"][2].update(type="data")), probe),
        "a stream of another codec": (changed(source, lambda s: s["streams"][1].update(codec="mp3")), probe),
        "a stream of another language": (changed(source, lambda s: s["streams"][1].update(language="de", languageRaw="ger")), probe),
        "a picture of another size": (changed(source, lambda s: s["streams"][0].update(height=720)), probe),
        "fewer channels than its probe's": (source, changed(probe, lambda p: p["streams"][1].update(channels=6))),
        "HDR10 metadata its probe has and it hasn't": (source, changed(probe, lambda p: p["streams"][0].update(side_data_list=[
            {"side_data_type": "Content light level metadata", "max_content": 1000, "max_average": 400}]))),
        "two streams of one index": (changed(source, lambda s: s["streams"].append(s["streams"][1])), probe),
        "a stream of no index": (source, changed(probe, lambda p: p["streams"][1].pop("index"))),
        "a stream that is no object": (changed(source, lambda s: s["streams"].append("sound")), probe),
        "an essence without a language its streams have": (changed(japanese[0], lambda s: s["essence"].update(audioLanguages=["en"])),
                                                           japanese[1]),
        "an essence of three facts": (changed(source, lambda s: s.update(essence={k: s["essence"][k] for k in three})), probe),
        "an essence of nulls": (changed(source, lambda s: s.update(essence=dict.fromkeys(s["essence"]))), probe),
        "an essence of nothing": (changed(source, lambda s: s.update(essence={})), probe),
        "no essence": (changed(source, lambda s: s.pop("essence")), probe),
        "a fact it gives another word for": (changed(source, lambda s: s["essence"].update(fonts=0)), probe),
        "chapters its probe has and its essence hasn't": (source, changed(probe, lambda p: p["chapters"].append({"start_time": "0"})))}
    t.eq("a source record that is not its probe's, or whose stated essence is not its own streams', keeps the original "
         "(records), whatever else it names; the same in all three copies",
         [{n: "records" in gate_of(m, s, p, package) for n, (s, p) in of_source.items()} for m in readers],
         [dict.fromkeys(of_source, True)] * len(readers))
    t.eq("and what its streams or its probe say was there and its essence doesn't is lost by its name",
         [gate_of(m, *of_source["an essence without a language its streams have"], package) for m in readers],
         [["audioLanguages:ja", "audioTrack:3", "records"]] * len(readers))
    of_package = {
        "no sound, its essence English": lambda k: k["renditions"].update(audio=[]),
        "fonts it lists none of": lambda k: k["essence"].update(fonts=True),
        "fonts as a text": lambda k: k["essence"].update(fonts="false"),
        "metadata as a word": lambda k: k["essence"].update(hdr10Metadata="no"),
        "styled subtitles as a list": lambda k: k["essence"].update(styledSubtitles=[0]),
        "a picture taller than its rendition": lambda k: k["renditions"]["video"][0].update(height=720),
        "subtitles it lists none of": lambda k: k.update(subtitles=[]),
        "an essence of nothing": lambda k: k.update(essence={}), "no essence": lambda k: k.pop("essence")}
    t.eq("a package whose stated essence is not what its renditions, subtitles and fonts say keeps the original; the same "
         "in all three copies",
         [{n: "records" in gate_of(m, source, probe, changed(package, c)) for n, c in of_package.items()} for m in readers],
         [dict.fromkeys(of_package, True)] * len(readers))
    t.eq("and what they don't carry is lost by its name, whatever the essence says",
         [[gate_of(m, source, probe, changed(package, of_package[n])) for n in ("no sound, its essence English", "subtitles it lists none of")]
          for m in readers],
         [[["audioLanguages:en", "audioTrack:1", "maxAudioChannels", "records"],
           ["records", "subtitleLanguages:en", "subtitleTrack:2", "subtitleTracks"]]] * len(readers))
    raw = json.dumps(package).encode()
    good, sums = "sha256:" + hashlib.sha256(raw).hexdigest(), package["checksums"]["sha256"]
    stands = {
        "a finished one": ((package, good + "\n", good, sums), True),
        "none": ((None, None, None, None), False), "one that can't be read": (([], good, good, sums), False),
        "one without a .complete": ((package, None, good, sums), False),
        "one whose .complete names another record": ((package, "sha256:" + "0" * 64, good, sums), False),
        "a stale one": ((dict(package, state="stale"), good, good, sums), False),
        "one of no state": (({k: v for k, v in package.items() if k != "state"}, good, good, sums), False),
        "one whose checksums are pending": ((dict(package, checksums={"file": "checksums.sha256", "algorithm": "sha256", "pending": True}),
                                             good, good, sums), False),
        "one without checksums": ((dict(package, checksums=None), good, good, sums), False),
        "one without its checksums file": ((package, good, good, None), False),
        "one beside another checksums file": ((package, good, good, "sha256:" + "0" * 64), False)}
    t.eq("a package stands for an original only where it is there, finished, not stale, its checksums filled and those "
         "beside it; the same in all three copies",
         [{n: m.package_standing(*a) is None for n, (a, _) in stands.items()} for m in readers],
         [{n: want for n, (_, want) in stands.items()}] * len(readers))
    t.eq("and one that doesn't keeps the original (package), and so does no package, of which everything is lost too",
         [(gate_of(m, source, probe, package, standing="its package is stale"),
           gate_of(m, source, probe, None, standing=m.package_standing(None, None, None, None), packages=[])) for m in readers],
         [(["package"], ["audioLanguages:en", "interlaced", "maxAudioChannels", "maxVideoHeight", "package", "subtitleLanguages:en",
                         "subtitleTracks", "videoBitDepth"])] * len(readers))
    unsaid = {"left out": lambda e, k: e.pop(k), "null": lambda e, k: e.update({k: None}), "0": lambda e, k: e.update({k: 0}),
              "a text": lambda e, k: e.update({k: "false"}), "a list": lambda e, k: e.update({k: [0]})}
    flags = [k for k in rec.LOSS_FLAGS if k != "closedCaptions"]
    whole = dict(package["essence"], **dict.fromkeys(flags, True))
    t.eq("a flag counts only as true or false: of an original any other value may be carried, of a package none is, for "
         "each flag; the same in all three copies",
         [{n: [k for k in flags if k in m.deletion_gate([changed(source["essence"], lambda e: c(e, k))], dict(whole, **{k: False}), {})]
           == flags == [k for k in flags if k in m.deletion_gate([dict(source["essence"], **{k: True})], changed(whole, lambda e: c(e, k)), {})]
           for n, c in unsaid.items()} for m in readers], [dict.fromkeys(unsaid, True)] * len(readers))
    lists = [k for k in rec.LOSS_LANGUAGES]
    t.eq("and languages that are no list, or a count that is no number, can't be told kept",
         [[sorted(m.deletion_gate([dict(source["essence"], **{k: v})], package["essence"], {})) for k, v in (
             [(k, None) for k in lists] + [("subtitleTracks", "1"), ("maxAudioChannels", None)])] for m in readers],
         [[[f"{k}:unreadable"] for k in lists] + [["subtitleTracks"], ["maxAudioChannels"]]] * len(readers))


def test_compared_one_by_one(t):
    """Length, frame rate, width, range and every stream by itself: what the package has less of is named, what either side
    doesn't say is lost, and a package that carries all of it lets the original go."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])

    def lost(of_probe=None, of_manifest=None, of_record=None):
        """What every copy of the gate names of a title written by the record logic, its package record changed after."""
        source, probe, package = whole_title(rec, of_probe, of_manifest)
        if of_record:
            of_record(package)
        said = [gate_of(m, source, probe, package) for m in readers]
        return said[0] if said == [said[0]] * len(readers) else said

    film, top = lambda **kw: (lambda p: p["streams"][0].update(**kw)), lambda **kw: (lambda m: m["renditions"]["video"][0].update(**kw))
    first = lambda **kw: (lambda k: k["renditions"]["audio"][0].update(**kw))
    without = lambda kind, key: (lambda k: k["renditions"][kind][0].pop(key))
    t.eq("a package that is as long, as fast, as wide, of the same range and with every track lets its original go",
         lost(), [])
    lengths = {
        "half the length": lambda k: k.update(durationMs=500000), "no length": lambda k: k.update(durationMs=0),
        "a length as a text": lambda k: k.update(durationMs="1000000"), "twice the length": lambda k: k.update(durationMs=2000000),
        "a second short": lambda k: k.update(durationMs=999000), "a picture that ends halfway": lambda k: top(durationMs=500000)(k),
        "a picture that says no end": without("video", "durationMs"), "one of no segment": lambda k: top(segments=0)(k),
        "a sound that ends halfway": first(durationMs=500000), "a sound that says no end": without("audio", "durationMs"),
        "one of no segment, as a sound": first(segments=0), "an end that is true": first(durationMs=True),
        "a picture a second longer": lambda k: top(durationMs=1001000)(k)}
    t.eq("a package that is not as long as its original, or doesn't say so - the whole, its picture, a sound -, keeps it: duration",
         {n: lost(of_record=c) for n, c in lengths.items()}, dict.fromkeys(lengths, ["duration"]))
    t.eq("but for a frame and half a second either way",
         [lost(of_record=lambda k, n=n: (k.update(durationMs=n), top(durationMs=n)(k), first(durationMs=n)(k))) for n in (999460, 1000540, 999459, 1000541)],
         [[], [], ["duration"], ["duration"]])
    t.eq("a sound longer than the picture is held to its own end, one the probe gives by its DURATION tag too",
         [lost(lambda p: (p["format"].update(duration="1010.0"), p["streams"][0].update(duration="1000.0"), p["streams"][1].update(more)),
               of_record=lambda k: (k.update(durationMs=n), first(durationMs=n)(k)))
          for more in ({"duration": "1010.0"}, {"tags": {"language": "eng", "DURATION": "00:16:50.000000000"}}, {}) for n in (1000000, 1010000)],
         [["duration"], []] * 3)
    pictures = {
        "50 a second packaged at 25": (film(avg_frame_rate="50/1", r_frame_rate="50/1"), None, "frameRate"),
        "a rate it doesn't say": (None, top(frameRate=""), "frameRate"), "a rate that is no number": (None, top(frameRate="fast"), "frameRate"),
        "a frame in 6,250 less": (None, top(frameRate="24.996"), "frameRate"), "a frame in 6,250 more": (None, top(frameRate="25.004"), "frameRate"),
        "a higher rate": (None, top(frameRate="50/1"), "frameRate"), "25 a second packaged at 30": (None, top(frameRate="30/1"), "frameRate"),
        "3 px narrower": (None, top(width=1917), "maxVideoWidth"), "640 wide packaged at 320": (film(width=640), top(width=320), "maxVideoWidth"),
        "a wide picture of narrow samples": (film(width=720, sample_aspect_ratio="64:45"), top(width=720), "maxVideoWidth"),
        "samples of no ratio": (film(sample_aspect_ratio="wide"), None, "maxVideoWidth"),
        "PQ packaged as SDR": (film(color_transfer="smpte2084"), None, "videoRange"),
        "HLG packaged as SDR": (film(color_transfer="arib-std-b67"), None, "videoRange"),
        "HLG packaged as PQ": (film(color_transfer="arib-std-b67"), top(videoRange="PQ"), "videoRange"),
        "a transfer no one knows": (film(color_transfer="gamma31"), None, "videoRange"),
        "a transfer no one knows, a package that says none": (film(color_transfer="gamma31"), lambda m: m["renditions"]["video"][0].pop("videoRange"), "videoRange"),
        "none given, of a wide gamut": (lambda p: (p["streams"][0].pop("color_transfer"), film(color_primaries="bt2020")(p)), None, "videoRange"),
        "a range it doesn't say": (None, lambda m: m["renditions"]["video"][0].pop("videoRange"), "videoRange")}

    def of_picture(of_probe, of_manifest):
        # the scans are of 25 frames a second, so another rate has no proof: the gate's own two keys are left out
        return [k for k in lost(of_probe, of_manifest) if k not in rec.CARRIED_KEYS]
    t.eq("each of the rate, the width as shown and the range is a loss of its own",
         {n: of_picture(p, m) for n, (p, m, _) in pictures.items()}, {n: ["hdr10Metadata"] * (n == "PQ packaged as SDR") + [k] for n, (_, _, k) in pictures.items()})
    alike = {
        "23.976 beside 24000/1001": (film(avg_frame_rate="24000/1001", r_frame_rate="24000/1001"), top(frameRate="23.976")),
        "a rounding of the rate": (None, top(frameRate="24.998")), "one up": (None, top(frameRate="25.002")),
        "2 px narrower": (None, top(width=1918)), "wide samples kept": (film(width=720, sample_aspect_ratio="64:45"), top(width=720, sampleAspectRatio="64:45")),
        "wide samples made square": (film(width=720, sample_aspect_ratio="64:45"), top(width=1024, sampleAspectRatio="1:1")),
        "HLG kept": (film(color_transfer="arib-std-b67"), top(videoRange="HLG")),
        "no transfer given": (lambda p: p["streams"][0].pop("color_transfer"), None)}
    t.eq("and none is where they are the same within rounding", {n: of_picture(p, m) for n, (p, m) in alike.items()}, dict.fromkeys(alike, []))
    # a picture whose samples are not square: 720 x 576 shown 1024 wide, 720 x 576 of 16:15 shown 768, 720 x 480 of 8:9 shown 640
    wide, less, narrow = (film(width=720, height=h, sample_aspect_ratio=r) for h, r in ((576, "64:45"), (576, "16:15"), (480, "8:9")))
    shape = lambda w, h, *ratio: top(width=w, height=h, **({"sampleAspectRatio": ratio[0]} if ratio else {}))  # noqa: E731
    unread = lambda key, value: (lambda p: (wide(p), film(**{key: value})(p)))  # noqa: E731
    shapes = {
        "narrow samples, no ratio stated": (narrow, shape(720, 480)), "wide ones, no ratio, as wide as they are shown": (wide, shape(1024, 576)),
        "a ratio of 0:1": (wide, shape(1024, 576, "0:1")), "of N/A": (wide, shape(1024, 576, "N/A")), "of null": (wide, shape(1024, 576, None)),
        "the width as shown beside the ratio": (wide, shape(1024, 576, "64:45")), "narrow samples said to be square": (narrow, shape(720, 480, "1:1")),
        "3 px too wide": (narrow, shape(643, 480, "1:1")), "wide ones in a package of less height": (less, shape(768, 432, "1:1")),
        "a height of 0": (wide, shape(1024, 0, "1:1")), "a height that is no number": (wide, shape(1024, "tall", "1:1")),
        "an original of no height": (unread("height", 0), shape(1024, 576, "1:1"))}
    heights = {n: (lambda k, h=h: k["renditions"]["video"][0].update(height=h)) for n, h in {"none": None, "a text": "576", "a list": [576]}.items()}
    t.eq("nor does a record of the package whose height can't be read", {n: "maxVideoWidth" in lost(wide, shape(1024, 576, "1:1"), c) for n, c in heights.items()}, dict.fromkeys(heights, True))
    ratios = [None, "0:1", "N/A", "1:1", "64:64"]
    even = {"narrow samples kept": (narrow, shape(720, 480, "8:9")), "made square": (narrow, shape(640, 480, "1:1")), "2 px wider": (narrow, shape(642, 480, "1:1")),
            "wide ones made square": (wide, shape(1024, 576, "1:1")), "as another ratio of it": (wide, shape(720, 576, "128:90")),
            "made square and larger": (less, shape(1024, 768, "1:1")), "wide ones kept, twice the size": (wide, shape(1440, 1152, "64:45")),
            **{f"samples of {r}, none stated": (film(sample_aspect_ratio=r), None) for r in ratios},
            **{f"samples of {r}, square ones stated": (film(sample_aspect_ratio=r), top(sampleAspectRatio="1:1")) for r in ratios}}
    t.eq("where the samples of an original are not square, its package states the ratio of its own, and is no wider than its height "
         "allows: maxVideoWidth", {n: "maxVideoWidth" in of_picture(p, m) for n, (p, m) in shapes.items()}, dict.fromkeys(shapes, True))
    t.eq("one that does goes, and a square one needs none", {n: lost(p, m) for n, (p, m) in even.items()}, dict.fromkeys(even, []))
    # which stream of the original the picture was made of
    cover = {"index": 7, "codec_type": "video", "codec_name": "mjpeg", "disposition": {"attached_pic": 1}, "width": 1920, "height": 800, "tags": {}}
    of_cover = lambda p: p["streams"].insert(0, copy.deepcopy(cover))  # noqa: E731
    no_stream = lambda m: m["renditions"]["video"][0].pop("sourceStreamIndex")  # noqa: E731
    streams = {"stream 7, which it has not": (None, top(sourceStreamIndex=7)), "its sound": (None, top(sourceStreamIndex=1)), "its cover": (of_cover, top(sourceStreamIndex=7)),
               "none": (None, no_stream), "null": (None, top(sourceStreamIndex=None)), "a list": (None, lambda m: None)}
    def made_of(name, p, m):  # noqa: E306
        return [k for k in lost(p, m, (lambda k: k["renditions"]["video"][0].update(sourceStreamIndex=[0])) if name == "a list" else None) if k != "attachment:7"]
    t.eq("a top rendition of another stream than the film, or of none it names, keeps the original: sources",
         {n: made_of(n, p, m) for n, (p, m) in streams.items()}, dict.fromkeys(streams, ["sources"]))
    third = lambda p: p["streams"][0].update(index=3)  # noqa: E731
    t.eq("the film's own is its index, wherever it lies: behind a cover, or as stream 3",
         [made_of("", of_cover, None), of_picture(third, top(sourceStreamIndex=3)), of_picture(third, None)], [[], [], ["sources"]])
    t.eq("no person's answer lets it go", "sources" in rec.NEVER_ACCEPTED, True)
    # Dolby Vision by the codec's tag alone
    untold = lambda tag: (lambda p: film(codec_tag_string=tag, color_transfer=None)(p))  # noqa: E731
    tags = ("dvh1", "dvhe", "dva1", "dvav", "dav1", "DVH1")
    t.eq("a picture whose codec's tag says Dolby Vision has it, with no configuration record beside it, and its range is not told by "
         "a missing transfer", {x: (of_picture(film(codec_tag_string=x), None), of_picture(untold(x), None)) for x in tags},
         dict.fromkeys(tags, (["dolbyVision"], ["dolbyVision", "videoRange"])))
    plain = ("hvc1", "hev1", "avc1", "av01", "[0][0][0][0]", "", None, 5)
    t.eq("an ordinary tag, or none, says nothing", {x: (lost(film(codec_tag_string=x)), of_picture(untold(x), None)) for x in plain}, dict.fromkeys(plain, ([], [])))
    t.eq("its configuration record says so beside an ordinary tag too", "dolbyVision" in of_picture(film(codec_tag_string="hvc1", side_data_list=[
        {"side_data_type": "DOVI configuration record", "dv_profile": 8, "rpu_present_flag": 1}]), None), True)
    source, probe, package = whole_title(rec, film(codec_tag_string="dvh1"))
    t.eq("its source record says so, without a record of its layers", next(s["hdr"] for s in source["streams"] if s["type"] == "video"),
         {"format": "dolby-vision", "masteringDisplay": None, "contentLightLevel": None, "dolbyVision": None})
    before = changed(source, lambda s: (s["essence"].update(dolbyVision=False), next(x for x in s["streams"] if x["type"] == "video")["hdr"].update(format="sdr")))
    t.eq("and one written before, which says it has none, is not its probe's: records", ["records" in gate_of(m, before, probe, package) for m in readers], [True] * len(readers))
    sound = lambda i, language, channels=2: {"index": i, "codec_type": "audio", "codec_name": "aac", "profile": "LC", "channels": channels,
                                             "disposition": {}, "tags": {"language": language} if language else {}}
    text = lambda i, language, codec="subrip": {"index": i, "codec_type": "subtitle", "codec_name": codec, "disposition": {},
                                                "tags": {"language": language} if language else {}}
    add = lambda *streams: (lambda p: p["streams"].extend(streams))
    rendition = lambda i, language, channels=2: {"id": f"a{i}", "dir": f"hls/a{i}", "codec": "mp4a.40.2", "language": language, "channels": channels,
                                                 "bitrateBps": 1, "segments": 167, "sourceStreamIndex": i, "durationMs": 1000000}
    sounds = lambda *more: (lambda m: m["renditions"]["audio"].extend(more))
    subs = lambda *more: (lambda m: m["subtitles"].extend({"id": f"s{n}", "path": f"subs/s{n}.vtt", **x} for n, x in enumerate(more)))
    tracks = {
        "a second English mix": (add(sound(3, "eng")), None, ["audioTrack:3"]),
        "a track without a language beside one with it": (add(sound(3, None)), None, ["audioTrack:3"]),
        "two of three tracks marked und": (add(sound(3, "und"), sound(4, "und"), sound(5, "und")), sounds(rendition(3, "und")),
                                           ["audioTrack:4", "audioTrack:5"]),
        "a rendition of another language for it": (add(sound(3, "ger")), sounds(rendition(3, "eng"), rendition(9, "ger")), ["audioTrack:3"]),
        "a rendition that names no stream": (add(sound(3, "eng")), sounds({k: v for k, v in rendition(3, "eng").items() if k != "sourceStreamIndex"}), ["audioTrack:3"]),
        "a second 5.1 mix in stereo, the first kept": (lambda p: (add(sound(3, "eng", 6))(p), p["streams"][1].update(channels=6)),
                                                       lambda m: (sounds(rendition(3, "eng"))(m), m["renditions"]["audio"][0].update(channels=6)), ["audioChannels:3"]),
        "the second English subtitle, a made one counted": (add(text(3, "eng")), subs({"language": "eng"}), ["subtitleTrack:3"]),
        "a picture subtitle, a text for it": (add(text(3, "eng", "hdmv_pgs_subtitle")), subs({"language": "eng", "sourceStreamIndex": 3}),
                                              ["imageSubtitles", "subtitleTrack:3"]),
        "a text subtitle of another language for it": (add(text(3, "ger")), subs({"language": "eng", "sourceStreamIndex": 3}, {"language": "ger"}), ["subtitleTrack:3"]),
        "a cover": (add({"index": 3, "codec_type": "video", "codec_name": "mjpeg", "disposition": {"attached_pic": 1}, "width": 100, "height": 100,
                         "pix_fmt": "yuvj420p", "tags": {"filename": "cover.jpg", "mimetype": "image/jpeg"}}), None, ["attachment:3"]),
        "a text attachment": (add({"index": 3, "codec_type": "attachment", "tags": {"filename": "read.txt", "mimetype": "text/plain"}}), None, ["attachment:3"])}
    t.eq("every stream is compared by itself, by the index a rendition names: a sound, its channels, a subtitle in its own "
         "form, a cover and an attachment that is no font are each lost by their own name",
         {n: lost(p, m) for n, (p, m, _) in tracks.items()}, {n: want for n, (_, _, want) in tracks.items()})
    package = whole_title(rec, add(text(3, "eng")), subs({"language": "eng", "sourceStreamIndex": 3}))
    package[2]["subtitles"][1]["fromSidecar"] = "sources/x/subtitle-1.en.srt"
    t.eq("a subtitle made from a file beside the original stands for no stream of it, whatever index it gives",
         [gate_of(m, *package) for m in readers], [["subtitleTrack:3"]] * len(readers))
    t.eq("and with a rendition each, in its language and form, all go",
         lost(add(sound(3, "eng"), sound(4, None), text(5, "ger"), text(6, "eng", "hdmv_pgs_subtitle")),
              lambda m: (sounds(rendition(3, "eng"), rendition(4, "und"))(m), subs(
                  {"language": "ger", "sourceStreamIndex": 5}, {"language": "eng", "sourceStreamIndex": 6, "format": "pgs"})(m))), [])
    odd = {
        "a sound of no count of channels": (lambda p: p["streams"][1].pop("channels"), None, ["audioChannels:1"]),
        "a rendition of none": (None, lambda m: m["renditions"]["audio"][0].pop("channels"), ["audioChannels:1", "maxAudioChannels"]),
        "a sound without an index, a rendition of none": (lambda p: p["streams"][1].update(index=None), lambda m: m["renditions"]["audio"][0].pop(
            "sourceStreamIndex"), ["audioTrack:None"]),
        "a stream of data": (add({"index": 3, "codec_type": "data", "codec_name": "scte_35", "disposition": {}, "tags": {}}), None, ["dataStream:3"]),
        "a picture subtitle whose rendition gives no form": (add(text(3, "eng", "hdmv_pgs_subtitle")), subs(
            {"language": "eng", "sourceStreamIndex": 3, "format": None}), ["imageSubtitles", "subtitleTrack:3"])}
    t.eq("a stream that can't be counted, or matched to a rendition, is lost as well", {n: [k for k in lost(p, m) if k != "records"] for n, (p, m, _) in odd.items()},
         {n: want for n, (_, _, want) in odd.items()})
    source, probe, package = whole_title(rec)
    doubled = [changed(x, lambda d: (d["streams"].append(dict(copy.deepcopy(d["streams"][0]), index=3)), d.get("format", {}).update(nb_streams=4))) for x in (source, probe)]
    t.eq("a second picture that is no cover keeps the original: it has no plan, so its length is not known either",
         [gate_of(m, *doubled, package) for m in readers], [["closedCaptions", "duration", "interlaced"]] * len(readers))
    vision = film(color_transfer=None, side_data_list=[{"side_data_type": "DOVI configuration record", "dv_profile": 5, "rpu_present_flag": 1}])
    t.eq("the range of a Dolby Vision picture that names no transfer is not known", "videoRange" in of_picture(vision, None), True)
    own = lambda **more: (lambda p: p["streams"][1].update(more))  # noqa: E731
    ends_at = lambda n: (lambda k: first(durationMs=n)(k))  # noqa: E731
    t.eq("a sound shorter than its picture is as long as its probe says: from its start, or by its DURATION tag",
         [[lost(own(**more), of_record=ends_at(n)) for n in (300000, 298000)] for more in (
             {"duration": "300.0"}, {"start_time": "100.0", "duration": "200.0"}, {"tags": {"language": "eng", "DURATION-eng": "00:05:00.000000000"}})],
         [[[], ["duration"]]] * 3)
    t.eq("and as long as the file where it says none that can be read",
         [lost(own(**more), of_record=ends_at(300000)) for more in ({}, {"duration": "0"}, {"duration": "-1"}, {"tags": {
             "language": "eng", "DURATION": "five minutes"}}, {"tags": {"language": "eng", "DURATION": 300}}, {"tags": {"language": "eng", "LENGTH": "00:05:00.0"}})],
         [["duration"]] * 6)
    long = lambda p: (p["format"].update(duration="7500.0"), p["streams"][0].update(duration="1000.0"), own(tags={"language": "eng", "DURATION": "02:05:00.0"})(p))
    t.eq("hours of it too", [lost(long, of_record=lambda k, n=n: (k.update(durationMs=n), ends_at(n)(k))) for n in (7500000, 7498000)], [[], ["duration"]])
    # tags nobody filled in, or more than one, and the renditions beside the stereo one
    tag = lambda **tags: own(tags=dict({"language": "eng"}, **tags))  # noqa: E731
    six = lambda p: p["streams"][1].update(channels=6)  # noqa: E731
    beside = lambda **kw: (lambda m: m["renditions"].update(audioSurround=[dict(m["renditions"]["audio"][0], id="s0", dir="hls/s0", channels=6, **kw)]))  # noqa: E731
    t.eq("a DURATION tag of 0 is none: the sound is as long as the file; of two the longest counts; a sound that ends before the "
         "picture starts is as long as the file; and a 5.1 rendition is held to the sound's end as the stereo one is",
         {"a tag of 0, no end": lost(tag(DURATION="00:00:00.000000000"), of_record=without("audio", "durationMs")),
          "a tag of 0, an end of 0": lost(tag(DURATION="00:00:00.000000000"), of_record=first(durationMs=0, segments=0)),
          "a tag of 0, a whole sound": lost(tag(DURATION="00:00:00.000000000")),
          "1000 s and 600 s, 600 s of it": lost(tag(DURATION="00:16:40.0", **{"DURATION-eng": "00:10:00.0"}), of_record=ends_at(600000)),
          "1000 s and 0, all of it": lost(tag(DURATION="00:16:40.0", **{"DURATION-eng": "00:00:00.0"})),
          "long before the picture": lost(own(start_time="-2000.0", duration="1000.0"), of_record=first(durationMs=0, segments=0)),
          "5.1 of half the length": lost(six, beside(durationMs=500000)), "5.1 that says no end": lost(six, beside(durationMs=None)),
          "5.1 to its end": lost(six, beside())},
         {n: want for n, want in zip(("a tag of 0, no end", "a tag of 0, an end of 0", "a tag of 0, a whole sound", "1000 s and 600 s, 600 s of it",
                                      "1000 s and 0, all of it", "long before the picture", "5.1 of half the length", "5.1 that says no end", "5.1 to its end"),
                                     (["duration"], ["duration"], [], ["duration"], [], ["duration"], ["duration"], ["duration"], []))})
    # the depth of a picture that doesn't state it
    depths = {"yuv420p": 8, "nv12": 8, "gray": 8, "yuv420p10le": 10, "yuv422p12be": 12, "gray10le": 10, "p010le": 10, "p016le": 16, "yuv420p9le": 9,
              "x2rgb10le": 10, "rgb48le": 16, "gbrp14le": 14, "rgb565le": None, "": None}
    t.eq("how deep a picture is that states no bits_per_raw_sample its pix_fmt says, wherever the number stands in it; one that "
         "can't be read is not known, never 8", {k: [m.bit_depth({"pix_fmt": k}) for m in readers] for k in depths}, {k: [v] * len(readers) for k, v in depths.items()})
    t.eq("so 10 bit grey, and p010, packaged in 8 bit are named", [of_picture(film(pix_fmt=x), None) for x in ("gray10le", "p010le", "gray")],
         [["videoBitDepth"], ["videoBitDepth"], []])
    # a font and a styled subtitle by themselves
    font = lambda i, **kw: dict({"index": i, "codec_type": "attachment", "codec_name": "ttf", "disposition": {}, "tags": {"mimetype": "font/ttf", "filename": f"{i}.ttf"}}, **kw)  # noqa: E731
    kept = lambda *files: (lambda k: (k.update(fonts=[dict({"path": f"subs/{n}.ttf", "format": "ttf", "names": []}, **x) for n, x in enumerate(files)]),  # noqa: E731
                                      k["essence"].update(fonts=[x.get("sourceStreamIndex") for x in files] == [3, 4])))
    fonts = {"both": (kept({"sourceStreamIndex": 3}, {"sourceStreamIndex": 4}), []), "the first alone": (kept({"sourceStreamIndex": 3}), ["font:4", "fonts"]),
             "none": (None, ["font:3", "font:4", "fonts"]), "two of no stream": (kept({}, {}), ["font:3", "font:4", "fonts"]),
             "two of another original": (kept({"sourceStreamIndex": 3, "sourceIds": ["x"]}, {"sourceStreamIndex": 4, "sourceIds": ["x"]}), ["font:3", "font:4"])}
    t.eq("each font is lost by itself, by its index", {n: lost(add(font(3), font(4)), of_record=c) for n, (c, _) in fonts.items()}, {n: want for n, (_, want) in fonts.items()})
    script = lambda **kw: (lambda k: (k["subtitles"][0].update(styled=dict({"path": "subs/0.ass", "format": "ass", "cues": LINES, "emptyCues": 0}, **kw)), k["essence"].update(styledSubtitles=True)))  # noqa: E731
    styled = lambda p: p["streams"][2].update(codec_name="ass")  # noqa: E731
    t.eq("and each styled subtitle whose script isn't kept", [lost(styled, of_record=c) for c in (script(), None)], [[], ["styledSubtitle:2", "styledSubtitles"]])
    named = lambda more, c: [k for k in lost(more, of_record=c) if ":" in k]  # noqa: E731
    t.eq("a font of no path is no file, nor is a script of none, or of another format",
         ([named(add(font(3)), kept(dict({"sourceStreamIndex": 3}, path=x))) for x in ("subs/0.ttf", "", " ", None, 7)],
          [named(styled, script(**x)) for x in ({}, {"path": ""}, {"path": " "}, {"path": None}, {"format": "srt"}, {"format": None})]),
         ([[], *[["font:3"]] * 4], [[], *[["styledSubtitle:2"]] * 5]))
    t.eq("a depth the probe states goes before its pix_fmt's", [m.bit_depth({"pix_fmt": "yuv420p", "bits_per_raw_sample": "10"}) for m in readers], [10] * len(readers))
    t.eq("a stream whose index is a list ends no reader: it is no stream of a font's or a script's file",
         [[m.package_essence({"fonts": [{"path": "a", "sourceStreamIndex": i}]}, None, [{"index": [], "type": "attachment", "role": "font"}])["fonts"]
           for i in (3, None)] for m in readers], [[False, False]] * len(readers))


def test_told_of_the_original(t):
    """What the probe of an original says it holds in words the gate has to know, what it can't say, and what it doesn't: each case keeps
    the original by a key of its own, and an ordinary one beside it goes."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])

    def lost(of_probe=None, of_manifest=None, of_source=None):
        source, probe, package = whole_title(rec, of_probe, of_manifest)
        if of_source:
            of_source(source, probe)
        said = [gate_of(m, source, probe, package) for m in readers]
        return said[0] if said == [said[0]] * len(readers) else said
    film, top = lambda **kw: (lambda p: p["streams"][0].update(kw)), lambda **kw: (lambda m: m["renditions"]["video"][0].update(kw))  # noqa: E731
    both = lambda *of: (lambda x: [f(x) for f in of])  # noqa: E731
    side = lambda kind, **kw: film(side_data_list=[dict({"side_data_type": kind}, **kw)])  # noqa: E731
    picture = lambda s: next(x for x in s["streams"] if x["type"] == "video")  # noqa: E731
    as_hevc = lambda m: m["scan"]["verified"].update(codec="hevc")  # noqa: E731

    # HDR10 metadata that may lie in the stream alone
    pq, light = dict(color_transfer="smpte2084", color_primaries="bt2020", color_space="bt2020nc"), [{"side_data_type": "Mastering display metadata", "max_luminance": "1000/1"}]
    says = lambda **kw: top(videoRange="PQ", **kw)  # noqa: E731
    second = lambda **kw: (lambda m: m["renditions"]["video"].append(dict(m["renditions"]["video"][0], id="v1", dir="hls/v1", **kw)))  # noqa: E731
    lights = {"none listed, the package says nothing": (film(**pq), says(), ["hdr10Metadata"]), "none listed, the package has it": (film(**pq), says(hdr10Metadata=True), []),
              "listed, the package has it": (film(**pq, side_data_list=light), says(hdr10Metadata=True), []), "listed, the package says nothing": (film(**pq, side_data_list=light), says(), ["hdr10Metadata"]),
              "an entry that says nothing": (film(**pq, side_data_list=[{"side_data_type": "Content light level metadata"}]), says(), ["hdr10Metadata"]),
              "none listed, a lower rung says nothing": (film(**pq), both(says(hdr10Metadata=True), second(hdr10Metadata=None)), ["hdr10Metadata"]),
              "none listed, a lower rung in SDR": (film(**pq), both(says(hdr10Metadata=True), second(hdr10Metadata=None, videoRange="SDR")), []),
              "in HLG, none listed": (film(color_transfer="arib-std-b67"), top(videoRange="HLG"), []), "in SDR, none listed": (None, None, [])}
    t.eq("a picture in PQ whose probe lists no HDR10 metadata may have it in its stream alone: hdr10Metadata, unless every rendition in PQ says that it has the "
         "original's", {n: lost(p, m) for n, (p, m, _) in lights.items()}, {n: want for n, (_, _, want) in lights.items()})

    # what sound is lossless
    sound = lambda codec, profile=None: (lambda p: p["streams"][1].update(codec_name=codec, profile=profile))  # noqa: E731
    lossless = [(c, None) for c in ("truehd mlp flac alac s302m wmalossless mp4als tak wavpack ape tta pcm_s16le pcm_s16be pcm_s24le pcm_s24be pcm_s32be pcm_f32le pcm_f64be pcm_u8 pcm_s16le_planar pcm_bluray "
                                    "pcm_dvd").split()] + [("dts", "DTS-HD MA")]
    lossy = [(c, None) for c in "aac ac3 eac3 ac4 mp2 mp3 opus vorbis wmav2 wmapro pcm_alaw pcm_mulaw adpcm_ms adpcm_ima_wav".split()] + [("dts", x) for x in ("DTS", "DTS-ES", "DTS 96/24", "DTS-HD HRA", "DTS Express")]
    unknown = [("a_new_codec", None), (None, None), ("dts", None), ("dts", "DTS:Y")]
    t.eq("every PCM but two is lossless sound, and so are the other codecs that are: losslessAudio; a lossy one goes; one of which it isn't known stays too",
         ({x: lost(sound(*x)) for x in lossless + lossy + unknown}), {**dict.fromkeys(lossless + unknown, ["losslessAudio"]), **dict.fromkeys(lossy, [])})
    t.eq("its record says so of each that is, and of no other", {c: next(x["lossless"] for x in whole_title(rec, sound(*c))[0]["streams"] if x["type"] == "audio") for c in lossless + lossy + unknown},
         {**dict.fromkeys(lossless, True), **dict.fromkeys(lossy + unknown, False)})
    source, probe, package = whole_title(rec, sound("pcm_s24be"))
    before = changed(source, lambda s: (s["essence"].update(losslessAudio=False), next(x for x in s["streams"] if x["type"] == "audio").update(lossless=False)))
    t.eq("and one written before, which says it is not, is not its probe's: records", ["records" in gate_of(m, before, probe, package) for m in readers], [True] * len(readers))

    # the range of a picture that names no transfer
    ten = dict(pix_fmt="yuv420p10le", profile="Main 10", color_transfer=None)
    main10 = top(codec="hev1.2.4.L120.B0")
    wide = {**{f"matrix {x}": {"color_space": x} for x in ("bt2020nc", "bt2020c", "ictcp", "ipt-c2", "chroma-derived-nc", "reserved")}, **{f"primaries {x}": {"color_primaries": x} for x in ("smpte432", "smpte431", "bt2020", "reserved")}}
    narrow = {"no word of any": {}, "unknown": dict.fromkeys(("color_space", "color_primaries", "color_transfer"), "unknown"), "matrix gbr": {"color_space": "gbr"}, "matrix fcc, primaries film": {"color_space": "fcc", "color_primaries": "film"},
              "primaries bt470m": {"color_primaries": "bt470m"}, **{f"matrix and primaries {x}": {"color_space": x, "color_primaries": x} for x in ("bt709", "bt470bg", "smpte170m", "smpte240m")}}
    t.eq("a picture that names no transfer is SDR only where neither its primaries nor its matrix are another range's: videoRange", {n: lost(film(**ten, **x) if n != "unknown" else film(**dict(ten, **x)), main10) for n, x in {**wide, **narrow}.items()},
         {**dict.fromkeys(wide, ["videoRange"]), **dict.fromkeys(narrow, [])})

    # what the first frame says beside the probe: the wider of the two, and what one of them leaves open is not known, unless the other names PQ or HLG
    def framed(of_probe, of_manifest=None, **says):
        """What is lost of an original whose first frame says otherwise than its probe (says; none: its scan doesn't say it)."""
        def of_source(s, _):
            scan = picture(s)["captionScan"]
            scan.pop("firstFrame") if says == {"none": True} else scan.update(firstFrame=dict(NO_WORD, **says))
        return lost(of_probe, of_manifest, of_source)
    in_pq, sdr = dict(transfer="smpte2084", primaries="bt2020", matrix="bt2020nc"), dict(color_transfer="bt709", color_primaries="bt709", color_space="bt709")
    kept, hlg, silent = says(hdr10Metadata=True), top(videoRange="HLG"), dict(color_transfer=None)
    lit = ["Mastering display metadata", "Content light level metadata"]
    frames = {
        "PQ in the frame, BT.709 in the container, packaged as SDR": (framed(film(**sdr), None, **in_pq, sideData=lit), ["hdr10Metadata", "videoRange"]),
        "the same, packaged as PQ with its metadata": (framed(film(**sdr), kept, **in_pq, sideData=lit), []), "as PQ without a word of it": (framed(film(**sdr), says(), **in_pq, sideData=lit), ["hdr10Metadata"]),
        "HLG in the frame, BT.709 in the container, packaged as SDR": (framed(film(**sdr), None, transfer="arib-std-b67"), ["videoRange"]), "packaged as HLG": (framed(film(**sdr), hlg, transfer="arib-std-b67"), []),
        "PQ in the container, BT.709 in the frame, packaged as SDR": (framed(film(**pq), None, transfer="bt709"), ["hdr10Metadata", "videoRange"]), "packaged as PQ": (framed(film(**pq), kept, transfer="bt709"), []),
        "PQ in one, HLG in the other": (framed(film(**pq), kept, transfer="arib-std-b67"), ["videoRange"]), "the other way": (framed(film(color_transfer="arib-std-b67"), hlg, transfer="smpte2084"), ["videoRange"]),
        "a transfer in the frame no one knows": (framed(film(**sdr), None, transfer="gamma31"), ["videoRange"]), "beside PQ in the container": (framed(film(**pq), kept, transfer="gamma31"), ["videoRange"]),
        "light in the frame alone, no transfer named": (framed(film(**silent), None, sideData=lit[1:]), ["hdr10Metadata", "videoRange"]), "light in the frame alone, BT.709 named": (framed(film(**sdr), None, transfer="bt709", sideData=lit[:1]), ["hdr10Metadata"]),
        "light in the probe alone, no transfer named": (framed(film(**silent, side_data_list=light), None), ["hdr10Metadata", "videoRange"]),
        "a wide gamut in the frame, no transfer named": (framed(film(**silent), None, primaries="bt2020"), ["videoRange"]), "a wide matrix": (framed(film(**silent), None, matrix="bt2020nc"), ["videoRange"]),
        "a wide gamut in the frame, BT.709 in the container": (framed(film(**sdr), None, primaries="bt2020"), ["videoRange"]),
        "a wide matrix in the container, PQ in the frame": (framed(film(**silent, color_space="bt2020nc"), kept, **in_pq), []), "packaged as SDR": (framed(film(**silent, color_space="bt2020nc"), None, **in_pq), ["hdr10Metadata", "videoRange"]),
        "ten bits and no word of either": (framed(film(**ten), main10), []), "ten bits, PQ in the frame": (framed(film(**ten), main10, transfer="smpte2084"), ["hdr10Metadata", "videoRange"]),
        "no word in the container, BT.709 in the frame": (framed(film(**silent), None, transfer="bt709"), []), "BT.709 in both": (framed(film(**sdr), None, transfer="bt709", primaries="bt709", matrix="bt709"), []),
        "SDR of ten bits in a wide gamut, named in both": (framed(film(**dict(ten, color_transfer="bt2020-10", color_primaries="bt2020", color_space="bt2020nc")), main10, transfer="bt2020-10", primaries="bt2020", matrix="bt2020nc"), []),
        "its scan doesn't say it": (framed(film(**sdr), None, none=True), ["videoRange"]),
        "Dolby Vision in the frame, no transfer named": (framed(film(**silent), None, sideData=["Dolby Vision Metadata"]), ["dolbyVision", "videoRange"]),
        **{f"{x} in the frame": (framed(None, None, transfer="bt709", sideData=[x]), [k]) for x, k in (("Dolby Vision RPU Data", "dolbyVision"), ("Dolby Vision Metadata", "dolbyVision"), ("Stereo 3D", "stereo3d"), ("HDR Dynamic Metadata SMPTE2094-40 (HDR10+)", "hdr10Plus"),
                                                                                  ("HDR Dynamic Metadata CUVA 005.1 2021 (Vivid)", "pictureMetadata"), ("Ambient viewing environment", "pictureMetadata"), ("A new thing", "pictureMetadata"), ("", "pictureMetadata"))},
        **{f"{x} in the frame, which every film may have": (framed(None, None, sideData=[x]), []) for x in ("H.26[45] User Data Unregistered SEI message", "3x3 displaymatrix", "AVPanScan", "GOP timecode", "SMPTE 12-1 timecode", "Film grain parameters")}}
    t.eq("the first frame is asked beside the probe: where they differ the wider range counts, what one of them leaves open keeps the original unless the other names PQ or HLG, and light, Dolby Vision, two views and "
         "what no one knows of the frame are lost by their names", {n: got for n, (got, _) in frames.items()}, {n: want for n, (_, want) in frames.items()})
    source, probe, package = whole_title(rec, film(**sdr))
    second = [{"windows": picture(source)["captionWindows"], "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF, "scan": clean_scan(1000.0, firstFrame=dict(NO_WORD, **in_pq))}]
    t.eq("a deletion's own scan tells it as the record's does", [gate_of(m, source, probe, package, reads=second) for m in readers], [["hdr10Metadata", "videoRange"]] * len(readers))
    t.eq("why says which: a frame no scan read is not one that says nothing", ["first frame" in rec.version_gate(version_of((s, probe)), [s], package, None, [package], [probe], [[]])["videoRange"] for s in (
        changed(source, lambda x: picture(x)["captionScan"].pop("firstFrame")),)], [True])

    # Dolby Vision and two views, by every word for them
    views = {"a transport stream's tag": (film(codec_tag_string="DOVI"), "dolbyVision"), "a tag with a blank": (film(codec_tag_string="dvh1 "), "dolbyVision"), "VVC's": (film(codec_tag_string="dvc1"), "dolbyVision"),
             "side data of another name": (side("Dolby Vision RPU Data"), "dolbyVision"),
             **{f"a tag {k}": (film(tags={k: "left_right"}), "stereo3d") for k in ("stereo_mode", "STEREO_MODE", "Stereo_Mode")}, "side data without a type": (side("Stereo 3D"), "stereo3d"), "of a type": (side("Stereo 3D", type="top and bottom"), "stereo3d"),
             "a side of one view and a tag of two": (film(tags={"stereo_mode": "left_right"}, side_data_list=[{"side_data_type": "Stereo 3D", "type": "2D"}]), "stereo3d"), "two views by number": (film(codec_name="hevc", view_ids_available="0,1"), "stereo3d")}
    one = {"a tag of one view": film(tags={"Stereo_Mode": "mono"}), "side data of one": side("Stereo 3D", type="2D"), "one view by number": film(codec_name="hevc", view_ids_available="0"), "no number": film(codec_name="hevc", view_ids_available=""), "a tag of a disc": film(codec_tag_string="[27][0][0][0]")}
    of = lambda p: lost(p, as_hevc if "view_ids_available" in whole_title(rec, p)[1]["streams"][0] else None)  # noqa: E731
    t.eq("Dolby Vision and two views are told by every word a probe has for them", {n: [k for k in of(p) if k != "pictureMetadata"] for n, (p, _) in views.items()}, {n: [k] for n, (_, k) in views.items()})
    t.eq("and one view by its own", {n: of(p) for n, p in one.items()}, dict.fromkeys(one, []))
    t.eq("the source record says how", [picture(whole_title(rec, p)[0])["stereo3d"] for p in (views["side data without a type"][0], views["of a type"][0], views["two views by number"][0], views["a tag Stereo_Mode"][0], one["a tag of one view"])],
         ["unknown", "top and bottom", "multiview", "left_right", None])

    t.eq("HDR10+ a probe lists is lost by its own name alone, by the word of a stream and by that of a frame", {x: lost(side(x)) for x in (
        "HDR10+ Dynamic Metadata (SMPTE 2094-40)", "HDR Dynamic Metadata SMPTE2094-40 (HDR10+)")}, dict.fromkeys(
            ("HDR10+ Dynamic Metadata (SMPTE 2094-40)", "HDR Dynamic Metadata SMPTE2094-40 (HDR10+)"), ["hdr10Plus"]))

    # what no package keeps of a picture and of a file
    seen = {"a crop": (side("Frame Cropping", crop_top=140, crop_bottom=140), "pictureMetadata"), "a sphere": (side("Spherical Mapping", projection="equirectangular"), "pictureMetadata"), "HDR Vivid": (side("HDR Dynamic Metadata CUVA 005.1 2021 (Vivid)"), "pictureMetadata"),
            "the light of a room": (side("Ambient viewing environment"), "pictureMetadata"), "one no one knows": (side("A new thing"), "pictureMetadata"), "one without a name": (film(side_data_list=[{}]), "pictureMetadata"),
            **{f"alpha_mode {v!r}": (film(tags={k: v}), "alpha") for k, v in (("alpha_mode", "1"), ("ALPHA_MODE", 1))}, **{f"pixels {x}": (film(pix_fmt=x, bits_per_raw_sample="8"), "alpha") for x in ("yuva420p", "yuva444p10le", "rgba", "ya8", "pal8", "", None)},
            **{f"{n!r} programmes": (lambda p, n=n: p["format"].update(nb_programs=n), "programs") for n in (2, "x", None)}, "two programmes listed": (lambda p: p.update(programs=[{}, {}]), "programs")}
    plain = {**{x: side(x) for x in ("CPB properties", "Display Matrix")}, **{f"pixels {x}": film(pix_fmt=x) for x in ("yuv420p", "yuvj420p", "nv12", "gray")}, "alpha_mode 0": film(tags={"alpha_mode": "0"}), "one programme": lambda p: p["format"].update(nb_programs=1)}
    coloured = {f"pixels {x}" for x in ("yuva444p10le", "rgba", "pal8", "", None)}  # more colour detail than 4:2:0, or unknown: chroma too
    t.eq("side data of a picture that is on no list, a transparent picture and a file of more than one programme are lost by a name each", {n: lost(p) for n, (p, _) in seen.items()},
         {n: [k] + ["chroma"] * (n in coloured) for n, (_, k) in seen.items()})
    t.eq("nor is side data that is no list read as none", lost(of_source=lambda s, p: p["streams"][0].update(side_data_list={"side_data_type": "CPB properties"})), ["pictureMetadata"])
    t.eq("what every encoder writes is none of them", {n: lost(p) for n, p in plain.items()}, dict.fromkeys(plain, []))
    detailed = ("yuv411p", "yuv422p", "yuv444p", "gbrp")
    t.eq("colour detail that 4:2:0 doesn't hold is lost by its own name", {x: lost(film(pix_fmt=x)) for x in detailed},
         dict.fromkeys(detailed, ["chroma"]))
    deep = {f"pixels {x}": film(pix_fmt=x) for x in ("yuv420p10le", "yuv422p10be", "p010le", "gray10le", "yuv444p12le")}
    t.eq("nor is a deeper one", {n: "alpha" in lost(p, main10) for n, p in deep.items()}, dict.fromkeys(deep, False))

    # a probe that may not say all
    version = lambda v: (lambda s, p: s["probe"].update(version=v))  # noqa: E731
    line = "ffprobe version {} Copyright (c) 2007-2025 the FFmpeg developers".format
    unsure = {"fewer streams than it counts": lambda s, p: p["format"].update(nb_streams=5), "more": lambda s, p: p["format"].update(nb_streams=2), "no count": lambda s, p: p["format"].pop("nb_streams"), "a count that is none": lambda s, p: p["format"].update(nb_streams="3 or so"),
              "an error": lambda s, p: p.update(error={"code": -5, "string": "Input/output error"}), "no word of who wrote it": version(None), "no field for it": lambda s, p: s["probe"].pop("version"), "no block of it": lambda s, p: s.pop("probe"),
              **{f"of {x}": version(line(x)) for x in ("4.4.2-0ubuntu0.22.04.1", "6.1.1-3ubuntu5", "7.0.2", "N-118451-g2b2b0a0", "git-2024-01-01", "7")}, "of another tool": version("avprobe version 12.3"), "a number alone": version("7.1"), "no text": version(7.1)}
    t.eq("a probe that lists other than what it counts, holds an error, or is not known to be of ffprobe 7.1 or later may not say all its file has, and keeps the original: records",
         {n: lost(of_source=f) for n, f in unsure.items()}, dict.fromkeys(unsure, ["records"]))
    sure = {**{f"of {x}": version(line(x)) for x in ("7.1", "7.1.2-0+deb13u1", "n7.1.5-12-g1fdbca85aa-20260731", "8.0", "10.0.1")}, "a count in digits": lambda s, p: p["format"].update(nb_streams="3")}
    t.eq("and one that is lets it go", {n: lost(of_source=f) for n, f in sure.items()}, dict.fromkeys(sure, []))
    older = lambda s, p: (version(line("6.0"))(s, p), p["streams"][1]["tags"].update(title="Dolby Digital Plus Atmos"))  # noqa: E731
    t.eq("object sound such an older one tells by a title alone keeps it so", lost(sound("eac3"), None, older), ["records"])
    t.eq("no person's answer lets that go", "records" in rec.NEVER_ACCEPTED, True)

    # the shape of a picture whose samples are square
    disc = dict(width=720, height=576)
    shapes = {"samples of 64:45": (None, top(sampleAspectRatio="64:45")), "twice as high": (None, top(height=1600)), "twice as wide": (None, top(width=3840)), "8 px wider": (None, top(width=1928)), "8 px higher": (None, top(height=808)),
              "narrow samples kept, higher": (film(width=720, height=480, sample_aspect_ratio="8:9"), top(width=720, height=500, sampleAspectRatio="8:9")), "no height": (film(height=0), None),
              **{f"samples of {r}, shown as 16:9": (film(**disc, sample_aspect_ratio=r, display_aspect_ratio="16:9"), top(**disc)) for r in ("0:1", "1:1", "N/A", None)}, "shown as no one can read": (film(display_aspect_ratio="wide"), None),
              "shown 3 px wider": (film(display_aspect_ratio="1923:800"), None)}
    alike = {"twice the size": (None, top(width=3840, height=1600)), "an odd height made even": (film(width=1916, height=797), top(width=1916, height=798)), "an odd width": (film(width=853, height=480), top(width=854, height=480)), "both": (film(width=321, height=181), top(width=322, height=182)),
             "shown as it is": (film(display_aspect_ratio="12:5"), None), "no word of how": (film(display_aspect_ratio="N/A"), None), "a disc's, shown as its samples say": (film(**disc, sample_aspect_ratio="64:45", display_aspect_ratio="16:9"), top(**disc, sampleAspectRatio="64:45")),
             "2 px of rounding": (film(display_aspect_ratio="1921:800"), None)}
    t.eq("a picture of square samples whose package has another shape, or that its probe says is shown in another than its size makes, is lost as one of others is: maxVideoWidth",
         {n: [k for k in lost(p, m) if k != "maxVideoHeight"] for n, (p, m) in shapes.items()}, dict.fromkeys(shapes, ["maxVideoWidth"]))
    t.eq("and one of its own shape goes, a side rounded to an even number too", {n: lost(p, m) for n, (p, m) in alike.items()}, dict.fromkeys(alike, []))


def test_variable_rate_and_colour(t):
    """A variable rate and colour detail (record logic 19). Where the probe's r_frame_rate is above its avg_frame_rate the top
    rendition has that rate, or frameRate is named; an original whose picture has more colour detail than 4:2:0, or whose
    pix_fmt doesn't say, is named chroma. A scan made before this still counts."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])

    def lost(of_probe=None, of_manifest=None, of_source=None, scanned=()):
        source, probe, package = whole_title(rec, of_probe, of_manifest, scanned)
        if of_source:
            of_source(source)
        said = [gate_of(m, source, probe, package) for m in readers]
        return said[0] if said == [said[0]] * len(readers) else said
    film, top = lambda **kw: (lambda p: p["streams"][0].update(kw)), lambda **kw: (lambda m: m["renditions"]["video"][0].update(kw))  # noqa: E731

    def rated(avg, r, packaged, codec="h264", container=None):
        """What is named of a title of 1000 s whose probe gives avg_frame_rate avg and r_frame_rate r (None: none), its top
        rendition of packaged frames a second, and the read-through of its frames at the average. container: the probe's
        format_name, where it isn't the Matroska of the other titles."""
        rate = r if avg == "0/0" else avg
        num, den = (int(x) for x in rate.split("/"))

        def of_probe(p):
            p["streams"][0].update(avg_frame_rate=avg, r_frame_rate=r, codec_name=codec)
            if container:
                p["format"]["format_name"] = container
            if r is None:
                del p["streams"][0]["r_frame_rate"]

        pictures = round(1000 * num / den)

        def of_manifest(m):
            m["scan"] = proven(packets=pictures, codec=codec, more={"frameRate": rate})["scan"]
            top(frameRate=packaged, pictures=round(1000 * rec.rate_of(packaged)))(m)
        return lost(of_probe, of_manifest, scanned={"packets": pictures})

    def check(what, cases, want):
        t.eq(what, {n: rated(*c) for n, c in cases.items()}, dict.fromkeys(cases, want))

    check("where r_frame_rate is above the average, a package below it keeps the original: frameRate", {
        "50 then 25, at the average": ("5000/133", "50/1", "5000/133"), "50 and 25, packaged at 25": ("25/1", "50/1", "25/1"),
        "between the two": ("25/1", "50/1", "40/1"), "just below r_frame_rate": ("25/1", "50/1", "49.99"),
        "one picture of 1500 dropped, at the average": ("1499/60", "25/1", "1499/60")}, ["frameRate"])
    check("one at r_frame_rate goes, within the rounding", {
        "at r_frame_rate": ("5000/133", "50/1", "50/1"), "over an average of 25": ("25/1", "50/1", "50/1"),
        "a rounding below": ("25/1", "50/1", "49.996"), "a rounding above": ("25/1", "50/1", "50.004"),
        "a dropped picture, packaged at 25": ("1499/60", "25/1", "25/1")}, [])
    check("and one above r_frame_rate is above the original's", {
        "just above": ("25/1", "50/1", "50.01"), "twice as fast": ("25/1", "50/1", "100/1")}, ["frameRate"])
    check("an r_frame_rate within the rounding of the average is not above it: the package is held to the average", {
        "r a rounding above": ("25/1", "25002/1000", "24.998"), "the same number": ("24000/1001", "24000/1001", "23.976"),
        "r a rounding below": ("25/1", "24998/1000", "25/1"), "no average, so r_frame_rate alone": ("0/0", "25/1", "25/1")}, [])
    check("one more than the rounding above it is", {"r above": ("25/1", "25003/1000", "25/1")}, ["frameRate"])
    # an r_frame_rate below the average: ffprobe takes it from the start of a file, so one that gets faster later has it
    check("an r_frame_rate below the average keeps the original too: its pictures come faster somewhere", {
        "25, then 50": ("125/4", "25/1", "125/4"), "packaged at r_frame_rate": ("125/4", "25/1", "25/1"),
        "24, then 30": ("27/1", "24/1", "27/1"), "r below the average": ("25/1", "24/1", "25/1")}, ["frameRate"])

    def paced(avg, r, seconds, packaged=None):
        """Whether each copy names frameRate for a picture of avg_frame_rate avg and r_frame_rate r that lasts seconds (None:
        its probe says no duration), its package at packaged, the average where that is None."""
        picture = {"codec_type": "video", "codec_name": "h264", "avg_frame_rate": avg, "r_frame_rate": r}
        if seconds is not None:
            picture["duration"] = seconds
        probe = {"format": {"format_name": rec.CHAPTER_CONTAINER}, "streams": [picture]}
        package = {"renditions": {"video": [{"frameRate": packaged or avg}]}}
        said = ["frameRate" in m.picture_lost(probe, package) for m in readers]
        return said[0] if said == [said[0]] * len(readers) else said

    one = {"a last picture of 0.04 of one's time, 25 for 2 s": ("160000/6277", "25/1", "1.961563"),
           "times rounded to milliseconds, 23.976 for 1 s": ("24/1", "24000/1001", "1.000000"),
           "a last picture of no time at all": ("1250/49", "25/1", "1.960000"),
           "one picture over, exactly": ("51/2", "25/1", "2.000000")}
    t.eq("a file that has no more than one picture more than r_frame_rate holds in its length goes",
         {n: paced(*c) for n, c in one.items()}, dict.fromkeys(one, False))
    more = {"a little over one picture": ("2552/100", "25/1", "2.000000"), "25 for 60 s, then 50 for 20 s": ("125/4", "25/1", "80.000000"),
            "24 for 60 s, then 30 for 60 s": ("27/1", "24/1", "120.000000"), "25 for 60 s, then 50 for 1 s": ("1550/61", "25/1", "61.000000"),
            "packaged at r_frame_rate": ("125/4", "25/1", "80.000000", "25/1")}
    t.eq("one that has more is named, whatever its package's rate", {n: paced(*c) for n, c in more.items()},
         dict.fromkeys(more, True))
    untold = {n: ("24/1", "24000/1001", d) for n, d in {"none": None, "N/A": "N/A", "nothing": "0.000000", "below nothing": "-1.000000",
                                                        "not a number": "nan", "true": True}.items()}
    t.eq("nor does one go whose probe doesn't say how long its picture is", {n: paced(*c) for n, c in untold.items()},
         dict.fromkeys(untold, True))
    check("a probe that doesn't say r_frame_rate doesn't tell that the rate is one: frameRate", {
        n: ("25/1", r, "25/1") for n, r in {"none": None, "0/0": "0/0", "a number alone": "25", "a word": "fast", "empty": "",
                                             "not a text": 25, "below one a second": "1/2"}.items()}, ["frameRate"])
    streams = ("mpegts", "mpeg")
    t.eq("MPEG-1 of one rate in a transport or a program stream has an r_frame_rate of twice it, the rate of its fields",
         {f"{x} {c}": "frameRate" in rated(x, r, x, "mpeg1video", c) for c in streams
          for x, r in (("24000/1001", "48000/1001"), ("25/1", "50/1"), ("30000/1001", "60000/1001"))},
         {f"{x} {c}": False for c in streams for x in ("24000/1001", "25/1", "30000/1001")})
    check("and goes at its rate", {"MPEG-1": ("25/1", "50/1", "25/1", "mpeg1video", "mpegts")}, [])
    check("twice within the rounding", {"MPEG-1": ("25/1", "50004/1000", "25/1", "mpeg1video", "mpegts")}, [])
    check("no other r_frame_rate of MPEG-1 is that, and neither is a package at twice the rate", {
        n: (*c, "mpeg1video", "mpegts") for n, c in {
            "a little under twice": ("25/1", "49/1", "25/1"), "a little over twice": ("25/1", "50015/1000", "25/1"),
            "four times": ("25/1", "100/1", "25/1"), "50 then 25": ("5000/133", "50/1", "5000/133"),
            "half again": ("25/1", "75/2", "25/1"), "packaged at its fields' rate": ("25/1", "50/1", "50/1"),
            "three roundings under twice": ("25/1", "49992/1000", "25/1"), "three roundings over twice": ("25/1", "50008/1000", "25/1")}.items()},
        ["frameRate"])
    t.eq("twice the average of MPEG-1 is one rate in no other container",
         {c: "frameRate" in rated("25/1", "50/1", "25/1", "mpeg1video", c) for c in (rec.CONTAINERS[0], rec.CONTAINERS[1], "avi")},
         dict.fromkeys((rec.CONTAINERS[0], rec.CONTAINERS[1], "avi"), True))
    check("nor is twice the average of another codec", {c: ("25/1", "50/1", "25/1", c, "mpegts") for c in ("h264", "hevc", "mpeg2video", "av1")},
          ["frameRate"])
    source, probe, package = whole_title(rec, film(r_frame_rate="50/1"))
    why = rec.version_gate(version_of((source, probe)), [source], package, None, [package], [probe], [[]]).get("frameRate") or ""
    t.ok("why names both rates", "25/1" in why and "50/1" in why, why)

    # colour detail, by the original's pix_fmt: no record of a package says its own, and every encode is 4:2:0
    held = ("yuv420p", "yuvj420p", "yuv420p9le", "yuv420p10le", "yuv420p10be", "yuv420p12le", "yuv420p16le", "nv12", "nv21", "p010le",
            "p012le", "p016le", "gray", "gray9le", "gray10le", "gray12be", "gray16le")
    t.eq("a picture of 4:2:0, or of grey, loses no colour detail in 4:2:0",
         {x: "chroma" in lost(film(pix_fmt=x)) for x in held}, dict.fromkeys(held, False))
    t.eq("nor do those with transparency, which is named by itself", [lost(film(pix_fmt=x, bits_per_raw_sample="8")) for x in ("yuva420p", "ya8")],
         [["alpha"]] * 2)
    more = ("yuv422p", "yuvj422p", "yuv444p", "yuvj444p", "yuv440p", "yuvj440p", "yuv411p", "yuvj411p", "yuv410p", "yuyv422", "uyvy422",
            "nv16", "nv24", "gbrp", "rgb24", "bgr24")
    t.eq("one of more colour detail than 4:2:0 keeps the original by a name of its own: chroma",
         {x: lost(film(pix_fmt=x)) for x in more}, dict.fromkeys(more, ["chroma"]))
    deep = ("yuv422p10le", "yuv422p12be", "yuv444p10le", "yuv444p12le", "p210le", "p410le", "nv20le", "gbrp10le", "rgb48le", "x2rgb10le")
    t.eq("of any depth", {x: "chroma" in lost(film(pix_fmt=x)) for x in deep}, dict.fromkeys(deep, True))
    unknown = {"empty": "", "null": None, "unknown": "unknown", "a new one": "yuv420q", "one that only begins as 4:2:0": "yuv420p_new",
               "one that only ends as it": "xyuv420p", "a number": 420, "a list": ["yuv420p"]}
    t.eq("a pix_fmt that is not known may be of more", {n: "chroma" in lost(film(pix_fmt=x)) for n, x in unknown.items()},
         dict.fromkeys(unknown, True))
    t.eq("and so may none at all", "chroma" in lost(lambda p: p["streams"][0].pop("pix_fmt")), True)
    t.eq("no word of the package's codec says otherwise, nor one of a profile that may hold 4:4:4",
         lost(film(pix_fmt="yuv444p"), top(codec="hev1.4.10.L120.B0")), ["chroma"])
    t.eq("a person may accept it, and frameRate, by every copy of the gate",
         [[x for x in ("chroma", "frameRate") if x in m.NEVER_ACCEPTED] for m in readers], [[]] * len(readers))

    # a scan of form 4 as record logic 17 to 19 wrote one, in a source record: it counted no line, and says no start
    stored = {"form": 4, "codec": "h264", "complete": True, "packets": 25000, "span": {"start": 0.0, "end": 1000.0},
              "captions": False, "hdr10plus": False, "sizeBytes": ORIGINAL["sizeBytes"], "qh1": ORIGINAL["fixity"]["qh1"],
              "sha256": WHOLE, "endsAt": ORIGINAL["sizeBytes"], "chapters": 0,
              "firstFrame": {"primaries": None, "transfer": "bt709", "matrix": None, "sideData": []}}
    kept = lambda s: next(x for x in s["streams"] if x["type"] == "video").update(captionScan=copy.deepcopy(stored))  # noqa: E731
    t.eq("a scan stored before record logic 20 counts as no scan: its title is held by its captions, until one of the plan's form is made, and by the names of "
         "a variable rate or of 4:4:4",
         [lost(of_source=kept), lost(film(r_frame_rate="50/1"), of_source=kept), lost(film(pix_fmt="yuv444p"), of_source=kept)],
         [["closedCaptions"], ["closedCaptions", "frameRate"], ["chroma", "closedCaptions"]])


def test_starts_pictures_and_lines(t):
    """Where a sound starts, how many pictures a package has and how many lines its subtitles have (record logic 20), each held to the
    original: what is missing is named, what neither side says is, and a whole package goes, with what an ordinary one leaves."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])

    def alike(ask):
        said = [ask(m) for m in readers]
        return said[0] if said == [said[0]] * len(readers) else said

    def lost(of_probe=None, of_manifest=None, of_record=None, scanned=(), of_source=None, reads=()):
        source, probe, package = whole_title(rec, of_probe, of_manifest, scanned)
        for change, doc in ((of_record, package), (of_source, source)):
            if change:
                change(doc)
        return alike(lambda m: gate_of(m, source, probe, package, reads))
    ren = lambda kind, n=0, **kw: (lambda k: k["renditions"][kind][n].update(kw))  # noqa: E731
    both = lambda *changes: (lambda x: [c(x) for c in changes if c])  # noqa: E731
    without = lambda kind, key: (lambda k: k["renditions"][kind][0].pop(key))  # noqa: E731

    # ---- where a sound starts
    late = lambda at, picture="0.000000": (lambda p: (p["streams"][1].update(start_time=at), p["streams"][0].update(start_time=picture)))  # noqa: E731
    six = lambda **kw: both(lambda k: k["renditions"].update(audioSurround=[dict(k["renditions"]["audio"][0], id="s0", dir="hls/s0", channels=6)]), ren("audioSurround", **kw))  # noqa: E731
    held = {"half a second late, packaged from 0": (late("0.500000"), ren("audio", startMs=0)), "from 0, half a second late in the package": (None, ren("audio", startMs=500)),
            "half a second early in the package": (None, ren("audio", startMs=-500)), "51 ms late": (None, ren("audio", startMs=51)), "51 ms early": (None, ren("audio", startMs=-51)),
            "the picture 80 ms late, the delay of its reordered pictures": (None, ren("video", startMs=80)),
            "no word of the sound": (None, without("audio", "startMs")), "no word of the picture": (None, without("video", "startMs")), "null": (None, ren("audio", startMs=None)),
            "true": (None, ren("audio", startMs=False)), "a text": (None, ren("audio", startMs="0")), "a broken number": (None, ren("audio", startMs=0.0)),
            "more than a count holds": (None, both(ren("audio", startMs=1 << 63), ren("video", startMs=1 << 63))),
            "a scan that doesn't say it": (late(None), None), "nor of its picture, though the file's is there": (lambda p: p["streams"][0].pop("start_time"), None)}
    t.eq("a sound that starts earlier or later against the picture than in the original, by more than 50 ms, keeps it, and so does one of which either side doesn't say it: soundStart",
         {n: lost(p, of_record=k) for n, (p, k) in held.items()}, dict.fromkeys(held, ["soundStart"]))
    goes = {"where it was": (None, None), "half a second late in both": (late("0.500000"), None), "50 ms late": (None, ren("audio", startMs=50)), "50 ms early": (None, ren("audio", startMs=-50)),
            "a package whose clock starts elsewhere": (None, both(ren("audio", startMs=5000), ren("video", startMs=5000))),
            "a lower rung that says nothing": (None, lambda k: k["renditions"]["video"].append({x: v for x, v in k["renditions"]["video"][0].items() if x not in ("startMs", "pictures")}))}
    t.eq("a whole one goes: where the sound starts against the picture is asked, not what either clock says, and 50 ms are what a codec and a rounding leave",
         {n: lost(p, of_record=k) for n, (p, k) in goes.items()}, dict.fromkeys(goes, []))
    two = {rate: round(2000 / rate) for rate in (24, 25, 30000 / 1001, 50, 60)}  # what two reordered pictures delay the first by, in ms
    t.eq("whether the delay of two B pictures, counted on one side alone, is seen goes by the rate: up to 29.97 pictures a second it is more than 50 ms, from 50 on it is less",
         {ms: lost(of_record=ren("video", startMs=ms)) for ms in two.values()}, {83: ["soundStart"], 80: ["soundStart"], 67: ["soundStart"], 40: [], 33: []})
    # a clock of 1.4 s moves the plan's span, which the made-up windows are not of: soundStart alone is looked at
    t.eq("so does one of a transport stream, whose clock starts at 1.4 s", [
        "soundStart" in lost(late("1.394667", "1.400000"), of_record=ren("audio", startMs=x), scanned={"span": {"start": 1.4, "end": 1001.4}}) for x in (-5, 1395)], [False, True])
    t.eq("the companion of more channels is held to it as well", [lost(of_manifest=six(startMs=x)) for x in (0, 500)], [[], ["soundStart"]])
    # the samples a codec put in front of a sound, by the file (samples, rate): its first packet lies so far before the picture, and a package has the sound
    # there or behind them, by the release of ffmpeg that made it
    codecs = {"AAC 48 kHz": (1024, 48000), "AAC 24 kHz": (1024, 24000), "HE-AAC 48 kHz": (2112, 48000), "AC-3 and E-AC-3 48 kHz": (256, 48000), "HE-AAC 24 kHz": (2112, 24000)}
    primed = lambda n, rate, at=0.0: (lambda p: p["streams"][1].update(start_time=f"{at - n / rate:.3f}", initial_padding=n, sample_rate=str(rate)))  # noqa: E731
    moved = lambda n, rate, off, at=0.0: [lost(primed(n, rate, at), ren("audio", startMs=round(x * 1000) + off)) for x in (at - n / rate, at)]  # noqa: E731
    t.eq("a right package goes whether the samples a codec put before the sound are heard in it or left out, a sound 0.5 s behind the picture too, and one moved by 60 ms either way is named by both",
         {(c, off, at): moved(*codecs[c], off, at) for c in ("AAC 48 kHz", "AAC 24 kHz", "HE-AAC 48 kHz") for off in (0, 60, -60) for at in (0.0, 0.5)},
         {(c, off, at): [["soundStart"] if off else []] * 2 for c in ("AAC 48 kHz", "AAC 24 kHz", "HE-AAC 48 kHz") for off in (0, 60, -60) for at in (0.0, 0.5)})
    t.eq("88 ms of them, HE-AAC's at 24 kHz, are more than both readings leave: a right package keeps its original", moved(*codecs["HE-AAC 24 kHz"], 0), [["soundStart"]] * 2)

    def leaves(n, rate):
        """From where to where a package may start the sound, in ms against its place behind the n samples, for its original to go; None where they aren't one run."""
        source, probe, package = whole_title(rec, primed(n, rate))
        told = rec.starts_told([film(source)["captionScan"]])
        goes_ = [x for x in range(-160, 161) if alike(lambda m, x=x: m.sound_shifted([probe], changed(package, ren("audio", startMs=x)), told)) is None]
        return (goes_[0], goes_[-1]) if goes_ == list(range(goes_[0], goes_[-1] + 1)) else None
    film = lambda s: next(x for x in s["streams"] if x["type"] == "video")  # noqa: E731
    offsets = {n: leaves(*x) for n, x in {**codecs, "none": (0, 48000)}.items()}
    t.eq("so a sound may be 50 ms early against its place behind those samples, and late by what they leave of 50", offsets, {
        "AAC 48 kHz": (-50, 29), "AAC 24 kHz": (-50, 7), "HE-AAC 48 kHz": (-50, 6), "AC-3 and E-AC-3 48 kHz": (-50, 45), "HE-AAC 24 kHz": (-50, -38), "none": (-50, 50)})
    with open(os.path.join(TOOLS, "..", "README.md"), encoding="utf-8") as f:
        rows_ = re.findall(r"^\| ([^|]+) \| \d+ ms \| (-?\d+) to (-?\d+) ms \|", f.read(), re.M)
    t.eq("and the README's table of them says the same", {n: (int(a), int(b)) for n, a, b in rows_}, offsets)
    # what a probe may have filled in: of a file of a high rate it reads no packet of the sound, and gives it the file's start
    begun = lambda *at: {"starts": [{"index": i, "at": x, "priming": next(iter(p), 0.0)} for i, x, *p in at]}  # noqa: E731
    half = begun((0, 0.0), (1, 0.5))
    t.eq("the scan of its packets says where a sound starts, and never the probe, which gives one that starts behind what it read the start of the file: a package of that start keeps the original, "
         "and the right one lets it go", [lost(late("0.000000"), of_record=ren("audio", startMs=x), scanned=half) for x in (0, 500)], [["soundStart"], []])
    untold = {"the sound left out": begun((0, 0.0)), "the picture left out": begun((1, 0.0)), "both": begun(), "null": begun((0, 0.0), (1, None)), "the picture null": begun((0, None), (1, 0.0)),
              "the samples before the sound null": begun((0, 0.0), (1, 0.0, None))}
    t.eq("a start the scan leaves out, or can't tell, is not known, whatever the probe says", {n: lost(scanned=x) for n, x in untold.items()}, dict.fromkeys(untold, ["soundStart"]))
    source, probe, package = whole_title(rec)
    again = lambda **kw: [{"windows": film(source)["captionWindows"], "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF, "scan": dict(film(source)["captionScan"], **kw)}]  # noqa: E731
    t.eq("a sound has to be in step by every scan of the file there is, the record's and a deletion's own", [
        lost(scanned=a, reads=again(**b)) for a, b in ((begun((0, 0), (1, 0)), begun((0, 0), (1, 0))), ({}, half), (half, begun((0, 0.0), (1, 0.0))), ({}, begun((0, 0.0), (1, 0.04))), ({}, begun((0, 0.0), (1, 0.0, None))))],
         [[], ["soundStart"], ["soundStart"], [], ["soundStart"]])
    broken = {"no list": {}, "null": None, "a stream twice": begun((0, 0.0), (0, 0.0))["starts"], "an entry more": [{"index": 0, "at": 0.0, "priming": 0.0, "codec": "aac"}], "one less": [{"index": 0, "priming": 0.0}],
              "nothing of the samples before it": [{"index": 0, "at": 0.0}], "those below 0": begun((0, 0.0, -0.021))["starts"], "those as a text": begun((0, 0.0, "0.021"))["starts"],
              "a time as a text": begun((0, "0.0"))["starts"], "one that is no number": begun((0, float("nan")))["starts"], "true": begun((0, True))["starts"], "an index below 0": begun((-1, 0.0))["starts"], "no entry": [None]}
    t.eq("a scan whose starts can't be read is none at all: the original's captions are not known", {n: "closedCaptions" in lost(of_source=lambda s, x=x: film(s)["captionScan"].update(starts=x)) for n, x in broken.items()},
         dict.fromkeys(broken, True))
    bare = lambda s: (film(s).pop("captionScan"), film(s).pop("captionSignature"))  # noqa: E731
    t.eq("where no scan of its packets is known the original is kept by its captions, and of the starts only one the package doesn't give is named",
         [[k for k in lost(of_record=c, of_source=bare) if k != "records"] for c in (ren("audio", startMs=500), ren("audio", startMs=None))], [["closedCaptions"], ["closedCaptions", "soundStart"]])
    t.eq("the reason says which side doesn't tell it", [rec.version_gate(version_of((source, probe)), [changed(source, lambda s, x=x: film(s)["captionScan"].update(x))], k, None, [package], [probe], [[]]).get("soundStart")
                                                       for k, x in ((package, begun((0, 0.0))), (changed(package, ren("audio", startMs=None)), {}))],
         ["where sound 1 starts in the original, or its picture, is not told by the scan of its packets", "its package does not say where its picture and its sound 1 start (startMs 0 and None)"])
    t.eq("and names those samples where the original has some, heard or left out, whichever of the two is further off", [
        alike(lambda m, x=x: m.sound_shifted([probe], changed(package, ren("audio", startMs=x)), m.starts_told([begun((0, 0.0), (1, -0.021, 0.021))]))) for x in (39, -81)],
         ["sound 1 starts 60 ms later against the picture than in the original, where the 21 ms its codec put in front of it are heard",
          "sound 1 starts 81 ms earlier against the picture than in the original, where the 21 ms its codec put in front of it are left out"])
    mute = lambda p: p["streams"].pop(1)  # noqa: E731
    t.eq("an original without a sound asks nothing of the start", lost(mute, lambda m: (m["renditions"].update(audio=[]), m["renditions"]["video"][0].update(startMs=None))), [])

    # ---- how many pictures
    top = lambda **kw: ren("video", **kw)  # noqa: E731
    fewer = {"40 s of them missing inside": 24000, "three": 24997, "all": 0, "no number": None, "a text": "25000", "true": True, "below 0": -1, "twice as many": 50000, "more than its length holds": 25016}
    t.eq("a package that lacks pictures of the original, says none or more than its length holds keeps it: pictures",
         {n: lost(of_record=top(pictures=x)) for n, x in fewer.items()}, dict.fromkeys(fewer, ["pictures"]))
    t.eq("and so does one that leaves the number out", lost(of_record=without("video", "pictures")), ["pictures"])
    t.eq("one more or less at either end, and those that fill a gap of the tolerance, are a whole film's", {n: lost(of_record=top(pictures=n)) for n in (24998, 24999, 25001, 25015)},
         dict.fromkeys((24998, 24999, 25001, 25015), []))
    led = lambda m: m.update(scan=proven(leading=4, frames=24996)["scan"])  # noqa: E731
    t.eq("the leading pictures of the stream, which no decoder gives, are not missed, and no other is", [lost(None, led, top(pictures=n)) for n in (24994, 24993)], [[], ["pictures"]])
    slower = lambda n: both(top(frameRate="25/2", pictures=n))  # noqa: E731
    t.eq("a package of half the rate has half of them: the rate is named, which a person may accept, and more that are missing are named beside it",
         [lost(of_record=slower(n)) for n in (12500, 12498, 12497)], [["frameRate"], ["frameRate"], ["frameRate", "pictures"]])
    source, probe, package = whole_title(rec)
    unread = changed(package, lambda k: (k.pop("scan"), k["essence"].pop("scan"), k.update(sourceIds=[source["sourceId"]])))
    fewer_unread = changed(unread, top(pictures=24000))
    t.eq("the count is held to the read-through of any package of the title that proves the original; where none does the original is kept by its fields, and only a number that is missing is named",
         [alike(lambda m, k=k, of=of: gate_of(m, source, probe, k, packages=of)) for k, of in (
             (unread, [unread, package]), (fewer_unread, [fewer_unread, package]), (fewer_unread, [fewer_unread]), (changed(unread, without("video", "pictures")), [unread]))],
         [[], ["pictures"], ["interlaced"], ["interlaced", "pictures"]])

    # ---- how many lines
    line = lambda **kw: (lambda k: k["subtitles"][0].update(kw))  # noqa: E731
    counted = lambda *events: {"subtitles": [{"index": i, "events": n} for i, n in events]}  # noqa: E731
    text = {"an empty one": line(cues=0), "a line less": line(cues=899), "no number": line(cues=None), "no word of the empty ones": line(emptyCues=None), "a text": line(cues="900"),
            "true": line(cues=True), "every line without its text": line(emptyCues=900), "19 of 900 without": line(emptyCues=19)}
    t.eq("a subtitle with fewer lines than its stream, with too many that have no text, or that doesn't say it is named by its stream: subtitleCues",
         {n: lost(of_record=c) for n, c in text.items()}, dict.fromkeys(text, ["subtitleCues:2"]))
    whole = {"split lines": (line(cues=1000), {}), "18 of 900 without a text": (line(emptyCues=18), ()), "a forced one of three lines, two without": (line(cues=3, emptyCues=2), counted((2, 3))),
             "a stream without a line, which asks for no number": (line(cues=None, emptyCues=None), counted((2, 0)))}
    t.eq("a whole one goes: a line split in two, a few without text, a forced track of a few lines, a stream that has none", {n: lost(of_record=c, scanned=s) for n, (c, s) in whole.items()}, dict.fromkeys(whole, []))
    short = {"a forced one of one line, without its text": (line(cues=1, emptyCues=1), counted((2, 1))), "of three lines, all three": (line(cues=3, emptyCues=3), counted((2, 3))),
             "a stream no scan counted": (None, counted()), "one whose packets don't tell it": (None, counted((2, None))), "another stream counted": (None, counted((3, 900)))}
    t.eq("but not one that has no text at all, nor one whose lines the scan of the original didn't count", {n: lost(of_record=c, scanned=s) for n, (c, s) in short.items()}, dict.fromkeys(short, ["subtitleCues:2"]))
    codec = lambda name: (lambda p: p["streams"][2].update(codec_name=name))  # noqa: E731
    pgs = lambda **kw: both(lambda m: m["subtitles"][0].update(format="pgs", path="subs/0.sup"), line(**kw))  # noqa: E731
    t.eq("a subtitle of pictures counts its pictures and what clears them, as its stream does, and has none without text",
         [lost(codec("hdmv_pgs_subtitle"), pgs(cues=n, emptyCues=None)) for n in (900, 899, None)], [[], ["subtitleCues:2"], ["subtitleCues:2"]])
    script = lambda **kw: both(line(cues=0, emptyCues=0), lambda k: (k["subtitles"][0].update(styled=dict({"path": "subs/0.ass", "format": "ass", "emptyCues": 0}, **kw)), k["essence"].update(styledSubtitles=True)))  # noqa: E731
    t.eq("of a styled one the script is asked, and the text made from it is not; where no script is kept, that is",
         [lost(codec("ass"), of_record=script(cues=n)) for n in (900, 899, None)] + [lost(codec("ass"), line(cues=n)) for n in (900, 899)],
         [[], ["subtitleCues:2"], ["subtitleCues:2"], ["styledSubtitle:2", "styledSubtitles"], ["styledSubtitle:2", "styledSubtitles", "subtitleCues:2"]])
    empties = {900: ["subtitleCues:2"], 19: ["subtitleCues:2"], 18: [], None: ["subtitleCues:2"], "0": ["subtitleCues:2"]}
    t.eq("and it is held to what its lines show as any text is, whatever its text copy says: a script whose lines are all empty, one with more than 2 % of them and one that doesn't say it are named",
         {n: lost(codec("ass"), of_record=both(script(cues=900, emptyCues=n), line(cues=900, emptyCues=0))) for n in empties}, empties)
    t.eq("a script of one line that is empty is one without any, and of three two may be", [
        lost(codec("ass"), of_record=script(cues=n, emptyCues=x), scanned=counted((2, n))) for n, x in ((1, 1), (3, 3), (3, 2))], [["subtitleCues:2"], ["subtitleCues:2"], []])
    twice = lambda *cues: (lambda m: (m["subtitles"][0].update(cues=cues[0]), m["subtitles"].append(dict(m["subtitles"][0], id="s1", path="subs/1.vtt", cues=cues[1]))))  # noqa: E731
    t.eq("one whole rendition of a stream is enough, whichever it is", [lost(of_manifest=twice(*c)) for c in ((899, 900), (900, 0), (899, 0))], [[], [], ["subtitleCues:2"]])
    picture = lambda s: next(x for x in s["streams"] if x["type"] == "video")  # noqa: E731
    unscanned = lambda s: (picture(s).pop("captionScan"), picture(s).pop("captionSignature"))  # noqa: E731
    t.eq("where no scan of the original's packets is known its captions keep it, and of the lines only a number that is missing is named",
         [[k for k in lost(of_record=c, of_source=unscanned) if k != "records"] for c in (line(cues=0), line(cues=None))], [["closedCaptions"], ["closedCaptions", "subtitleCues:2"]])
    read = lambda n: [{"windows": picture(source)["captionWindows"], "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF,  # noqa: E731
                       "scan": dict(picture(source)["captionScan"], **counted((2, n)))}]
    uncounted = lambda s: picture(s)["captionScan"].update(subtitles=[])  # noqa: E731
    t.eq("a deletion's own scan counts them where the record's left the stream out, and the larger of two counts holds", [lost(of_source=uncounted, reads=read(900)), lost(reads=read(901)), lost(reads=read(899))],
         [[], ["subtitleCues:2"], []])
    t.eq("a person may accept a line that is lost, and neither of the other two", [[k in m.NEVER_ACCEPTED for k in ("subtitleCues", "subtitleCues:2", "soundStart", "pictures")] for m in readers],
         [[False, False, True, True]] * len(readers))
    unknown = {"no list": {}, "a stream twice": counted((2, 9), (2, 9))["subtitles"], "an entry more": [{"index": 2, "events": 9, "codec": "ass"}], "one less": [{"index": 2}],
               "a count below 0": counted((2, -1))["subtitles"], "a count as a text": counted((2, "9"))["subtitles"], "an index as a list": [{"index": [2], "events": 9}], "no entry": [None]}
    t.eq("a scan whose count of the lines can't be read is none at all: the original's captions are not known",
         {n: "closedCaptions" in lost(of_source=lambda s, x=x: picture(s)["captionScan"].update(subtitles=x)) for n, x in unknown.items()}, dict.fromkeys(unknown, True))

    # several originals: the pictures and the lines of all of them
    ids = [source["sourceId"], source["sourceId"][:-1] + "2"]
    second = changed(source, lambda s: s.update(sourceId=ids[1]))

    def joined(pictures=50000, cues=1800, of=ids):
        k = changed(package, lambda k: (k.update(durationMs=2000000, sourceIds=ids), [x.update(durationMs=2000000, sourceIds=ids) for x in k["renditions"]["audio"]],
                                        k["renditions"]["video"][0].update(durationMs=2000000, pictures=pictures), k["subtitles"][0].update(cues=cues, sourceIds=of)))
        return alike(lambda m: sorted(set(m.version_gate(version_of((source, probe), (second, probe)), [source, second], k, None, [k], [probe, probe], [[], []])) - {"soundStart"}))
    t.eq("a package of two originals has the pictures and the lines of both, two pictures for the ends of each, a subtitle of one those of that one",
         [joined(), joined(pictures=49996), joined(pictures=49995), joined(cues=1799), joined(cues=900, of=ids[:1])],
         [[], [], ["pictures"], [f"subtitleCues:{i}:2" for i in ids], [f"subtitleTrack:{ids[1]}:2"]])

    why = lambda **kw: rec.version_gate(version_of((source, probe)), [source], changed(package, both(*kw.pop("of"))), None, [package], [probe], [[]])  # noqa: E731
    said = why(of=(ren("audio", startMs=500), top(pictures=24000), line(cues=0)))
    t.eq("each says what a person needs to know, in numbers", said, {
        "soundStart": "sound 1 starts 500 ms later against the picture than in the original", "pictures": "its top video rendition has 24000 pictures, the original 25000",
        "subtitleCues:2": "its subtitle of stream 2 has 0 lines, the original 900"})

    # ---- what the records keep of a manifest's numbers
    entry = {"startMs": -21, "pictures": 9, "cues": 7, "emptyCues": 0, "styled": {"path": "a.ass", "format": "ass", "cues": 6, "emptyCues": 1}}
    kept = lambda e: [{k: v for k, v in r.items() if k in ("startMs", "pictures", "cues", "emptyCues", "styled")} for r in (  # noqa: E731
        rec.video_rendition(e), rec.audio_rendition(e, 0), rec.subtitle_rendition(e, 0))]
    none = [dict.fromkeys(("startMs", "pictures", "cues", "emptyCues"), x) for x in (None, "9", 9.5, True)] + [{}]
    t.eq("a package's record keeps the numbers its manifest gives, each where it belongs, and none that is no whole number; a start alone may lie below 0",
         [kept(entry), *(kept(x) for x in none), kept({"startMs": -1, "pictures": -1, "cues": -1, "emptyCues": -1})],
         [[{"startMs": -21, "pictures": 9}, {"startMs": -21}, {"cues": 7, "emptyCues": 0, "styled": entry["styled"]}], *[[{}, {}, {}]] * 5, [{"startMs": -1}, {"startMs": -1}, {}]])

    # ---- how the scan counts them
    with tempfile.TemporaryDirectory() as tmp:
        at = lambda name: os.path.join(tmp, name)  # noqa: E731
        os.mkdir(at("bin"))
        path = os.environ["PATH"]
        streams = [{"index": 1, "codec_name": "subrip"}, {"index": 12, "codec_name": "mov_text"}, {"index": 5, "codec_name": "dvb_teletext"}]

        def listed(text_, container="matroska,webm", of=streams, sounds=(), shown=None, code=0):
            """What the second reader of a scan says where ffprobe lists the packets of text_, and those shown (by the stream and how many are asked for: their
            packets, by JSON) to who asks for the first few; whether it was asked for the picture's alone, and how often it was started."""
            for n, x in (("asked", ""), ("shown", json.dumps(shown or {}))):
                with open(at(n), "w") as f:
                    f.write(x)
            with open(at("bin/ffprobe"), "w") as f:
                f.write(f"#!{sys.executable}\nimport json, sys\na = sys.argv[1:-1]\nopen({at('asked')!r}, 'a').write(' '.join(a) + '\\n')\n"
                        "if '-read_intervals' in a:\n"
                        f"    print(json.dumps({{'packets': json.load(open({at('shown')!r}))[a[a.index('-select_streams') + 1] + a[a.index('-read_intervals') + 1]]}}))\n    sys.exit({code})\n"
                        f"print({text_!r}, end='')\n")
            os.chmod(at("bin/ffprobe"), 0o755)
            with open(at("o"), "wb") as f:
                f.write(b"x")
            os.environ["PATH"] = at("bin") + os.pathsep + path
            try:
                with open(at("o"), "rb", buffering=0) as f:
                    told = rec.packets_again(rec.Opened(at("o"), f, container), {"index": 2}, [], time.monotonic() + 60, of, sounds)
            finally:
                os.environ["PATH"] = path
            asked = open(at("asked")).read().splitlines()
            return told, asked[-1].split(" -show_entries ")[0].endswith("-select_streams 2"), len(asked)
        timed = lambda text_, pts="0.080", dts="0.000": "".join(re.sub(r"^([0-9]+),(.*)$", rf"\1,{pts},{dts},\2,K__\n", x) for x in text_.splitlines())  # noqa: E731
        packets = "2,5,0\n1,3,5\n0,400,8\n1,0,9\n2,7,408\n12,2,415\n12,3,417\n1,1,N/A\n5,40,420\n2,3,N/A\n"
        t.eq("the second reader counts the packets of the subtitle streams that hold something, in the one read that lists the picture's, whose own count and place are what they are without them; "
             "a text sample of two bytes in an MP4 is none, and teletext doesn't tell",
             listed(timed(packets)), (((3, 15, True), (408, 10), [{"index": 1, "events": 2}, {"index": 12, "events": 1}, {"index": 5, "events": None}], [{"index": 2, "at": 0.08, "priming": 0.0}]), False, 1))
        t.eq("one of a transport stream tells of none of them, and a file without a subtitle or a sound has none: the picture's packets alone are listed",
             [listed("0.08,0.0,5,0,K__,\n0.12,0.04,7,188,___\n", c, of) for c, of in (("mpegts", streams), ("matroska,webm", []))],
             [(((2, 12, True), (188, 7), [{"index": i, "events": None} for i in of], [{"index": 2, "at": 0.08, "priming": 0.0}]), True, 1) for of in ((1, 12, 5), ())])
        t.eq("a line that is no packet, of whichever stream, is an error of that reader", [listed(timed("2,5,0") + x)[0] for x in (
            timed("1,x,0"), "x\n", "y,0.0,0.0,5,0,K__\n", timed("2,y,0"), "2,5,0\n", "1,soon,0.0,5,0,K__\n", "2,0.0,0.0,5,0\n")], [None] * 7)

        # when the picture and the sounds start
        aac, ac3, dts = ({"index": i, "sample_rate": rate, "time_base": "1/1000", "initial_padding": n} for i, rate, n in ((1, "48000", 1024), (3, "48000", 256), (4, "44100", 0)))
        begins = lambda *of: [{"index": i, "at": x, "priming": p} for i, x, p in of]  # noqa: E731
        packets = "2,-0.040,-0.120,5,0,___\n1,-0.021000,-0.021000,9,5,K__\n2,0.040,-0.080,5,14,K__,\n2,0.000,-0.040,5,19,K__\n1,0.500,0.500,9,24,K__\n3,0.495000,0.495000,9,33,K__\n4,N/A,0.250,9,42,K__\n4,0.1,0.1,9,51,K__\n"
        t.eq("in that read too it keeps when the picture and each sound start: the picture at its first keyframe, a sound at its first packet, in the order of the file, not of time, and beside "
             "it how long the samples are its codec put in front, as the probe says it of a Matroska file; the decoding time where the container keeps no other",
             listed(packets, of=[], sounds=[aac, ac3, dts])[0][3], begins((2, 0.04, 0.0), (1, -0.021, 0.021), (3, 0.495, 0.005), (4, 0.25, 0.0)))
        t.eq("another container has no word for those samples, and a probe that says some anyway isn't asked", listed(packets, "mpegts", of=[], sounds=[aac, ac3, dts])[0][3],
             begins((2, 0.04, 0.0), (1, -0.021, 0.0), (3, 0.495, 0.0), (4, 0.25, 0.0)))
        t.eq("null where none tells it: a stream without a packet, a packet without a time, a picture without a keyframe, samples of no known rate or in no number",
             listed("2,0.0,0.0,5,0,___\n1,N/A,N/A,9,5,K__\n4,0.0,0.0,9,14,K__\n6,0.0,0.0,9,14,K__\n", of=[], sounds=[aac, ac3, {"index": 4, "initial_padding": 256}, {"index": 6, "sample_rate": "48000"}])[0][3],
             begins((2, None, 0.0), (1, None, 0.021), (3, None, 0.005), (4, 0.0, None), (6, 0.0, None)))
        mp4, aac = "mov,mp4,m4a,3gp,3g2,mj2", dict(aac, time_base="1/48000")
        sample = lambda pts, flags="K__", skip=None: dict({"pts_time": pts, "dts_time": "-1.0", "flags": flags}, **({"side_data_list": [{"side_data_type": "Skip Samples", "skip_samples": skip}]} if skip else {}))  # noqa: E731
        gone = [sample(f"{(n - 60) / 25:.3f}", "KD_" if not n % 50 else "_D_") for n in range(60)]  # 60 pictures the edit list hides
        t.eq("of an MP4, the packets of which are listed without its edit lists, they are read apart, the first packets of each as those lists have them: the first picture they show, by time, and a sound's first packet, "
             "with how much of it they hide",
             listed("5,0\n7,188\n", mp4, [], [aac], {"1%+#1": [sample("-1.017333", skip=48832)], "2%+#48": gone[:48], "2%+#480": [*gone, sample("0.080", "___"), sample("0.000", "___"), sample("0.040", "___"), *[sample("0.2", "___")] * 40]}),
             (((2, 12, True), (188, 7), [], begins((2, 0.0, 0.0), (1, -1.017, 1.017))), True, 4))
        t.eq("what a probe says of its samples is not asked, as one release of ffprobe has them there and another none: the packet tells them, alike in all", [
            listed("5,0\n", mp4, [], [dict(aac, initial_padding=n)], {"1%+#1": [sample("-0.021333", skip=1024)], "2%+#48": [sample("0.080")]})[0][3] for n in (0, 1024, None)], [begins((2, 0.08, 0.0), (1, -0.021, 0.021))] * 3)
        hidden = lambda unit, pts, skip=2112: listed("5,0\n", mp4, [], [dict(aac, time_base=unit)], {"1%+#1": [sample(pts, skip=skip)], "2%+#48": [sample("0.000")]})[0][3]  # noqa: E731
        t.eq("they count in the track's timescale, not in the sound's rate: 2112 of an HE-AAC sound of 48 kHz are 88 ms where the track counts in 24000, 22 where it counts in 96000, and of a time base the whole fraction counts",
             [hidden(*x)[1] for x in (("1/48000", "-0.044"), ("1/24000", "-0.088"), ("2/48000", "-0.088"), ("1/96000", "-0.022"))], begins((1, -0.044, 0.044), (1, -0.088, 0.088), (1, -0.088, 0.088), (1, -0.022, 0.022)))
        odd = (None, "", "1", "24000", "0/1", "1/0", "0/0", "-1/24000", "1/24000.5", "1/24000/1", " 1/24000", 24000, ["1/24000"])
        t.eq("null where the time base is missing or no fraction above 0, unless there are none of them", [[hidden(x, "0.0", n)[1]["priming"] for x in odd] for n in (2112, None)], [[None] * len(odd), [0.0] * len(odd)])
        halved = [rec.starts_told([{"starts": hidden(*x)}]) for x in (("1/24000", "-0.088"), ("1/96000", "-0.022"))]
        t.eq("so a sound 83 ms early, two pictures at 24 a second, is named whichever the track counts in, and with 88 ms hidden a right package is kept", [
            [alike(lambda m: m.sound_shifted([{"streams": [{"index": 2, "codec_type": "video"}, {"index": 1, "codec_type": "audio"}]}], {
                "renditions": {"video": [{"startMs": 0}], "audio": [{"startMs": ms, "sourceStreamIndex": 1}]}}, told)) is None for ms in (0, -83)] for told in halved], [[False, False], [True, False]])
        t.eq("one whose first keyframe is shown starts with it, and one read of 48 is enough", [listed("5,0\n", mp4, [], [aac], {"1%+#1": [sample("0.500")], "2%+#48": x})[0][3] for x in (
            [sample("0.080"), sample("0.000", "___")], [sample("-0.040", "___"), sample("0.080")])], [begins((2, 0.08, 0.0), (1, 0.5, 0.0))] * 2)
        hides = lambda n, after: [*[sample("-1.0", "KD_" if not k else "_D_") for k in range(n)], *[sample(f"{x:.3f}", "___") for x in after]]  # noqa: E731
        shows = [0.08, 0.0, 0.04, *[0.2 + k / 25 for k in range(14)]]  # the first shown one in the file, at 0.08 s, is not the first by time
        t.eq("of pictures it hides so many that fewer than 16 of the 480 packets read lie behind the first shown one, one shown before that may follow, and none is told: the last packet alone, the last 16, "
             "and not the last 17, nor a file of which 480 are not there",
             [listed("5,0\n", mp4, [], [], {"2%+#48": hides(48, []), "2%+#480": x})[0][3][0]["at"] for x in (hides(479, shows[:1]), hides(464, shows[:16]), hides(463, shows), hides(100, shows[:3]))], [None, None, 0.0, 0.0])
        t.eq("null where no packet is there, or none is shown or has a time", [listed("5,0\n", mp4, [], [aac], {"1%+#1": s, "2%+#48": x, "2%+#480": x})[0][3] for s, x in (([], []), ([sample(None) | {"dts_time": None}], gone))],
             [begins((2, None, 0.0), (1, None, x)) for x in (None, 0.0)])
        t.eq("a read of them that fails is an error of the reader, whatever it gave till then, and the scan is not complete",
             [listed("5,0\n", mp4, [], [aac], {"1%+#1": [sample("0.500")], "2%+#48": [sample("0.080")]}, x)[0] is None for x in (0, 1)], [False, True])

        def ff(*args):
            return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], stdin=subprocess.DEVNULL, capture_output=True).returncode == 0
        stamp = lambda n, comma=",": f"00:00:0{n // 2}{comma}{'500' if n % 2 else '000'}"  # noqa: E731
        with open(at("lines.srt"), "w") as f:
            f.write("".join(f"{n + 1}\n{stamp(n)} --> 00:00:0{n // 2}{',900' if n % 2 else ',400'}\n{text_}\n\n" for n, text_ in enumerate(("one", "two", "<i>three</i>", "{\\an8}", "five"))))
        with open(at("lines.ass"), "w") as f:
            f.write("[Script Info]\nScriptType: v4.00+\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize\nStyle: Default,Arial,20\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                    + "".join(f"{kind}: 0,0:00:0{n}.00,0:00:0{n}.50,Default,,0,0,0,,line {n}\n" for n, kind in enumerate(("Dialogue", "Comment", "Dialogue", "Dialogue"))))
        film = ("-f", "lavfi", "-i", "testsrc2=size=64x64:rate=25:duration=4", "-f", "lavfi", "-i", "sine=duration=4", "-i", at("lines.srt"), "-i", at("lines.ass"), "-map", "0", "-map", "1", "-map", "2", "-map", "3",
                "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac")
        made = bool(shutil.which("ffmpeg") and shutil.which("ffprobe")) and ff(*film, "-c:s", "copy", at("lines.mkv")) and ff(*film, "-c:s", "mov_text", at("lines.mp4"))
        if not made:
            t.skip("the lines of a real file counted", "no ffmpeg here that makes the clips")
            if os.environ.get("LIBRARY_V2_CLIPS") == "required":
                t.ok("the clips are made: CI installs ffmpeg for them (LIBRARY_V2_CLIPS=required)", False, "no ffmpeg")
            return
        scans = {n: rec.caption_scan(at(n), rec.ffprobe(at(n)))[0] for n in ("lines.mkv", "lines.mp4")}
        t.eq("a scan of a real file counts the lines of its SubRip, one of nothing but a tag too, and of its ASS, a comment being none; in an MP4 the samples between two lines are none, nor is the line that was "
             "nothing but a tag, which it keeps as such a sample",
             {n: (x["complete"], x["packets"], x.get("subtitles")) for n, x in scans.items()},
             {n: (True, 100, [{"index": 2, "events": lines}, {"index": 3, "events": 3}]) for n, lines in (("lines.mkv", 5), ("lines.mp4", 4))})
        # a second of noise kept bit for bit, 12 MB: the sound's first packet, 0.9 s behind the picture's, lies past what a probe reads
        noise = lambda name: ("-f", "lavfi", "-i", "nullsrc=s=640x480:r=25:d=1,geq=lum='random(1)*255':cb=128:cr=128", "-itsoffset", "0.9", "-f", "lavfi", "-i", "sine=r=48000:d=1",  # noqa: E731
                              "-map", "0", "-map", "1", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-qp", "0", "-g", "12", "-c:a", "ac3", at(name))
        clips = {"late.mkv": noise("late.mkv"), "late.ts": noise("late.ts"), "late.mp4": noise("late.mp4"),
                 "cut.mp4": ("-ss", "1", "-i", at("lines.mp4"), "-map", "0:0", "-map", "0:1", "-c", "copy", at("cut.mp4")),  # an edit list that hides 25 pictures and a second of sound
                 # not made of another clip: ffmpeg 8.0 puts the picture of one whose sound begins before 0 a picture late
                 "b.mkv": ("-f", "lavfi", "-i", "testsrc2=size=64x64:rate=25:duration=4", "-f", "lavfi", "-i", "sine=r=48000:duration=4", "-c:v", "libx264", "-bf", "2", "-c:a", "ac3", at("b.mkv")),
                 "an.avi": ("-i", at("lines.mkv"), "-map", "0:0", "-map", "0:1", "-c:v", "libx264", "-bf", "0", "-c:a", "ac3", at("an.avi"))}
        t.ok("the clips of the starts are made", all([ff(*args) for args in clips.values()]))

        def told_of(name):
            """What the scan of a clip says of its starts, and its probe; no start of one that isn't complete."""
            probe_ = rec.ffprobe(at(name))
            scan = rec.caption_scan(at(name), probe_)[0]
            return {x["index"]: (x["at"], x["priming"]) for x in scan["starts"]} if scan["complete"] else {}, probe_
        apart = {}
        for name in clips:
            told = told_of(name)[0]
            (picture_, _), (sound, before) = told.get(0, (None, None)), told.get(1, (None, None))
            far, want = None if None in (picture_, sound, before) else sound + before - picture_, 0.9 if name.startswith("late") else 0.0
            # AC-3's 256 samples are 5 ms, which an MP4 and a Matroska file state (ffprobe 9.0.2 beside a Matroska packet too) and a transport stream and an AVI don't
            apart[name] = want if far is not None and abs(far - want) <= 0.01 else far
        t.eq("a scan of a real file says when its picture and its sound start, wherever their first packets lie: of a sound 0.9 s behind the picture that, though a probe may give both one start; an MP4 "
             "as its edit list has it, with what that hides or without; a picture whose first shown is not its first decoded; an AVI, which keeps the picture's decoding times alone",
             apart, {n: 0.9 if n.startswith("late") else 0.0 for n in clips})
        # the samples in front of a real file's sound: the same by every release of ffprobe, and the gate asks both readings of them
        primes = {(f"{kind}{rate}{ext}", n / rate): ("-f", "lavfi", "-i", "testsrc2=size=64x64:rate=25:duration=2", "-f", "lavfi", "-i", f"sine=r={rate}:duration=2", "-c:v", "libx264", "-bf", "0", *codec, at(f"{kind}{rate}{ext}"))
                  for kind, rate, n, codec in (("lc", 48000, 1024, ("-c:a", "aac")), ("lc", 24000, 1024, ("-c:a", "aac")), ("he", 48000, 2112, ("-c:a", "aac_at", "-profile:a", "4", "-ac", "2", "-b:a", "48k"))) for ext in (".mkv", ".mp4")}
        real = {}
        for (name, before), args in primes.items():
            if not ff(*args):
                (t.skip if name.startswith("he") else lambda n, why: t.ok(n, False, why))(f"{name}: the samples before its sound", "no ffmpeg here that makes it")
                continue
            told, probe_ = told_of(name)
            of_clip = lambda startMs: {"renditions": {"video": [{"startMs": 0}], "audio": [{"startMs": startMs, "sourceStreamIndex": 1}]}}  # noqa: E731
            real[name] = [told, [[alike(lambda m: m.sound_shifted([probe_], of_clip(start_ + off), [told])) is None for off in (0, 60, -60)] for start_ in (0, round(-before * 1000))]], before
        t.eq("a scan of real files says how long the samples are in front of AAC, by either container, and a right package goes with them or without, and one moved by 60 ms either way doesn't",
             {n: x for n, (x, _) in real.items()}, {n: [{0: (0.0, 0.0), 1: (round(-before, 3), round(before, 3))}, [[True, False, False]] * 2] for n, (_, before) in real.items()})
        # the same MP4 with its sound's track counting in half the timescale, and in twice: what the edit list hides is as many samples, each twice as long, and half
        with open(at("lc48000.mp4"), "rb") as f:
            data = f.read()
        place = next((m.start() + 16 for m in re.finditer(b"mdhd\0", data) if data[m.start() + 16:m.start() + 20] == (48000).to_bytes(4, "big")), None)
        scales = {}
        for scale in (24000, 96000) if place else ():
            with open(at("scaled.mp4"), "wb") as f:
                f.write(data[:place] + scale.to_bytes(4, "big") + data[place + 4:])
            scales[scale] = told_of("scaled.mp4")[0].get(1)
        t.eq("ffprobe counts what a real MP4 hides in its track's timescale: 1024 samples are 43 ms in one of 24000 and 11 in one of 96000, as its first packet has it", scales, {24000: (-0.043, 0.043), 96000: (-0.011, 0.011)})
        # the README's example of a sample the edit begins inside, held to such files: the edit and the frame are theirs, and each start is reckoned from them
        with open(os.path.join(TOOLS, "..", "README.md"), encoding="utf-8") as f:
            example = re.search(r"an edit of (\d+) samples and frames of (\d+) samples give a `startMs` of (-?\d+), not (-?\d+) \(the next frame, (\d+) samples on\) and not (-?\d+) ", " ".join(f.read().split()))

        def clipped(codec):
            made = ff("-f", "lavfi", "-i", "sine=r=48000:d=2", "-c:a", codec, "-movflags", "+dash+delay_moov+frag_keyframe", at(f"{codec}.mp4"))
            first = [json.loads(subprocess.run(["ffprobe", "-v", "error", *more, "-read_intervals", "%+#1", "-show_entries", "packet=pts,duration", "-of", "json", at(f"{codec}.mp4")],
                                               capture_output=True).stdout)["packets"][0] for more in (["-ignore_editlist", "1"], [])] if made else None
            if first is None:
                return None
            edit, frame = first[0]["pts"] - first[1]["pts"], first[0]["duration"]
            ends = next(n for n in range(frame, 10 * frame, frame) if n > edit)  # the end of the first frame that isn't hidden whole
            return [edit, frame, *(round(x / 48) for x in (max(ends - frame - edit, 0), ends - edit)), ends - edit, round((ends - frame - edit) / 48)]
        t.eq("a sound whose edit begins inside a frame starts with the edit, neither with the next frame nor at the frame's own time: the README's example is that of a real file",
             [clipped(x) for x in ("ac3", "eac3")], [[int(x) for x in example.groups()] if example else "no example in the README"] * 2)


def test_record_logic_number(t):
    """Readers keep verdicts under LIBV2_RECORDS: a logic the README tells of and the module does not carry is never
    asked again."""
    with open(os.path.join(TOOLS, "..", "README.md"), encoding="utf-8") as f:
        told = [int(n) for n in re.findall(r"record\s+logic\s+([0-9]+)", f.read())]
    number = load_tool(RECORDS).LIBV2_RECORDS
    t.ok("the module carries the newest record logic the README tells of", bool(told) and max(told) <= number,
         f"README {max(told, default=None)}, LIBV2_RECORDS {number}")


def test_contents_end(t):
    """Where what a scan reads of a file ends (contents_end): a film put behind another, or into a part no reader looks at, is
    in no packet, so a scan says none only of a file that holds nothing beside what it read."""
    rec = load_tool(RECORDS)
    big, small = rec.UNSEEN_MAX + 1, 40
    fill = lambda n: b"\xa5" * n  # noqa: E731
    box = lambda kind, body=b"", size=None: (8 + len(body) if size is None else size).to_bytes(4, "big") + kind + body  # noqa: E731
    table = lambda *sizes, each=0: box(b"stsz", b"\0" * 4 + each.to_bytes(4, "big") + len(sizes).to_bytes(4, "big")  # noqa: E731
                                       + (b"" if each else b"".join(n.to_bytes(4, "big") for n in sizes)))
    movie = lambda *tables, more=b"": box(b"moov", box(b"mvhd", fill(100)) + b"".join(  # noqa: E731
        box(b"trak", box(b"mdia", box(b"minf", box(b"stbl", x)))) for x in tables) + more)
    head, media = box(b"ftyp", b"isom"), 3 * big
    words = lambda *n: b"".join(x.to_bytes(4, "big") for x in n)  # noqa: E731

    def about(*codes, times=((1, 1024),), said=None):
        """What a track is, its codes, and how long its samples last, so many of so many ticks each of times."""
        return box(b"stsd", words(0, len(codes) if said is None else said) + b"".join(box(x, fill(70)) for x in codes)) + box(b"stts", words(0, len(times), *(x for of in times for x in of)))

    def track(sizes, *of, each=0, wide=False, more=b"", what=about(b"mp4a")):
        """The tables of a track of samples of sizes, in chunks of so many samples, at such a place in the file, each of of."""
        return what + table(*sizes, each=each) + box(b"stsc", words(0, len(of), *(x for n, (many, _) in enumerate(of, 1) for x in (n, many, 1)))) \
            + box(b"co64" if wide else b"stco", words(0, len(of)) + b"".join(at.to_bytes(8 if wide else 4, "big") for _, at in of)) + more

    def film(*tracks, data=media, brand=head, more=b""):
        """An MP4 of data bytes of samples, its tracks each made of where those start."""
        made = brand + movie(*(x(0) for x in tracks), more=more)
        return brand + movie(*(x(len(made) + 8) for x in tracks), more=more) + box(b"mdat", fill(data))
    picture = lambda s: track((big, big), (1, s), (1, s + big), what=about(b"avc1", times=((2, 1),)))  # noqa: E731
    sound = lambda *codes, **kw: film(picture, lambda s: track((big,), (1, s + 2 * big), what=about(*codes, **kw)))  # noqa: E731
    mp4 = film(picture, lambda s: track([0] * 5 + [big], (6, s + 2 * big)))
    # files with zeros behind them: what may say that something lies there
    behind_it = {"a chunk that starts in them": film(picture, lambda s: track((big,), (1, s + media))), "the last of three": film(picture, lambda s: track(
                     (9, 9, big - 18), (1, s + 2 * big), (1, s + 2 * big + 9), (1, s + media + big))),
                 "one that runs on into them": film(picture, lambda s: track((big,), (1, s + media - 1))), "one of them by 64 bits": film(picture, lambda s: track((big,), (1, s + media), wide=True)),
                 "the first of two, the second not": film(picture, lambda s: track((9, big - 9), (1, s + media), (1, s + 2 * big))),
                 "bytes named twice, more than there are": film(picture, picture), "no word of where": film(picture, lambda s: table(big)), "a table twice": film(picture, lambda s: track((big,), (1, s + media), more=box(b"stco", words(0, 1, s + 2 * big)))),
                 "places of both widths": film(picture, lambda s: track((big,), (1, s + 2 * big), wide=True, more=box(b"stco", words(0, 1, s + media)))),
                 "a run of more samples than anyone counts": film(picture, lambda s: track((big,), (0xffffffff, s + 2 * big))),
                 "a table cut short": film(picture, lambda s: about(b"mp4a") + table(big) + box(b"stsc", words(0, 1, 1, 1, 1)) + box(b"stco", words(0, 1))),
                 "samples in no chunk": film(picture, lambda s: track((big, 5), (1, s + 2 * big)), data=media + 5), "fewer samples than its chunks have": film(picture, lambda s: track((big,), (2, s + 2 * big))),
                 "a chunk of no run": film(picture, lambda s: about(b"mp4a") + table(big) + box(b"stsc", words(0, 1, 2, 1, 1)) + box(b"stco", words(0, 2, s + media, s + 2 * big))),
                 "a sound that is no packets": sound(b"sowt"), "one of a type no one knows": sound(b"xxxx"), "one that is packets, and then is not": sound(b"mp4a", b"twos"),
                 "one that says not what it is": sound(), "one of more kinds than it lists": sound(b"mp4a", said=2), "of fewer": sound(b"mp4a", b"ac-3", said=1),
                 "no word of what it is": film(picture, lambda s: track((big,), (1, s + 2 * big), what=about(b"mp4a")[94:])), "nor of its time": film(picture, lambda s: track((big,), (1, s + 2 * big), what=about(b"mp4a")[:-24])),
                 "a sound a tick a sample": sound(b"mp4a", times=((1, 1),)), "in two runs": sound(b"alac", times=((9, 1), (9, 1))), "times cut short": film(picture, lambda s: track((big,), (1, s + 2 * big), what=about(b"mp4a")[:-24] + box(b"stts", words(0, 1, 1)))),
                 "a place beside its samples": film(picture, lambda s: track((big,), (1, s + 2 * big), more=box(b"saio", words(0, 1, 1)))),
                 "sizes of 1": film(picture, lambda s: track((1,) * 9, (9, s + 2 * big), each=1), data=2 * big + 9),
                 "one size for all, by QuickTime": film(picture, lambda s: track((34,) * 9, (9, s + 2 * big), each=34), data=2 * big + 306, brand=box(b"ftyp", b"qt  ")),
                 "by a file without a brand": film(picture, lambda s: track((34,) * 9, (9, s + 2 * big), each=34), data=2 * big + 306, brand=b""),
                 "fragments promised": film(picture, data=2 * big, more=box(b"mvex", words(0))), "a table of items": film(picture, data=2 * big, more=box(b"udta", box(b"meta", words(0) + box(b"iloc", words(0, 0))))),
                 "a table of chunks beside the tracks": film(picture, data=2 * big, more=box(b"udta", box(b"stco", words(0, 0)))), "by 64 bits": film(picture, data=2 * big, more=box(b"udta", box(b"co64", words(0, 0)))),
                 **{f"a box of {n}": film(picture, data=2 * big) + box(n.encode(), fill(small)) for n in ("moof", "sidx", "meta", "mfra", "uuid")}}
    nothing_there = {"one size for all": film(picture, lambda s: track((34,) * 9, (4, s + 2 * big), (5, s + 2 * big + 136), each=34), data=2 * big + 306),
                     **{f"a track of {x}": sound(x.encode()) for x in ("avc1 avc3 hvc1 hev1 dvh1 dvhe dva1 dvav dav1 av01 vp09 mp4v mp4a ac-3 ec-3 ac-4 alac fLaC Opus "
                                                                       "dtsc dtsh dtsl dtse mlpa tx3g text").split()}, "a sound of two kinds of packets": sound(b"mp4a", b"ac-3"),
                     "a sound some samples of which last a tick": sound(b"mp4a", times=((9, 1), (1, 1024))), "places of 64 bits": film(picture, lambda s: track((big,), (1, s + 2 * big), wide=True)), "QuickTime's own": film(picture, data=2 * big, brand=box(b"ftyp", b"qt  ")),
                     "a cover and room beside it": film(picture, data=2 * big, more=box(b"udta", fill(big // 2))) + box(b"free", fill(small)) + box(b"wide"), "a track of nothing": film(picture, lambda s: track(()), data=2 * big)}
    large = head + movie(table(5)) + (1).to_bytes(4, "big") + b"mdat" + (16 + 5).to_bytes(8, "big") + b"z" * 5
    # what no table names: it is not seen, zeros behind it or not
    unnamed = {"a chunk that starts in them", "one that runs on into them", "one of them by 64 bits", "bytes named twice, more than there are", "no word of where", "a table twice",
               "a run of more samples than anyone counts", "a table cut short", "fewer samples than its chunks have"}
    one = lambda n, each=0: (lambda s: track((n,) if not each else (each,) * n, (1 if not each else n, s), each=each))  # noqa: E731
    beside = lambda *more: film(picture, lambda s: track((big,), (1, s + 2 * big), more=b"".join(more)))  # noqa: E731
    behind_data = lambda *tracks: head + box(b"mdat", fill(media)) + movie(*(x(len(head) + 8) for x in tracks))  # noqa: E731
    long_of = lambda n, *more: film(lambda s: track((3,) * n, *((1000, s + 3000 * i) for i in range(n // 1000)), more=b"".join(more)), data=3 * n)  # noqa: E731
    whole = len(mp4)
    mp4s = {"one movie": (mp4, whole), "one of samples of one size": (film(one(3, big)), "all"),
            "its data before its tables": (behind_data(picture, lambda s: track((big,), (1, s + 2 * big))), "all"),
            "a box of a 64-bit length": (large, "all"), "a small free box": (mp4 + box(b"free", fill(small)), "all"),
            "a film in a free box": (mp4 + box(b"free", fill(big)), None), "in two": (mp4 + box(b"free", fill(big // 2)) + box(b"skip", fill(big // 2)), None),
            "a film in data of its own": (mp4 + box(b"mdat", fill(big)), None), "data the tables name less of": (film(one(big)), None),
            "two tracks of the same bytes, and a film beside them": (film(picture, picture, data=4 * big), None), "one track that names its bytes twice": (film(lambda s: track((media, media), (1, s), (1, s)), data=2 * media), None),
            "two tracks of the same bytes, and nothing beside them": (film(picture, picture, data=2 * big), "all"), "two that share some": (film(lambda s: track((2 * big,), (1, s)), lambda s: track((2 * big,), (1, s + big))), "all"),
            "a run that begins at a chunk 0": (film(lambda s: about(b"avc1") + table(big) + box(b"stsc", words(0, 1, 0, 1, 1)) + box(b"stco", words(0, 1, s)), data=big), None),
            "a place in its tables, a film in its data": (film(picture, lambda s: track((big,), (1, 40))), None), "data in two boxes": (film(picture, lambda s: track((big,), (1, s + 2 * big + 8)), data=2 * big) + box(b"mdat", fill(big)), "all"),
            "a film in a free box among its tables": (beside(box(b"free", fill(big))), None), "in a box no one knows": (beside(box(b"abcd", fill(big))), None), "in what is no box there": (beside(b"\0" * 8 + fill(big)), None),
            "small junk there": (beside(box(b"free", fill(small)), box(b"abcd")), "all"), "in what a table says of the track": (beside(box(b"sgpd", fill(rec.METADATA_MAX))), None),
            **{f"a film behind the entries of {n}": (beside(box(n.encode(), words(*of) + fill(big))), None) for n, of in {"stts": (0, 1, 1, 1), "ctts": (0, 1, 1, 0), "stss": (0, 1, 1), "stps": (0, 1, 1), "stsh": (0, 1, 1, 1), "sbgp": (0, 1, 1, 1, 1), "sdtp": (0,)}.items()},
            **{f"data named by an entry behind the last of {n}": (film(picture, lambda s, x=x: about(b"mp4a") + table(9, 9, big) + b"".join(x(s + 2 * big)), data=media + 18), None) for n, x in {
                "stco": lambda s: (box(b"stsc", words(0, 2, 1, 1, 1, 2, 2, 1)), box(b"stco", words(0, 1, s, s + 9))), "co64": lambda s: (box(b"stsc", words(0, 2, 1, 1, 1, 2, 2, 1)), box(b"co64", words(0, 1, 0, s, 0, s + 9))),
                "stsc": lambda s: (box(b"stsc", words(0, 1, 1, 1, 1, 2, 2, 1)), box(b"stco", words(0, 2, s, s + 9)))}.items()},
            "the same entries, all of them its own": (film(picture, lambda s: about(b"mp4a") + table(9, 9, big) + box(b"stsc", words(0, 2, 1, 1, 1, 2, 2, 1)) + box(b"stco", words(0, 2, s + 2 * big, s + 2 * big + 9)), data=media + 18), "all"),
            **{f"{n} behind the head of a table of one size": (film(lambda s, more=more: about(b"avc1") + box(b"stsz", words(0, 3, big) + more) + box(b"stsc", words(0, 1, 1, big, 1)) + box(b"stco", words(0, 1, s)), data=3 * big), end)
               for n, more, end in (("a film", fill(big), None), ("small junk", fill(small), "all"), ("nothing", b"", "all"))},
            "a film as the entries of one": (beside(box(b"stss", words(0, big // 4) + fill(big))), None), "tables of every kind": (long_of(20000, box(b"ctts", words(0, 20000) + fill(160000)), box(b"stss", words(0, 20000) + fill(80000)),
                box(b"sdtp", words(0) + fill(20000)), box(b"sbgp", words(1 << 24, 1, 0, 20000) + fill(160000)), box(b"stsh", words(0, 20000) + fill(160000)), box(b"stps", words(0, 20000) + fill(80000)), *(box(n, fill(small)) for n in (b"sgpd", b"cslg", b"subs", b"saiz", b"stdp", b"padb"))), "all"),
            "fragments": (mp4 + box(b"moof", fill(small)) + box(b"mdat", fill(big)), None),
            "a cover in its metadata": (film(one(big), data=big, more=box(b"udta", fill(big))), "all"),
            "a film in its metadata": (film(one(big), data=big, more=box(b"udta", fill(rec.METADATA_MAX))), None),
            "a table cut short": (film(lambda s: track((big,), (1, s))[:-2], data=big), None),
            "a second movie joined to it": (mp4 * 2, whole), "one without a ftyp": (mp4 + mp4[12:], whole), "zeros after it": (mp4 + b"\0" * 64, "all"),
            "a few, less than a box's head": (mp4 + b"\0" * 5, "all"), "as many as may be": (mp4 + bytes(rec.ZEROS_MAX), "all"), "one more": (mp4 + bytes(rec.ZEROS_MAX + 1), whole),
            "zeros and one other byte, the last": (mp4 + bytes(big) + b"\1", whole), "one in the middle": (mp4 + bytes(big) + b"\1" + bytes(big), whole),
            "zeros, and a film behind them": (mp4 + bytes(big) + mp4, whole), "behind 3 MiB of them": (mp4 + bytes(3 << 20) + mp4, whole), "zeros where data its tables name was": (mp4[:-media - 8] + box(b"mdat", fill(2 * big)) + bytes(big), whole - big),
            **{f"zeros, and {n}": (x + bytes(big), None if n in unnamed else len(x)) for n, x in behind_it.items()}, **{f"zeros, and nothing there: {n}": (x + bytes(big), "all") for n, x in nothing_there.items()},
            **{f"no zeros, {n}": (x, None if n in unnamed else "all") for n, x in behind_it.items()}, "a box whose type is no text": (mp4 + box(b"\0\1\2\3", fill(small)), whole),
            "a long film's tables": (long_of(300000), "all"),
            "zeros behind data the tables name less of": (film(one(big)) + bytes(big), None),
            "words after it": (mp4 + b"more of it, no box", whole), "a last box without a length": (mp4 + box(b"mdat", b"1", 0), whole),
            "one cut short": (mp4[:-1], len(mp4) - media - 8), "no movie": (head, None), "nothing": (b"", None)}
    # Matroska: a length of n bytes, 1 to 8, all ones for none known
    size = lambda n, of=8: (n | 1 << 7 * of).to_bytes(of, "big")  # noqa: E731
    item = lambda kind, body=b"", length=None: bytes.fromhex(kind) + (size(len(body)) if length is None else length) + body  # noqa: E731
    cluster, void, tags = (lambda n: item("1f43b675", fill(n))), (lambda n: item("ec", fill(n))), (lambda n: item("1254c367", fill(n)))
    ebml = item("1a45dfa3", fill(20))
    entry_of = lambda kind: item("ae", item("d7", b"\1") + item("83", bytes([kind])))  # noqa: E731
    tracks = lambda *kinds: item("1654ae6b", b"".join(entry_of(x) for x in kinds))  # noqa: E731
    two = tracks(1, 2)  # the picture and the sound the probe lists
    segment = lambda body, length=None: ebml + item("18538067", two + body, length)  # noqa: E731
    mkv = ebml + item("18538067", two + tags(small) + cluster(big) + cluster(big) + item("1c53bb6b", fill(big)))
    # an attached file as mkvmerge writes one: its description, name, MIME type and number, and its data; beside them more
    font = lambda n, more=b"": item("61a7", item("467e", b"of it") + item("466e", b"a.ttf") + item("4660", b"font/ttf") + item("465c", fill(n)) + item("46ae", b"\7") + more)  # noqa: E731
    beside = lambda *of: segment(tags(small) + item("1941a469", b"".join(of)) + cluster(big))  # noqa: E731
    behind = lambda *of: segment(item("1941a469", font(big)) + cluster(big) + b"".join(of))  # noqa: E731
    room = lambda *of: segment(tags(small) + b"".join(of) + cluster(big))  # noqa: E731
    blank = lambda n, last=b"": item("ec", bytes(n) + last)  # noqa: E731
    atom = lambda *of: item("b6", item("73c4", b"\1") + item("91", b"\0") + b"".join(of))  # noqa: E731
    marks = lambda *of: item("1043a770", item("45b9", item("45bc", b"\1") + b"".join(of)))  # noqa: E731
    noted = lambda *of: item("1254c367", item("7373", item("63c0") + b"".join(of)))  # noqa: E731
    simple = lambda *of: item("67c8", item("45a3", b"FONT") + b"".join(of))  # noqa: E731
    data_of = lambda n: item("4485", fill(n))  # noqa: E731
    # how many attached files the probe lists; none of any other
    lists = {"with a font": 1, "with two and a cover": 3, "a font behind the clusters, in no index": 1, "one of three": 2, "none of one": 0, "a track more in the place of a font": 1, "more than there are": 2, "a font behind the clusters the probe lists": 2,
             **dict.fromkeys(("a film among its attachments", "small junk among them", "a film beside the data of one", "a second data of one", "a film as its name", "a film of no element among them",
                              "one in the attached file"), 1)}
    mkvs = {"one segment": (mkv, "all"), "with a font": (beside(font(big)), "all"), "with two and a cover": (beside(font(big), font(9), font(9)), "all"),
            "one of three": (beside(font(9), font(9), font(9)), None), "none of one": (beside(font(9)), None), "more than there are": (beside(font(9)), None),
            "a font behind the clusters, in no index": (behind(item("1941a469", font(big))), None), "a font behind the clusters the probe lists": (behind(item("1941a469", font(big))), "all"),
            "a film among its attachments": (beside(font(9), item("4d80", fill(big))), None), "small junk among them": (beside(font(9), item("4d80", fill(small))), "all"),
            "a film beside the data of one": (beside(font(9, item("4675", fill(big)))), None), "a second data of one": (beside(font(9, item("465c", fill(big)))), None),
            "a film as its name": (beside(font(9, item("466e", fill(rec.METADATA_MAX)))), None), "a film of no element among them": (beside(font(9), b"\0" + fill(big)), None),
            "one in the attached file": (beside(font(9, b"\0" + fill(big))), None),
            "chapters, whether the probe lists them or not": (room(marks(atom(), atom(), atom())), "all"), "and behind the clusters": (segment(cluster(big) + marks(atom())), "all"),
            "a track of a kind no one knows": (ebml + item("18538067", tracks(1, 2, 0x12) + cluster(big)), None), "a track less than listed": (ebml + item("18538067", tracks(1) + cluster(big)), None), "no word of its tracks": (ebml + item("18538067", cluster(big)), None),
            "a second list of tracks": (segment(tracks(1) + cluster(big)), None), "one behind the clusters": (segment(cluster(big) + tracks(1)), None), "the tracks in two lists": (ebml + item("18538067", tracks(1) + tracks(2) + cluster(big)), "all"),
            "a track more in the place of a font": (ebml + item("18538067", tracks(1, 2, 2) + cluster(big)), None),
            "a font in a tag's binary": (room(noted(simple(data_of(big)))), None), "in a tag of a tag": (room(noted(simple(simple(data_of(big))))), None), "in two": (room(noted(simple(data_of(big // 2))), noted(simple(data_of(big // 2)))), None),
            "a small binary, and long words": (room(noted(simple(data_of(small)), simple(item("4487", fill(2 * big))))), "all"),
            "a film of its cues": (segment(cluster(9) + item("1c53bb6b", fill(rec.METADATA_MAX))), None), "in two of them": (segment(
                cluster(9) + item("1c53bb6b", fill(rec.METADATA_MAX // 2)) * 2), None), "as many cues as may be": (segment(
                    cluster(9) + item("1c53bb6b", fill(rec.METADATA_MAX - 12)) + tags(rec.METADATA_MAX - 12 - len(two))), "all"),
            "room for an index before the clusters": (room(blank(big)), "all"), "a room in two": (room(blank(big), blank(big)), "all"), "as much as may be": (room(blank(rec.ZEROS_MAX - 9)), "all"),
            "more": (room(blank(rec.ZEROS_MAX - 8)), None), "more, in two": (room(blank(rec.ZEROS_MAX // 2), blank(rec.ZEROS_MAX // 2)), None), "a room that is not empty": (room(blank(big, b"\1")), None), "one with a film behind 3 MiB of zeros": (room(blank(3 << 20, fill(big))), None),
            "a room behind a cluster": (segment(cluster(9) + blank(big) + cluster(9)), None), "one behind the segment": (mkv + blank(big), None),
            "zeros in an element no one knows": (room(item("4d80", bytes(big))), None),
            "a void left in it": (segment(void(small) + cluster(big)), "all"), "a void behind it": (mkv + void(small), "all"),
            "a film in a void": (segment(void(big) + cluster(big)), None), "in a void behind it": (mkv + void(big), None),
            "in an element no one knows": (segment(item("4d80", fill(big)) + cluster(9)), None),
            "in its tags": (segment(tags(rec.METADATA_MAX) + cluster(9)), None),
            "a second file joined to it": (mkv * 2, len(mkv)), "a second segment": (mkv + mkv[len(ebml):], len(mkv)), "an MP4 joined to it": (mkv + mp4, len(mkv)),
            "zeros behind it": (mkv + b"\0" * 9, len(mkv)), "zeros in it": (segment(cluster(9) + b"\0" * 9), None),
            "a segment of no known length": (segment(cluster(big), b"\x01" + b"\xff" * 7), None),
            "a cluster of no known length, by one byte": (segment(item("1f43b675", fill(127), b"\xff")), None),
            "a cluster of no known length": (segment(item("1f43b675", fill(big), b"\x01" + b"\xff" * 7)), None),
            "one cut short": (mkv[:-1], None), "no segment": (ebml, None), "none": (b"RIFF" + fill(90), None), "nothing": (b"", None)}
    chunk = lambda kind, body: kind + len(body).to_bytes(4, "little") + body + b"\0" * (len(body) % 2)  # noqa: E731
    riff = lambda form, *more: chunk(b"RIFF", form + b"".join(more))  # noqa: E731
    movi = lambda n: chunk(b"LIST", b"movi" + fill(n))  # noqa: E731
    entry = lambda at, n=8, kind=b"00dc": kind + b"".join(x.to_bytes(4, "little") for x in (16, at, n))  # noqa: E731
    index = lambda n, kind=b"00dc", more=b"": chunk(b"idx1", b"".join(entry(4 + 16 * i, kind=kind) for i in range(n)) + more)  # noqa: E731
    indexed = lambda *of: riff(b"AVI ", movi(big), *of)  # noqa: E731
    avi = riff(b"AVI ", chunk(b"LIST", b"hdrl" + fill(small)), chunk(b"JUNK", fill(small)), movi(16 * 5000), index(5000))
    avis = {"one film": (avi, "all"), "one that goes on": (avi + riff(b"AVIX", movi(big)), "all"), "a list of an odd length": (riff(b"AVI ", movi(7)), "all"),
            "an index longer than what no scan sees may be": (avi, "all"), "one of a sound, of a list and of an index's part": (indexed(index(9, b"01wb"), index(9, b"rec "), index(9, b"ix00"), index(9, b"0Bdb")), "all"),
            "a film in its index": (indexed(index(9, more=fill(big))), None), "as its index": (indexed(chunk(b"idx1", fill(big))), None), "small junk in it": (indexed(index(9, more=fill(small))), "all"),
            "an index whose entries have no chunk's name": (riff(b"AVI ", movi(16 * 5000), index(5000, b"\1\2\3\4")), None),
            "an index of one place, again and again":(indexed(chunk(b"idx1", entry(4) * 5000)), None), "of places closer than a chunk's head": (indexed(chunk(b"idx1", b"".join(entry(4 + 7 * i, 0) for i in range(9000)))), None),
            "of places behind the file": (indexed(chunk(b"idx1", b"".join(entry(1 << 20 | 16 * i) for i in range(5000)))), None), "of lengths that end behind it": (indexed(chunk(b"idx1", b"".join(entry(4 + 16 * i, 1 << 20) for i in range(5000)))), None),
            "a film in its junk": (riff(b"AVI ", movi(9), chunk(b"JUNK", fill(big))), None), "in a list of another kind": (riff(b"AVI ", movi(9), chunk(b"LIST", b"INFO" + fill(big))), None),
            "in junk that calls itself its data": (riff(b"AVI ", movi(9), chunk(b"JUNK", b"movi" + fill(big))), None),
            "a part of it that is no chunk": (riff(b"AVI ", movi(9), b"JUNK" + b"\xff" * big), None), "a second one joined to it": (avi * 2, len(avi)),
            "a Matroska file joined to it": (avi + mkv, len(avi)), "a sound file's": (riff(b"WAVE", chunk(b"data", fill(9))), None),
            "one cut short": (avi[:-1], None), "nothing": (b"", None)}
    # a transport stream: 188 bytes a packet, its table of programmes, their maps, and what carries the streams
    packet = lambda pid, body=b"", start=0, carries=0x10: (bytes([0x47, start << 6 | pid >> 8, pid & 255, carries]) + body).ljust(188, b"\xff")  # noqa: E731
    pat = packet(0, bytes([0, 0, 0xb0, 13, 0, 1, 0xc1, 0, 0, 0, 1, 0xe0 | 0x1e, 0x40]) + b"\0" * 4, 1)
    many = rec.UNSEEN_MAX // 188 + 1
    ts = pat + packet(0x1e40) * many + packet(0x100) * many + packet(0x101) * 9 + packet(0x12) * many + packet(0x1fff) * many
    listed = {"streams": [{"id": "0x100"}, {"id": "0x101"}, {"id": None}, {}]}
    streams = {"its streams, its tables and their maps": (ts, "all"), "a clock of its own, which carries nothing": (ts + packet(0x1001, carries=0x20) * many, "all"),
               "a few packets of another": (ts + packet(0x200) * 9, "all"), "a film of streams the probe doesn't list": (ts + packet(0x200) * many, None),
               "a Matroska file joined to it": (ts + mkv, None), "a byte too many": (ts + b"\x47", None), "a byte lost in it": (ts[:999] + ts[1000:], None),
               "one cut in a packet": (ts[:-1], None), "less than five packets": (ts[:900], None), "nothing": (b"", None)}
    wide = b"".join(b"\0\0\0\0" + ts[i:i + 188] for i in range(0, len(ts), 188))
    streams["as a disc has it, four bytes before each packet"] = (wide, "all")
    # what it carries of the picture (0x100) from the last place a reader lists on, against the bytes of the packets listed from there on
    head = lambda more: b"\0\0\1\xe0\0\0\x84\x80" + bytes([more]) + b"\x21" * more  # noqa: E731

    def carry(pid, body):
        """The packets of one unit: its first says it starts, and its last is filled up in its head."""
        out = b""
        for i in range(0, len(body), 184):
            part, room_ = body[i:i + 184], 184 - len(body[i:i + 184])
            out += bytes([0x47, (not i) << 6 | pid >> 8, pid & 255, 0x30 if room_ else 0x10]) + (bytes([room_ - 1]) + (b"\0" + b"\xff" * (room_ - 2) if room_ > 1 else b"") if room_ else b"") + part
        return out
    before = pat + packet(0x1e40) + b"".join(carry(0x100, head(5) + fill(900)) + carry(0x101, head(5) + fill(300)) for _ in range(9))
    unit, sound_ = carry(0x100, head(10) + fill(1000)), carry(0x101, head(5) + fill(300))
    here, picture_ = len(before), {"id": "0x100"}
    last = {"the last picture": (before + unit, here, 1000, True), "and sound behind it": (before + unit + sound_ * 9, here, 1000, True), "a packet that carries nothing behind it": (before + unit + packet(0x100, carries=0x20), here, 1000, True),
            "one that doesn't say what it carries": (before + unit + packet(0x100, carries=0), here, 1000, True), "a place at a packet's last byte": (before + unit, here + 187, 1000, False),
            "a picture behind it": (before + unit * 2, here, 1000, False), "of one byte": (before + unit + carry(0x100, head(5) + b"x"), here, 1000, False), "behind the sound": (before + unit + sound_ * 9 + unit, here, 1000, False),
            "two units that are one packet, as two fields are": (before + unit * 2, here, 2000, True), "and a third": (before + unit * 3, here, 2000, False),
            "a zero before its start code, which a reader gives the packet before": (before + carry(0x100, head(10) + b"\0" + fill(1000)), here, 1000, False), "the same zero one unit before": (before + carry(0x100, head(10) + b"\0" + fill(1000)) + unit, here + len(unit), 1000, True),
            "the last packet a byte short": (before + unit, here, 999, False), "a byte long": (before + unit, here, 1001, False), "no place listed": (before + unit, None, 0, False), "a place that is none of a packet": (before + unit, here + 1, 1000, False),
            "a place behind the file": (before + unit, here + len(unit), 1000, False), "a stream that doesn't begin at a packet": (b"x" + before + unit, here + 1, 1000, False), "a head that goes on in the next packet": (before + carry(0x100, head(200) + fill(1000)), here, 1000, True),
            "one whose length lies there": (before + bytes([0x47, 0x41, 0, 0x30, 178]) + b"\0" * 178 + head(5)[:5] + bytes([0x47, 1, 0, 0x10]) + (head(5)[5:] + fill(1000))[:184], here, 175, False), "a picture without a number": (before + unit, here, 1000, False)}
    told = {}
    for n, (data, place, due, _) in last.items():
        got = set()
        for step, lead, trail in ((188, b"", b""), (192, b"\0" * 4, b""), (204, b"", b"\0" * 16)):
            off = 1 if data[:1] == b"x" else 0
            wider = data[:off] + b"".join(lead + data[i:i + 188] + trail for i in range(off, len(data), 188))
            # where ffprobe says a packet is: 188 bytes and the step before the end of its 188
            listed_at = None if place is None else (place - off) // 188 * step + (place - off) % 188 + off + len(lead) + 188 - step
            for piece in (700, 1 << 20):
                packets = rec.TransportPackets(listed, {} if n == "a picture without a number" else picture_, (listed_at, due))
                for i in range(0, len(wider), piece):
                    packets.take(wider[i:i + piece])
                got.add(packets.to_the_last())
        told[n] = got.pop() if len(got) == 1 else got
    t.eq("whether the last packet a reader lists is the last of the picture in a transport stream: the stream carries exactly the bytes of the packets listed from that place on, and it is not told "
         "where they can't be counted; the same of packets of 188, 192 and 204 bytes, in whatever pieces they are read", told, {n: x[3] for n, x in last.items()})
    ends = {}
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "x")
        for name, files in (("mov,mp4,m4a,3gp,3g2,mj2", mp4s), ("matroska,webm", mkvs), ("avi", avis), ("mpegts", streams), ("mpeg", {"any": (mkv, None)})):
            got = {}
            for n, (data, want) in files.items():
                with open(p, "wb") as f:
                    f.write(data)
                with open(p, "rb", buffering=0) as f:
                    if name == "mpegts":
                        of = []
                        for piece in (1, 700, 1 << 20):  # whatever pieces the file is read in
                            packets = rec.TransportPackets(listed)
                            for i in range(0, len(data), piece) if piece > 1 or len(data) < 2000 else ():
                                packets.take(data[i:i + piece])
                            of += [packets.end(len(data))] if piece > 1 or len(data) < 2000 else []
                        end = of[0] if of == of[:1] * len(of) else of
                    else:
                        kinds = [{"codec_type": "attachment"}, {"codec_type": "video", "disposition": {"attached_pic": 1}}, {"codec_type": "attachment", "disposition": {}}]
                        end = rec.contents_end(f, name, len(data), {"streams": [
                            {"codec_type": "video", "disposition": {"attached_pic": 0}}, {"codec_type": "audio"}, *kinds[:lists.get(n, 0) if name.startswith("matroska") else 0]]})
                got[n] = "all" if end == len(data) and want == "all" else end
            ends[name] = (got, {n: want for n, (_, want) in files.items()})
    for name, (got, want) in ends.items():
        t.eq(f"where what a scan reads of a file ends, {name}: its size where the file is one film alone, less where another follows, "
             "and not told where one could lie in a part no reader looks at", got, want)
    held = {"none": (room(), 0), "three": (room(marks(atom(), atom(), atom())), 3), "behind the clusters": (segment(cluster(big) + marks(atom())), 1), "in a second edition": (room(item("1043a770", item("45b9", atom()) * 2)), 2),
            "in a second list": (room(marks(atom()), marks(atom(), atom())), 3), "in a chapter": (room(marks(atom(atom(), atom(atom())))), 4), "of a second segment": (room(marks(atom())) + room(marks(atom())), 1), "of no Matroska file": (mp4, 0)}
    t.eq("the chapters a Matroska file holds are counted, those of every edition, in a chapter and behind the clusters",
         {n: rec.chapters_in(io.BytesIO(x), len(x)) for n, (x, _) in held.items()}, {n: want for n, (_, want) in held.items()})
    t.eq("zeros are there to the last: of a file that ends before, none are", [rec.zeros(io.BytesIO(bytes(9)), 0, n) for n in (9, 10)], [True, False])
    # a disk that ends a read early, or gives half of it, once: at every read of every walk
    class Short(io.BytesIO):
        """A file whose read number at gives half of what it has, or nothing."""
        count, at, half = 0, None, False

        def read(self, n=-1):
            self.count += 1
            got = super().read(n)
            return got[:len(got) // 2 if self.half else 0] if self.count == self.at else got
    walks, wrong = {}, []
    for name, films_ in (("mov,mp4,m4a,3gp,3g2,mj2", mp4s), ("matroska,webm", mkvs), ("avi", avis)):
        for n, (data, _) in films_.items():
            if len(data) > 1 << 22:
                continue
            for what, walk in (("end", lambda f, size: rec.contents_end(f, name, size, {"streams": [{"codec_type": "video"}, {"codec_type": "audio"}]})), *([("chapters", rec.chapters_in)] if name[0] == "m" and name[1] == "a" else [])):
                f = Short(data)
                true = walk(rec.WholeReads(f, len(data)), len(data))
                for i, half in [(i, half) for i in range(1, min(f.count, 40) + 1) for half in (False, True)]:
                    bad = Short(data)
                    bad.at, bad.half = i, half
                    try:
                        same = walk(rec.WholeReads(bad, len(data)), len(data)) == true
                    except OSError:
                        same = "refused"
                    walks[name, same] = walks.get((name, same), 0) + 1
                    if not same:
                        wrong.append((name, n, what, i, half))
    t.eq("a walk through a file one read of which gives less than it asked for, though the file goes on, says nothing, or what it says of the whole file: at each read, of an MP4, a Matroska file and an AVI",
         (wrong, all((x, "refused") in walks for x in ("mov,mp4,m4a,3gp,3g2,mj2", "matroska,webm", "avi"))), ([], True))
    f = rec.WholeReads(io.BytesIO(b"123456"), 6)
    ended = [f.seek(4), f.read(9), f.read(9), f.seek(9), f.read(1)]
    longer = rec.WholeReads(io.BytesIO(b"123456"), 7)
    longer.seek(4)
    refused = []
    for n in (2, 9):
        try:
            refused.append(longer.read(n))
        except OSError:
            refused.append(None)
        longer.seek(4)
    t.eq("a read past the end of the file gives what there is, and one that ends before it is an error", (ended, refused), ([4, b"56", b"", 9, b""], [b"56", None]))
    t.eq("its bounds: 64 KiB of what no scan sees, 1 MiB of metadata, 16 MiB of zeros that are read", (rec.UNSEEN_MAX, rec.METADATA_MAX, rec.ZEROS_MAX), (65536, 1048576, 16777216))
    # on real files, by the scan itself
    with tempfile.TemporaryDirectory() as tmp:
        ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *a], capture_output=True).returncode == 0  # noqa: E731
        at = lambda n: os.path.join(tmp, n)  # noqa: E731
        films = [ff("-f", "lavfi", "-i", f"{source}=size=320x240:rate=25:duration=20", "-f", "lavfi", "-i", "sine=duration=20", "-c:v", "libx264", "-preset", "ultrafast", "-g", "25",
                    "-c:a", "aac", at(f"{source}.{ext}")) for source in ("testsrc2", "smptebars") for ext in ("mkv", "mp4", "ts")] if shutil.which("ffmpeg") else [False]
        if not all(films):
            t.skip("a film joined to another of a different container", "no ffmpeg to make clips with")
            if os.environ.get("LIBRARY_V2_CLIPS") == "required":
                t.ok("the clips are made: CI installs ffmpeg for them (LIBRARY_V2_CLIPS=required)", False, "no ffmpeg")
            return
        data = {n: open(at(n), "rb").read() for n in os.listdir(tmp)}
        i = data["smptebars.mp4"].index(b"mdat") - 4
        n = int.from_bytes(data["smptebars.mp4"][i:i + 4], "big")
        length = data["testsrc2.mkv"].index(bytes.fromhex("18538067")) + 4  # of its segment, in 8 bytes
        joined = {"alone.mkv": data["testsrc2.mkv"], "of unknown length.mkv": data["testsrc2.mkv"][:length] + b"\x01" + b"\xff" * 7 + data["testsrc2.mkv"][length + 8:], "alone.mp4": data["testsrc2.mp4"], "alone.ts": data["testsrc2.ts"],
                  "mkv+mp4.mkv": data["testsrc2.mkv"] + data["smptebars.mp4"], "mkv+ts.mkv": data["testsrc2.mkv"] + data["smptebars.ts"],
                  "ts+mkv.ts": data["testsrc2.ts"] + data["smptebars.mkv"], "ts+mp4.ts": data["testsrc2.ts"] + data["smptebars.mp4"],
                  "mp4+free.mp4": data["testsrc2.mp4"] + box(b"free", data["smptebars.mkv"]), "mp4+mdat.mp4": data["testsrc2.mp4"] + data["smptebars.mp4"][i:i + n]}
        told = {}
        for name, raw in joined.items():
            with open(at(name), "wb") as f:
                f.write(raw)
            probe = rec.ffprobe(at(name))
            scan = rec.caption_scan(at(name), probe)[rec.film_of(probe)["index"]]
            plan = rec.plan_of(probe, rec.record_duration_ms(probe), {"sizeBytes": len(raw), "fixity": {"qh1": rec.qh1(at(name))}})
            told[name] = (scan["complete"], rec.scan_tells_none(scan, plan), rec.scan_tells_none(dict(scan, endsAt=len(raw)), plan))
        t.eq("a film of another container joined to one, or put into a box of it, is in no packet of a scan that ends without an "
             "error: such a scan tells none only of a file that is one film alone, and gives its length; behind a transport stream it is no packet of one, and the scan not complete",
             ({n: x[1] for n, x in told.items()}, [n for n, x in told.items() if x[0] and x[2] and not x[1]]),
             ({n: n.startswith("alone") for n in joined}, [n for n in joined if not n.startswith(("alone", "ts"))]))
        # PQ in the stream and in the container, and the same with another word in the container (its transfer, matrix and primaries), which
        # the probe of one release of ffprobe gives (9.0) and that of another doesn't (8.0)
        hdr = ff("-f", "lavfi", "-i", "testsrc2=size=320x240:rate=25:duration=4", "-vf", "setparams=color_primaries=bt2020:color_trc=smpte2084:colorspace=bt2020nc", "-pix_fmt", "yuv420p", "-c:v", "libx264",
                 "-preset", "ultrafast", "-x264-params", "colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc", at("pq.mkv"))
        body = open(at("pq.mkv"), "rb").read() if hdr else b""
        words_of = [bytes.fromhex(x) for x in ("55ba8110", "55b18109", "55bb8109")]
        other_words = body
        for x in words_of:
            other_words = other_words.replace(x, x[:3] + b"\1", 1)
        with open(at("untold.mkv"), "wb") as f:
            f.write(other_words)
        seen = {}
        for n in ("pq.mkv", "untold.mkv", "testsrc2.mkv", "testsrc2.mp4", "testsrc2.ts"):
            probe = rec.ffprobe(at(n))
            says = rec.film_of(probe).get("color_transfer")
            seen[n] = [says in ("bt709", "smpte2084") if n == "untold.mkv" else says, rec.caption_scan(at(n), probe)[rec.film_of(probe)["index"]].get("firstFrame")]
        noted_by = {"sideData": ["H.26[45] User Data Unregistered SEI message"]}
        light = {"primaries": "bt2020", "transfer": "smpte2084", "matrix": "bt2020nc", **noted_by}
        t.eq("a scan says what the first frame says of its light, whatever its container says",
             (hdr, [(body[:4096].count(x), other_words[:4096].count(x[:3] + b"\1")) for x in words_of], seen), (True, [(1, 1)] * 3, {"pq.mkv": ["smpte2084", light], "untold.mkv": [True, light], **{n: [None, dict(NO_WORD, **noted_by)] for n in ("testsrc2.mkv", "testsrc2.mp4", "testsrc2.ts")}}))
        # the room ffmpeg keeps for an index, zeros behind an MP4, and an attached font the probe lists beside one it can't
        made = ff("-i", at("testsrc2.mkv"), "-c", "copy", "-reserve_index_space", "1000000", at("room.mkv")), \
            ff("-i", at("testsrc2.mkv"), "-c", "copy", "-attach", at("testsrc2.ts"), "-metadata:s:t", "mimetype=font/ttf", "-metadata:s:t", "filename=a.ttf", at("font.mkv"))
        raw = {n: open(at(n), "rb").read() for n in ("room.mkv", "font.mkv")}
        start = raw["font.mkv"].index(bytes.fromhex("18538067")) + 4
        long = int.from_bytes(raw["font.mkv"][start:start + 8], "big") & (1 << 56) - 1
        hidden = item("1941a469", font(big))
        kept_room = raw["room.mkv"].index(bytes(500000))
        cases = {"room.mkv": raw["room.mkv"], "font.mkv": raw["font.mkv"], "zeros.mp4": data["testsrc2.mp4"] + bytes(100000),
                 "a font more.mkv": raw["font.mkv"][:start] + size(long + len(hidden)) + raw["font.mkv"][start + 8:] + hidden,
                 "a room with a film.mkv": raw["room.mkv"][:kept_room + 9] + b"film" * 50000 + raw["room.mkv"][kept_room + 9 + 200000:],
                 "a film behind zeros.mp4": data["testsrc2.mp4"] + bytes(100000) + data["smptebars.mp4"]}
        told = {}
        for name, body in cases.items():
            with open(at(name), "wb") as f:
                f.write(body)
            probe = rec.ffprobe(at(name))
            scan = rec.caption_scan(at(name), probe)[rec.film_of(probe)["index"]]
            plan = rec.plan_of(probe, rec.record_duration_ms(probe), {"sizeBytes": len(body), "fixity": {"qh1": rec.qh1(at(name))}})
            told[name] = (scan["complete"], rec.scan_tells_none(scan, plan), sum(s["codec_type"] == "attachment" for s in probe["streams"]))
        t.eq("a file with room for an index, zeros behind it or an attached font goes as any; one that hides a font its probe doesn't list, or a film "
             "in that room or behind those zeros, is kept, though its scan reads it to its end",
             (made, told), ((True, True), {"room.mkv": (True, True, 0), "font.mkv": (True, True, 1), "zeros.mp4": (True, True, 0), "a font more.mkv": (True, False, 1),
                                           "a room with a film.mkv": (True, False, 0), "a film behind zeros.mp4": (True, False, 0)}))


def test_whole_and_parts(t):
    """A copied picture, HDR10+, a version of two files, chapters, and a file changed in its middle: each keeps its
    original, or is a loss by its own name."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])

    def alike(ask):
        said = [ask(m) for m in readers]
        return said[0] if said == [said[0]] * len(readers) else said
    source, probe, package = whole_title(rec)
    encoded = lambda **kw: changed(package, lambda k: k["renditions"]["video"][0].update(**kw))
    of_encoder = {"hevc_nvenc": encoded(), "h264_nvenc": encoded(encoder="h264_nvenc"), "libx265": encoded(encoder="libx265"),
                  "libx264": encoded(encoder="libx264"), "copy": encoded(encoder="copy"), "one not known": encoded(encoder="hevc_vt"),
                  "null": encoded(encoder=None), "a list": encoded(encoder=["libx264"]),
                  "none given": changed(package, lambda k: k["renditions"]["video"][0].pop("encoder"))}
    t.eq("a package whose top video rendition is no encode of a known encoder keeps its original: copiedPicture",
         {n: alike(lambda m, k=k: gate_of(m, source, probe, k)) for n, k in of_encoder.items()},
         {n: [] if n in ("hevc_nvenc", "h264_nvenc", "libx265", "libx264") else ["copiedPicture"] for n in of_encoder})
    t.eq("and so does one without a video rendition", "copiedPicture" in alike(
        lambda m: gate_of(m, source, probe, changed(package, lambda k: k["renditions"].update(video=[])))), True)

    # HDR10+
    scan_in = lambda s: rec.picture_of(s["streams"])["captionScan"]
    scanned = lambda src, **kw: changed(src, lambda s: scan_in(s).update(**kw))
    pq = whole_title(rec, lambda p: p["streams"][0].update(color_transfer="smpte2084"),
                     lambda k: k["renditions"]["video"][0].update(videoRange="PQ", hdr10Metadata=True))
    listed = whole_title(rec, lambda p: p["streams"][0].update(color_transfer="smpte2084", side_data_list=[
        {"side_data_type": "HDR Dynamic Metadata SMPTE2094-40 (HDR10+)"}]), lambda k: k["renditions"]["video"][0].update(videoRange="PQ", hdr10Metadata=True))
    told = changed(pq[0], lambda s: rec.picture_of(s["streams"])["hdr"].update(format="hdr10plus"))
    ended = lambda src: changed(src, lambda s: rec.picture_of(s["streams"]).update(captionScan={
        "form": 5, "codec": "h264", "complete": False, "captions": False}))
    light = {"in PQ, its scan found none": (pq, []), "in PQ, its scan found it": ((scanned(pq[0], hdr10plus=True), *pq[1:]), ["hdr10Plus"]),
             "its probe lists it": (listed, ["hdr10Plus"]), "its record says it": ((told, *pq[1:]), ["hdr10Plus"]),
             "in PQ, a scan of form 1": ((changed(pq[0], lambda s: (scan_in(s).update(form=1), scan_in(s).pop("hdr10plus"))), *pq[1:]),
                                         ["closedCaptions", "hdr10Plus"]),
             "in PQ, a scan cut short": ((ended(pq[0]), *pq[1:]), ["closedCaptions", "hdr10Plus"]),
             "in SDR, its scan found it": ((scanned(source, hdr10plus=True), probe, package), ["hdr10Plus"]),
             "in PQ, a scan that says it as a text": ((scanned(pq[0], hdr10plus="false"), *pq[1:]), ["closedCaptions", "hdr10Plus"])}
    t.eq("HDR10+ is a loss of its own (hdr10Plus): where a probe, a record or a scan says it, and of a picture in PQ that no scan "
         "looked at for it", {n: alike(lambda m, x=x: gate_of(m, *x)) for n, (x, _) in light.items()}, {n: want for n, (_, want) in light.items()})
    t.eq("a deletion's own scan tells it as the record's does", [alike(lambda m, x=x: gate_of(m, *pq, reads=[{
        "windows": rec.picture_of(pq[0]["streams"])["captionWindows"], "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF,
        "scan": clean_scan(1000.0, hdr10plus=x)}])) for x in (False, True)], [[], ["hdr10Plus"]])
    t.eq("and the record says hdr10plus where the probe lists it", [rec.picture_of(x[0]["streams"])["hdr"]["format"] for x in (listed, pq)],
         ["hdr10plus", "hdr10"])

    # two files
    second_id = "5b0e4f0e-8d0b-5a53-9a4e-7f3f0d3a1c12"
    second, other = changed(source, lambda s: s.update(sourceId=second_id)), changed(probe, lambda p: None)
    ids = [source["sourceId"], second_id]
    twice = lambda **kw: changed(package, lambda k: (k.update(durationMs=2000000, **kw), [  # noqa: E731
        r.update(durationMs=2000000) for r in k["renditions"]["video"] + k["renditions"]["audio"]], k["renditions"]["video"][0].update(pictures=50000),
        [x.update(sourceIds=ids) for x in k["renditions"]["audio"] + k["subtitles"]], [x.update(cues=2 * LINES) for x in k["subtitles"]]))
    of_two = {"names both": twice(sourceIds=ids), "names neither": twice(), "names the first": twice(sourceIds=ids[:1]),
              "names them the other way": twice(sourceIds=ids[::-1]), "names them in a text": twice(sourceIds=" ".join(ids)),
              "names both, as long as the first": changed(package, lambda k: (k.update(sourceIds=ids), [x.update(sourceIds=ids) for x in k["renditions"]["audio"] + k["subtitles"]]))}
    pair = version_of((source, probe), (second, other))

    def both_of(m, k, version=pair, others=()):
        # but soundStart, which every version of two files with a sound in the second has: the next test is of that
        return sorted(set(m.version_gate(version, [source, second], k, None, [k, *others], [probe, other], [[], []])) - {"soundStart"})
    mute = lambda x: changed(x, lambda d: d.update(streams=[s for s in d["streams"] if "audio" not in (s.get("type"), s.get("codec_type"))]))  # noqa: E731
    silent = mute(second), changed(mute(other), lambda p: p["format"].update(nb_streams=2))
    silent[0]["essence"] = dict(rec.source_essence(silent[0]["streams"], []), closedCaptionsKnown=True)
    t.eq("where the sound of the second of two files starts in their package nothing says, so soundStart keeps them; where the second has no sound the first's alone is asked",
         [alike(lambda m, b=b: sorted(m.version_gate(pair, [source, b[0]], of_two["names both"], None, [of_two["names both"]], [probe, b[1]], [[], []])))
          for b in ((second, other), silent)], [["soundStart"], []])
    t.eq("a version of two files is kept until its package names both, in their order (sources), and is as long as both (duration), with the pictures and the lines of both",
         {n: alike(lambda m, k=k: both_of(m, k)) for n, k in of_two.items()},
         {"names both": [], **dict.fromkeys(["names neither", "names the first", "names them the other way", "names them in a text"], ["sources"]),
          "names both, as long as the first": ["duration", "pictures", *(f"subtitleCues:{i}:2" for i in ids)]})
    in_pq = {"primaries": "bt2020", "transfer": "smpte2084", "matrix": "bt2020nc", "sideData": []}
    t.eq("the first frame of each original is asked: one in PQ keeps a version packaged in SDR, whichever of the two it is",
         [alike(lambda m, x=x: sorted(m.version_gate(pair, x, of_two["names both"], None, [of_two["names both"]], [probe, other], [[], []]))) for x in (
             [scanned(source, firstFrame=in_pq), second], [source, scanned(second, firstFrame=in_pq)])], [["hdr10Metadata", "soundStart", "videoRange"]] * 2)
    t.eq("whatever another version's package proves: one made of the first alone keeps both",
         alike(lambda m: both_of(m, package, others=[twice(sourceIds=ids)])),
         sorted(["duration", "pictures", "sources", *(f"{kind}:{i}:{n}" for i in ids for kind, n in (("audioTrack", 1), ("subtitleTrack", 2)))]))
    of_one = {"names it": changed(package, lambda k: k.update(sourceIds=ids[:1])), "names another": changed(package, lambda k: k.update(sourceIds=ids[1:])),
              "null": changed(package, lambda k: k.update(sourceIds=None))}
    t.eq("a package of one file need not name it, and is held to the one it names",
         {n: alike(lambda m, k=k: gate_of(m, source, probe, k)) for n, k in of_one.items()}, {"names it": [], "names another": ["sources"], "null": ["sources"]})
    foreign = changed(package, lambda k: k["scan"]["verified"].update(qh1="sha256:" + "9" * 64))
    t.eq("nor may the file its own scan read be another, though another package proves the original",
         alike(lambda m: gate_of(m, source, probe, foreign, packages=[foreign, package])), ["sources"])
    halves = {k: changed(foreign, lambda p, k=k: p["scan"]["verified"].pop(k)) for k in ("qh1", "sizeBytes")}
    t.eq("whichever of its size and qh1 the scan gives", {n: alike(lambda m, k=k: gate_of(m, source, probe, k, packages=[k, package]))
                                                        for n, k in halves.items()}, dict.fromkeys(halves, ["sources"]))
    scanless = changed(package, lambda k: (k.pop("scan"), k["essence"].pop("scan")))
    of_none = {"names neither": scanless, "names it": changed(scanless, lambda k: k.update(sourceIds=ids[:1])),
               "a scan of no file": changed(package, lambda k: [k["scan"]["verified"].pop(x) for x in ("qh1", "sizeBytes")])}
    t.eq("a package of one file that names neither its source nor, in its scan, the file it read may be made of any, though another "
         "package proves the original", {n: alike(lambda m, k=k: gate_of(m, source, probe, k, packages=[k, package])) for n, k in of_none.items()},
         {"names neither": ["sources"], "names it": [], "a scan of no file": ["sources"]})

    def pair_of(of1=None, of2=None, change=None):
        """What the gate names of a version of two files, each changed (of1, of2, of their probes), and of its package."""
        a, b = whole_title(rec, of1), whole_title(rec, of2)
        a, b = a[:2], (dict(b[0], sourceId=second_id), b[1])
        k = twice(sourceIds=ids)
        if change:
            change(k)
        for x in k["subtitles"]:  # every one with the lines of both, and every script: these cases are of the tracks
            x.update(cues=2 * LINES, emptyCues=0)
            if isinstance(x.get("styled"), dict):
                x["styled"].update(cues=2 * LINES, emptyCues=0)
        k["essence"] = rec.package_essence(k, None, None)
        return alike(lambda m: sorted(set(m.version_gate(version_of(a, b), [a[0], b[0]], k, None, [k], [a[1], b[1]], [[], []])) - {"soundStart"}))
    font = lambda i: {"index": i, "codec_type": "attachment", "codec_name": "ttf", "disposition": {}, "tags": {"mimetype": "font/ttf", "filename": f"{i}.ttf"}}  # noqa: E731
    with_fonts = lambda *at: (lambda p: p["streams"].extend(font(i) for i in at))  # noqa: E731
    files = lambda *of: (lambda k: k.update(fonts=[dict({"path": f"subs/{n}.ttf", "format": "ttf", "names": []}, **x) for n, x in enumerate(of)]))  # noqa: E731
    at3 = lambda *names: dict({"sourceStreamIndex": 3}, **({"sourceIds": list(names)} if names else {}))  # noqa: E731
    keys = lambda kind, *of: [f"{kind}:{ids[n]}:{i}" for n, i in of]  # noqa: E731
    fonts = {"each its own, one kept that says no file": ((with_fonts(3), with_fonts(3), files(at3())), keys("font", (0, 3), (1, 3))),
             "one kept, of the first": ((with_fonts(3), with_fonts(3), files(at3(ids[0]))), keys("font", (1, 3))),
             "both kept": ((with_fonts(3), with_fonts(3), files(at3(ids[0]), at3(ids[1]))), []), "one of both": ((with_fonts(3), with_fonts(3), files(at3(*ids))), []),
             "the second's three, one kept": ((with_fonts(3), with_fonts(3, 4, 5), files(at3(*ids))), keys("font", (1, 4), (1, 5))),
             "none kept": ((with_fonts(3), None, None), sorted([*keys("font", (0, 3)), "fonts"]))}
    t.eq("each font of each of two originals is lost by itself, under its original's name, and a file that doesn't say whose it is is "
         "neither's", {n: pair_of(*x) for n, (x, _) in fonts.items()}, {n: want for n, (_, want) in fonts.items()})
    styled = lambda p: p["streams"][2].update(codec_name="ass")  # noqa: E731
    more_styled = lambda p: (styled(p), p["streams"].append(dict(copy.deepcopy(p["streams"][2]), index=3)))  # noqa: E731
    script = lambda **kw: (lambda k: k["subtitles"][0].update(styled=dict({"path": "subs/0.ass", "format": "ass"}, **kw)))  # noqa: E731
    plain = lambda k: k["subtitles"].append(dict(copy.deepcopy(k["subtitles"][0]), id="s1", path="subs/1.vtt", sourceStreamIndex=3))  # noqa: E731
    scripts = {"both in one script": ((styled, styled, script(sourceIds=ids)), []), "one that says no file": ((styled, styled, script()), keys("styledSubtitle", (0, 2), (1, 2))),
               "the second has two, one kept plain": ((None, more_styled, lambda k: (plain(k), script(sourceIds=ids[1:])(k))), keys("styledSubtitle", (1, 3)))}
    t.eq("and so is each styled subtitle", {n: pair_of(*x) for n, (x, _) in scripts.items()}, {n: want for n, (_, want) in scripts.items()})
    german = lambda p: p["streams"].append({"index": 3, "codec_type": "audio", "codec_name": "aac", "channels": 2, "disposition": {}, "tags": {"language": "ger"}})  # noqa: E731
    made = lambda n, **kw: (lambda k: k["renditions"]["audio"].append(dict(copy.deepcopy(k["renditions"]["audio"][0]), id=f"a{len(k['renditions']['audio'])}", dir="hls/a1", language="de", sourceStreamIndex=3, durationMs=n, **kw)))  # noqa: E731
    t.eq("a sound of the second file alone ends behind the first file; one of the first alone where it ends there; and one of both without a rendition "
         "is lost twice", {"the second's, to the end": pair_of(None, german, made(2000000)), "the second's, as long as that file": pair_of(None, german, made(1000000)),
                           "the first's, as long as that file": pair_of(german, None, made(1000000)), "neither's kept": pair_of(german, german)},
         {"the second's, to the end": [], "the second's, as long as that file": ["duration"], "the first's, as long as that file": [],
          "neither's kept": sorted(["audioLanguages:de", *keys("audioTrack", (0, 3), (1, 3))])})
    third = lambda p: p["streams"][0].update(index=3)  # noqa: E731
    of_third = lambda k: k["renditions"]["video"][0].update(sourceStreamIndex=3)  # noqa: E731
    t.eq("the picture is made of the film of every original: one whose film is another stream in either keeps both",
         {n: "sources" in pair_of(*x) for n, x in {"both 0": (None, None), "both 3": (third, third, of_third), "the second's 3": (None, third), "the first's 3": (third, None),
                                                   "the second's 3, made of 3": (None, third, of_third)}.items()},
         {"both 0": False, "both 3": False, "the second's 3": True, "the first's 3": True, "the second's 3, made of 3": True})
    # at one index of each another sound, or another subtitle: nothing but the rendition's own word says whose it is
    unnamed = lambda change: (lambda k: (change(k), k["renditions"]["audio"][-1].pop("sourceIds"), k["subtitles"][-1].pop("sourceIds")))  # noqa: E731
    both_made = lambda *of: (lambda k: [made(2000000, **x)(k) for x in of])  # noqa: E731
    line = lambda p: p["streams"].append({"index": 3, "codec_type": "subtitle", "codec_name": "subrip", "disposition": {}, "tags": {"language": "ger"}})  # noqa: E731
    lines = lambda *of: (lambda k: k["subtitles"].extend(dict(copy.deepcopy(k["subtitles"][0]), id=f"s{n}", path=f"subs/{n}.vtt", language="de", sourceStreamIndex=3, **x) for n, x in enumerate(of, 1)))  # noqa: E731
    nobody = lambda k: [x.pop("sourceIds") for x in k["renditions"]["audio"] + k["subtitles"]]  # noqa: E731
    six_of = lambda p: (german(p), p["streams"][3].update(channels=6))  # noqa: E731
    whose = {"one rendition of the sound of each, the first's": ((german, german, made(2000000, sourceIds=ids[:1])), keys("audioTrack", (1, 3))),
             "one that says no original": ((german, german, unnamed(made(2000000))), sorted([*keys("audioTrack", (0, 3), (1, 3)), *keys("subtitleTrack", (0, 2), (1, 2))])),
             "one that holds both": ((german, german, made(2000000)), []), "one of each": ((german, german, both_made({"sourceIds": ids[:1]}, {"sourceIds": ids[1:]})), []),
             "one of each, the second's of fewer channels": ((german, six_of, both_made({"sourceIds": ids[:1], "channels": 6}, {"sourceIds": ids[1:]})), keys("audioChannels", (1, 3))),
             "one that names its original in a text": ((german, None, made(1000000, sourceIds=ids[0])), keys("audioTrack", (0, 3))),
             "one subtitle of the two, the second's": ((line, line, lines({"sourceIds": ids[1:]})), keys("subtitleTrack", (0, 3))),
             "a subtitle of each": ((line, line, lines({"sourceIds": ids[:1]}, {"sourceIds": ids[1:]})), []),
             "a companion of the first's alone": ((german, six_of, lambda k: (made(2000000)(k), k["renditions"].update(audioSurround=[dict(
                 copy.deepcopy(k["renditions"]["audio"][1]), id="s0", dir="hls/s0", channels=6, sourceIds=ids[:1])]))), keys("audioChannels", (1, 3))),
             "none of them says": ((None, None, nobody), sorted([*keys("audioTrack", (0, 1), (1, 1)), *keys("subtitleTrack", (0, 2), (1, 2))]))}
    t.eq("of two originals a rendition of a sound and a subtitle are of those they name (sourceIds): another sound or subtitle at the same index of the "
         "other is lost, under its name", {n: pair_of(*x) for n, (x, _) in whose.items()}, {n: want for n, (_, want) in whose.items()})
    alone = lambda **kw: changed(package, lambda k: [x.update(**kw) for x in k["renditions"]["audio"] + k["subtitles"]])  # noqa: E731
    t.eq("of one original they need not say it, and are held to what they say", {n: alike(lambda m, k=k: gate_of(m, source, probe, k)) for n, k in {
        "nothing": package, "it": alone(sourceIds=ids[:1]), "another": alone(sourceIds=ids[1:]), "null": alone(sourceIds=None)}.items()},
         {"nothing": [], "it": [], "another": ["audioTrack:1", "subtitleTrack:2"], "null": ["audioTrack:1", "subtitleTrack:2"]})
    t.eq("a package's record keeps whose stream a script, a font, a sound and a subtitle hold where its manifest gives ids, and nothing where it doesn't",
         [[x.get("sourceIds") for x in (rec.font_file({"path": "a", "sourceIds": v}), rec.styled_original({"path": "a", "format": "ass", "sourceIds": v}),
                                        rec.audio_rendition({"sourceIds": v}, 0), rec.subtitle_rendition({"sourceIds": v}, 0))]
          for v in (ids, ids[:1] * 2, [], "x", ["x"], None)], [[ids] * 4] + [[None] * 4] * 5)
    nameless = {repr(i): changed(source, lambda s, i=i: s.update(sourceId=i)) for i in (None, "", 7)}
    t.eq("a source that has no name is named by no version", {n: alike(lambda m, s=s: "sources" in gate_of(m, s, probe, package))
                                                             for n, s in nameless.items()}, dict.fromkeys(nameless, True))
    t.eq("nor is one named twice", alike(lambda m: sorted(m.version_gate(
        dict(pair, sourceIds=ids[:1] * 2), [source, source], twice(sourceIds=ids[:1] * 2), None, [twice(sourceIds=ids[:1] * 2)], [probe, probe], [[], []]))), ["soundStart", "sources"])
    one = version_of((source, probe))
    versions = {"none": {}, "no list": dict(one, sourceIds=ids[0]), "an empty one": dict(one, sourceIds=[]), "another": dict(one, sourceIds=ids[1:]),
                "both, one record": dict(one, sourceIds=ids), "one twice": dict(one, sourceIds=ids[:1] * 2)}
    t.eq("a version whose sources can't be read, or are not those of the records, keeps them",
         {n: alike(lambda m, v=v: sorted(m.version_gate(v, [source], package, None, [package], [probe], [[]]))) for n, v in versions.items()},
         dict.fromkeys(versions, ["sources"]))
    t.eq("no version at all too", alike(lambda m: sorted(m.version_gate(None, [source], package, None, [package], [probe], [[]]))), ["sources"])

    # chapters
    marked = whole_title(rec, lambda p: p.update(chapters=[{"id": i, "start_time": str(i * 60), "end_time": str(i * 60 + 60), "tags": {}} for i in range(12)]))
    full = version_of(marked[:2])
    kept = lambda n, **kw: dict(full, chapters=full["chapters"][:n], **kw)
    t.eq("a version that keeps fewer chapters than its original has loses them: chapters",
         [alike(lambda m, v=v: gate_of(m, *marked, version=v)) for v in (full, kept(11), kept(0), dict(full, chapters=None), dict(full, chapters=[{}] * 12),
                                                                         dict(full, chapters=full["chapters"][:1] * 12))],
         [[], *[["chapters"]] * 5])

    # chapters its file holds and its probe doesn't list: another edition's, one in a chapter, two of one time
    told = lambda x, n: changed(x[0], lambda s: (scan_in(s).update(chapters=n), n is None and scan_in(s).pop("chapters")))  # noqa: E731
    in_mp4 = whole_title(rec, lambda p: p["format"].update(format_name=rec.CHAPTER_CONTAINER))
    of_two_scans = lambda n: [{"windows": rec.picture_of(source["streams"])["captionWindows"], "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0,  # noqa: E731
                               **READ_OF, "scan": clean_scan(1000.0, chapters=n)}]
    t.eq("an original whose Matroska file holds other than as many chapters as its probe lists, or whose scan doesn't count them, loses some by their name: chapters",
         {n: alike(lambda m, x=x: gate_of(m, *x[0], **(x[1] if len(x) > 1 else {}))) for n, x in {
             "as many": (marked,), "more": ((told(marked, 13), *marked[1:]),), "fewer": ((told(marked, 11), *marked[1:]),), "none listed": ((told((source,), 2), probe, package),),
             "not counted": ((told(marked, None), *marked[1:]),), "none listed, not counted": ((told((source,), None), probe, package),),
             "a deletion's own scan": ((source, probe, package), {"reads": of_two_scans(3)}), "an MP4's, not counted": ((told(in_mp4, None), *in_mp4[1:]),)}.items()},
         {"as many": [], **dict.fromkeys(("more", "fewer", "none listed", "not counted", "none listed, not counted", "a deletion's own scan"), ["chapters"]), "an MP4's, not counted": []})
    why = [rec.version_gate(version_of((told(marked, n), marked[1])), [told(marked, n)], marked[2], None, [marked[2]], [marked[1]], [[]])["chapters"] for n in (13, None)]
    t.eq("and it says so in words a person can go by", ["13 chapters" in why[0], "lists 12" in why[0], "edition" in why[0], "not told" in why[1]], [True] * 4)
    fewer = rec.version_gate(kept(11), [told(marked, 13)], marked[2], None, [marked[2]], [marked[1]], [[]])["chapters"]
    t.eq("both, where the version keeps fewer too", ["keeps 11" in fewer, "13 chapters" in fewer], [True] * 2)

    # the whole file
    middle = "sha256:" + "5d" * 32
    proof = lambda k, **kw: changed(k, lambda x: x["scan"]["verified"].update(**kw))
    fixed = lambda value: changed(source, lambda s: s["file"]["fixity"].update(sha256=value))
    held = ["closedCaptions", "interlaced"]
    whole = {"the same in both": (source, package, []), "another in the read-through": (source, proof(package, sha256=middle), held),
             "none in the read-through": (source, changed(package, lambda k: k["scan"]["verified"].pop("sha256")), ["interlaced"]),
             "one that is none": (source, proof(package, sha256="5c" * 32), ["interlaced"]),
             "another in the caption scan": (scanned(source, sha256=middle), package, held),
             "none in the caption scan": (changed(source, lambda s: scan_in(s).pop("sha256")), package, ["closedCaptions"]),
             "the record's the same": (fixed(WHOLE), package, []), "the record's another": (fixed(middle), package, held),
             "the record's null": (fixed(None), package, held)}
    t.eq("a file changed in its middle has the same size and qh1, so the caption scan and the read-through each give the sha256 of "
         "every byte, and they are one, the record's too where it gives one",
         {n: alike(lambda m, s=s, k=k: [x for x in gate_of(m, s, probe, k) if x != "records"]) for n, (s, k, _) in whole.items()},
         {n: want for n, (_, _, want) in whole.items()})
    again = lambda sha: [{"windows": rec.picture_of(source["streams"])["captionWindows"], "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0,  # noqa: E731
                          **READ_OF, "scan": clean_scan(1000.0, sha256=sha)}]
    t.eq("the scan of a deletion's own read is held to them as well",
         [alike(lambda m, x=x: gate_of(m, source, probe, package, reads=again(x))) for x in (WHOLE, middle)], [[], held])
    stray = changed(source, lambda s: s["file"].update(qh1=ORIGINAL["fixity"]["qh1"], fixity={"qh1": "sha256:" + "9" * 64}))
    t.eq("a qh1 beside a record's fixity is not read: the fixity's is the file's", alike(lambda m: gate_of(m, stray, probe, package)),
         [*held, "sources"])

    # what is asked with the records
    asked = lambda probes, reads: alike(lambda m: sorted(m.version_gate(one, [source], package, None, [package], probes, reads)))
    t.eq("a deletion's reads that are no list are one that can't be read; probes or reads that are not one for each original keep "
         "it too, and none given are none",
         {"none given": asked([probe], []), "none of it": asked([probe], [[]]), "null": asked([probe], [None]), "an object": asked([probe], [{}]),
          "a text": asked([probe], ["[]"]), "two for one": asked([probe], [[], []]), "a second probe": asked([probe, probe], [[]])},
         {"none given": [], "none of it": [], **dict.fromkeys(["null", "an object", "a text"], held), "two for one": ["records"],
          "a second probe": ["records"]})
    unsaid = {"left out": changed(source, lambda s: s["essence"].pop("closedCaptionsKnown")), "false": changed(source, lambda s: s["essence"].update(
        closedCaptionsKnown=False)), "a text": changed(source, lambda s: s["essence"].update(closedCaptionsKnown="true"))}
    t.eq("a record that does not itself state that its closed captions are known keeps its original, though its streams know them",
         {n: alike(lambda m, s=s: gate_of(m, s, probe, package)) for n, s in unsaid.items()}, dict.fromkeys(unsaid, ["records"]))
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "o.mkv")
        with open(path, "wb") as f:
            f.write(b"x" * 300000)
        def seen():
            with open(path, "rb") as f:
                st = os.fstat(f.fileno())
                return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns), rec.sha256_of(f), rec.qh1_of(f)

        def still(*a):
            with open(path, "rb") as f:
                return rec.still_the_file(f, *a)
        at, made, ends = seen()
        first = [still(made), still("sha256:" + "0" * 64), still(None), made == "sha256:" + digest(path)]
        with open(path, "r+b") as f:
            f.seek(150000)
            f.write(b"y")
        os.utime(path, ns=(at[3], at[3]))
        now = seen()
        t.eq("right before a deletion the file is the one that was read where its bytes make the sha256, and by nothing else: one written over in its "
             "middle is not, though its inode, its size, its time, set back, and its qh1 are the same",
             (first, still(made), now[0] == at, now[2] == ends), ([True, False, False, True], False, True, True))
        with open(path, "wb") as f:
            f.write(b"x" * 300000)
        # the one check of whoever deletes: the original's file and every file of the package that stands for it
        folder, named = os.path.join(tmp, "v"), ordinary_package()

        def packaged(files=named[1], of=named[0], links=(), originals=(), listed=(), **kw):
            """The folder of a version whose package is of, of files, those of links links to what they give; originals are the
            names it says it keeps an original by, listed those its checksums list too."""
            shutil.rmtree(folder, ignore_errors=True)
            files = {**files, "version.json": json.dumps({"originalFiles": list(originals)}).encode()}
            for n, body in files.items():
                os.makedirs(os.path.dirname(os.path.join(folder, n)), exist_ok=True)
                if n in links:
                    os.symlink(body, os.path.join(folder, n))
                else:
                    with open(os.path.join(folder, n), "wb") as f:
                        f.write(body)
            data, sums = rec.checksums([(n, digest(os.path.join(folder, n)), os.path.getsize(os.path.join(folder, n))) for n in files if n not in originals or n in listed])
            with open(os.path.join(folder, rec.SUMS), "wb") as f:
                f.write(data)
            doc = dict({"state": "complete", **of, "checksums": sums}, **kw)
            jwrite(os.path.join(folder, "package.json"), doc)
            with open(os.path.join(folder, ".complete"), "w") as f:
                f.write("sha256:" + digest(os.path.join(folder, "package.json")) + "\n")
            return doc

        def damage(name, data=None):
            def do():
                p = os.path.join(folder, name)
                os.remove(p)
                if data is not None:
                    with open(p, "wb") as f:
                        f.write(data)
            return do
        asked_with, problems = packaged(), {}
        whole_sha = "sha256:" + digest(path)
        for n, do in {"nothing": lambda: None, "a segment gone": damage("hls/v0/seg-00001.m4s"), "a segment of other bytes": damage("hls/v0/seg-00001.m4s", b"hls/v0/seg-00002.m4s"),
                      "no marker": damage(".complete"), "no checksums": damage(rec.SUMS), "no version": damage("version.json"), "no record": damage("package.json"),
                      "a record that can't be read": damage("package.json", b"{"), "a stale one": lambda: packaged(state="stale"),
                      "pending": lambda: packaged(checksums={"pending": True, "files": 3, "bytes": 0}), "no folder": lambda: shutil.rmtree(folder)}.items():
            packaged()
            do()
            problems[n] = bool(rec.deletion_problems(path, whole_sha, folder, asked_with))
        problems["a stale one the gate was asked with"] = bool(rec.deletion_problems(path, whole_sha, folder, packaged(state="stale")))
        packaged()
        problems.update({"another record than the gate's": bool(rec.deletion_problems(path, whole_sha, folder, dict(asked_with, role="canonical"))),
                         "no record of the gate's": bool(rec.deletion_problems(path, whole_sha, folder, None)),
                         "another original": bool(rec.deletion_problems(path, "sha256:" + "0" * 64, folder, asked_with)),
                         "no original": bool(rec.deletion_problems(path + "x", whole_sha, folder, asked_with)), "a folder for it": bool(rec.deletion_problems(tmp, whole_sha, folder, asked_with))})
        t.eq("whoever deletes asks one question (deletion_problems): whether the original is the file that was read, and the package the gate was "
             "asked with is there, whole, with every file of the bytes it was hashed with", problems, {n: n != "nothing" for n in problems})

        # a package whose chain is whole, round less than its record names
        asked = lambda then=lambda: None, **kw: (lambda k: (then(), rec.deletion_problems(path, whole_sha, folder, k))[1])(packaged(**kw))  # noqa: E731
        without = lambda *names: {n: b for n, b in named[1].items() if not n.startswith(names)}  # noqa: E731
        emptied = lambda name: {**named[1], name: b""}  # noqa: E731
        of = lambda change: changed(named[0], change)  # noqa: E731
        lacking = {"a rung's folder": without("hls/v1/"), "the sound's": without("hls/a0/"), "the companion's": without("hls/a1/"), "its last segment": without("hls/a1/seg"),
                   "one of two segments": without("hls/v0/seg-00002"), "an init": without("hls/v0/init"), "a playlist": without("hls/a0/playlist"),
                   "the subtitle": without("subs/0.vtt"), "its script": without("subs/0.ass"), "its rendition": without("hls/s0/"), "the pictures of the VobSub": without("subs/1.sub"),
                   "the subtitle without a cue": without("subs/2.sup"), "the font": without("subs/fonts/"), "the master playlist": without("hls/master"), "the thumbnails": without("trickplay/thumb"),
                   "a segment without bytes": emptied("hls/v0/seg-00002.m4s"), "a script without": emptied("subs/0.ass"), "a font without": emptied("subs/fonts/3.ttf"),
                   "an init without": emptied("hls/a0/init.mp4"), "its segments, deeper": {**without("hls/a0/seg"), "hls/a0/b/seg-00001.m4s": b"1", "hls/a0/b/seg-00002.m4s": b"2"},
                   "a segment, two playlists more": {**without("hls/v0/seg-00002"), "hls/v0/b.m3u8": b"b", "hls/v0/c.m3u8": b"c"}}
        said = {n: asked(files=files) for n, files in lacking.items()}
        t.eq("a package that holds all its record names lets its original go; one whose checksums list as much as there is, and that lacks a rendition, "
             "a segment, a subtitle, a script, a font or a playlist its record names, keeps it: whole by its chain, and named by one reason",
             (asked(), {n: len(x) for n, x in said.items()}), ([], dict.fromkeys(lacking, 1)))
        renditions = lambda kind, value: of(lambda k: k["renditions"].update({kind: value}))  # noqa: E731
        first = lambda **kw: of(lambda k: k["renditions"]["audio"][0].update(kw))  # noqa: E731
        records = {"no rendition": of(lambda k: k.pop("renditions")), "no video": renditions("video", []), "a rendition that is none": renditions("audio", ["hls/a0"]),
                   "renditions that are no list": renditions("audio", {}), "subtitles that are none": of(lambda k: k.update(subtitles="subs/0.vtt")),
                   "fonts that are none": of(lambda k: k.update(fonts=[None])), "a folder without a name": first(dir=None), "an empty name": first(dir=""),
                   "another's folder": first(dir="hls/v0"), "a folder out of the package": first(dir="../hls/a0"), "no count of segments": of(lambda k: k["renditions"]["audio"][0].pop("segments")),
                   "none": first(segments=0), "a count that is a text": first(segments="2"), "more than there are": first(segments=3),
                   "another's file": of(lambda k: k["subtitles"][1].update(path="subs/0.vtt", format="webvtt")), "another's rendition": of(lambda k: k["subtitles"][1].update(hls="hls/a0")),
                   "a script without a name": of(lambda k: k["subtitles"][0].update(styled={})), "a font without one": of(lambda k: k["fonts"].append({})),
                   "a trailer that is not there": of(lambda k: k.update(trailers=[{"manifestPath": "trailers/0/master.m3u8"}])), "a master without one": of(lambda k: k.update(hls={}))}
        t.eq("so does a record whose renditions, subtitles or fonts can't be read, or are two times one file",
             {n: bool(asked(of=x)) for n, x in records.items()}, dict.fromkeys(records, True))
        t.eq("a package names no more than it has: without subtitles, fonts, thumbnails and a master in its record it goes as well",
             asked(of={"renditions": named[0]["renditions"]}), [])

        # the playlist of a rendition says what it is made of, and the folder is asked for that
        whole_list = named[1]["hls/v0/playlist.m3u8"]
        a_part = named[1]["hls/v0/seg-00002.m4s"]
        said_so = lambda new, was=b"seg-00002.m4s": {**named[1], "hls/v0/playlist.m3u8": whole_list.replace(was, new)}  # noqa: E731
        two = b"#EXTINF:6.000,\nseg-00002.m4s\n"
        lists = {"a segment gone, a stray file in its place": {**without("hls/v0/seg-00002"), "hls/v0/seg-00002.m4s.tmp": a_part}, "a list of nothing": {**named[1], "hls/v0/playlist.m3u8": b"\n"},
                 "one without an end": said_so(b"", b"#EXT-X-ENDLIST\n"), "one that ends before its last": said_so(b"#EXT-X-ENDLIST\n" + two, two), "one that ends, and goes on": said_so(b"#EXT-X-ENDLIST\n" + two, two + b"#EXT-X-ENDLIST\n"),
                 "one that is none": said_so(b"#EXTM4U", b"#EXTM3U"), "the pictures' list alone": {**without("hls/v0/playlist"), "hls/v0/iframes.m3u8": whole_list},
                 "one of more than the record says": {**named[1], "hls/v0/seg-00003.m4s": a_part, "hls/v0/playlist.m3u8": playlist_of(3)}, "of fewer": {**named[1], "hls/v0/playlist.m3u8": playlist_of(1)},
                 "a segment without a duration": said_so(b"seg-00002.m4s", two[:-1]), "a duration without one": said_so(b"#EXTINF:6.000,\n", two), "one segment twice": said_so(b"seg-00001.m4s"),
                 "one said to be missing": said_so(b"#EXT-X-GAP\n" + two, two), "one of another folder": said_so(b"../v1/seg-00001.m4s"), "of another machine": said_so(b"http://example.org/seg-00002.m4s"),
                 "one deeper": {**said_so(b"b/seg-00002.m4s"), "hls/v0/b/seg-00002.m4s": a_part}, "one by an escape": {**said_so(b"seg%2D2.m4s"), "hls/v0/seg%2D2.m4s": a_part},
                 "no init named": said_so(b"", b'#EXT-X-MAP:URI="init.mp4"\n'), "one that is not there": said_so(b"init-2.mp4", b"init.mp4"), "one of another folder's": said_so(b"../a0/init.mp4", b"init.mp4"),
                 "two, one without a name": said_so(b"#EXT-X-MAP:URI=init.mp4\n" + two, two), "a key elsewhere": said_so(b'#EXT-X-KEY:METHOD=AES-128,URI="https://example.org/key"\n' + two, two),
                 "the init for a segment": said_so(b"init.mp4"), "a segment of a byte": {**named[1], "hls/v0/seg-00002.m4s": b"\n"}, "one cut short": {**named[1], "hls/v0/seg-00002.m4s": a_part[:-1]}, "one whose second fragment is": {**named[1], "hls/v0/seg-00002.m4s": a_part + a_part[:-1]},
                 "one without samples": {**named[1], "hls/v0/seg-00002.m4s": mp4_box(b"moof", b"m") + mp4_box(b"mdat")}, "an init cut short": {**named[1], "hls/v0/init.mp4": named[1]["hls/v0/init.mp4"][:-1]},
                 "a subtitle's rendition without its segment": without("hls/s0/seg"), "without an end": {**named[1], "hls/s0/playlist.m3u8": playlist_of(1, "vtt", False)[:-15]},
                 "a list of other letters": {**named[1], "hls/v0/playlist.m3u8": b"\xff" + whole_list},
                 "a part of a segment": said_so(b"#EXT-X-BYTERANGE:9@0\n" + two[15:], two[15:]), "a part of an init": said_so(b'"init.mp4",BYTERANGE="9@0"', b'"init.mp4"'), "one of key frames": said_so(b"#EXT-X-I-FRAMES-ONLY\n" + two, two),
                 "one of renditions": said_so(b"#EXT-X-STREAM-INF:BANDWIDTH=1\n" + two, two), "segments skipped": said_so(b"#EXT-X-SKIP:SKIPPED-SEGMENTS=3\n" + two, two), "a key without a place": said_so(b"#EXT-X-KEY:METHOD=SAMPLE-AES\n" + two, two),
                 "a key that is there": {**said_so(b'#EXT-X-KEY:METHOD=AES-128,URI="key"\n' + two, two), "hls/v0/key": b"k" * 16}, "a line no one knows": said_so(b"#EXT-X-OTHER\n" + two, two), "one that began before": said_so(b"#EXT-X-MEDIA-SEQUENCE:3\n" + two, two),
                 "an init behind the first segment": {**named[1], "hls/v0/playlist.m3u8": whole_list.replace(b'#EXT-X-MAP:URI="init.mp4"\n', b"").replace(two, b'#EXT-X-MAP:URI="init.mp4"\n' + two)},
                 "a duration of 0": said_so(b"#EXTINF:0.000,\nseg-00002", b"#EXTINF:6.000,\nseg-00002"), "one that is no number": said_so(b"#EXTINF:x,\nseg-00002", b"#EXTINF:6.000,\nseg-00002"),
                 "one without an end": said_so(b"#EXTINF:inf,\nseg-00002", b"#EXTINF:6.000,\nseg-00002"), "another line at its end": said_so(b"# a word\n", b"#EXT-X-ENDLIST\n"),
                 "both durations before both": {**named[1], "hls/v0/playlist.m3u8": whole_list.replace(b"seg-00001.m4s\n#EXTINF:6.000,\n", b"#EXTINF:6.000,\nseg-00001.m4s\n")}}
        t.eq("a rendition whose playlist is not whole, or names what is not there, in its own folder, listed and whole, keeps the original: whatever else lies there",
             {n: len(asked(files=x)) for n, x in lists.items()}, dict.fromkeys(lists, 1))
        ordinary = {"lines that end otherwise": {**named[1], "hls/v0/playlist.m3u8": whole_list.replace(b"\n", b"\r\n") + b"\r\n\r\n"}, "a stray file beside them": {**named[1], "hls/v0/notes.txt": b"n"},
                    "a break between two": said_so(b"#EXT-X-DISCONTINUITY\n" + two, two), "a second init for the second": {**said_so(b'#EXT-X-MAP:URI="init-2.mp4"\n' + two, two), "hls/v0/init-2.mp4": named[1]["hls/v0/init.mp4"]},
                    "lines that say nothing of its files": said_so(b"#EXT-X-MEDIA-SEQUENCE:0\n#EXT-X-INDEPENDENT-SEGMENTS\n# a word\n#EXTINF:6.000,a title\nseg-00001", b"#EXTINF:6.000,\nseg-00001"),
                    "the pictures of a VobSub without a cue": {**named[1], "subs/1.sub": b"", "subs/1.idx": b""}}
        t.eq("and an ordinary one goes", {n: asked(files=x) for n, x in ordinary.items()}, dict.fromkeys(ordinary, []))

        t.eq("nor does a number of segments that is no count, though it be equal",
             {str(n): len(asked(of=of(lambda k, n=n: k["renditions"]["audioSurround"][0].update(segments=n)))) for n in (True, 1.0, 1)}, {"True": 1, "1.0": 1, "1": 0})

        # how long a playlist lasts, against the length its rendition's record says
        def lasting(durations, ends, kind="video", n=0, more=()):
            """What is wrong with the package a rendition of which has segments of durations, a text each, and says it ends at ends; more are files beside."""
            d = named[0]["renditions"][kind][n]["dir"]
            files = {**without(f"{d}/seg-", f"{d}/init", f"{d}/playlist"), **segments_of(d, len(durations)), f"{d}/playlist.m3u8": playlist_of(len(durations), lasts=durations), **dict(more)}
            return asked(files=files, of=of(lambda k: k["renditions"][kind][n].update(segments=len(durations), durationMs=ends)))
        half = ["6.000"] * 4
        each = {("video", 0): "hls/v0", ("video", 1): "hls/v1", ("audio", 0): "hls/a0", ("audioSurround", 0): "hls/a1"}
        t.eq("a rendition whose segments together are shorter than its record says it is keeps the original, and both lengths are named: the top one, a lower one, a sound and its companion",
             {k: lasting(half, 48000, *k) for k in each},
             {k: [f"the folder of renditions.{k[0]}[{k[1]}], {d!r}, lasts 24.000 s by its playlist, and its record says 48000 ms"] for k, d in each.items()})
        t.eq("and one as long as it says goes", {k: lasting(half, 24000, *k) for k in each}, {k: [] for k in each})
        t.eq("a length that is missing or can't be read is none a playlist comes to",
             {repr(x): [w.partition(", lasts ")[2] for w in lasting(half, x)] for x in (None, "24000", True, 0, -1, [24000])},
             {repr(x): [f"24.000 s by its playlist, and its record says {x!r} ms"] for x in (None, "24000", True, 0, -1, [24000])})
        t.eq("nor is one its record doesn't have", len(asked(of=of(lambda k: k["renditions"]["video"][1].pop("durationMs")))), 1)
        t.eq("a duration of 400 digits, which would be longer than any film, is none", len(lasting(["6.000", "9" * 400], 48000)), 1)
        t.eq("half a second is let pass, and half a millisecond for each duration, as each is written to the millisecond",
             [len(lasting(x, ends)) for x, ends in ((half, 24501), (half, 24503), (["6.006"] * 400, 2403050), (["6.006"] * 400, 2403150))], [0, 1, 0, 1])
        # the durations the packager's muxer writes of ordinary films
        ordinary = {"a sound longer than the picture": lasting([*["6.016"] * 4, "4.928"], 28992, "audio"), "one shorter": lasting(["6.016", "2.987"], 9003, "audio"),
                    "a last segment of one picture": lasting([*["6.000"] * 4, "0.040"], 24040), "one of a sound's last packet": lasting([*["6.016"] * 4, "0.021"], 24085, "audio"),
                    "a first one that is long": lasting(["8.342", "4.171", "0.501"], 13014), "a list of key frames of less": lasting(half, 24000, more={
                        "hls/v0/iframes.m3u8": b'#EXTM3U\n#EXT-X-I-FRAMES-ONLY\n#EXT-X-MAP:URI="init.mp4"\n#EXTINF:2.000,\n#EXT-X-BYTERANGE:9@0\nseg-00001.m4s\n#EXT-X-ENDLIST\n'}.items()),
                    "subtitles that end early": lasting(half, 24000, more={"hls/s0/playlist.m3u8": playlist_of(1, "vtt", False, ["3.000"])}.items()),
                    "subtitles that end late": lasting(half, 24000, more={"hls/s0/playlist.m3u8": playlist_of(1, "vtt", False, ["41.000"])}.items()),
                    "a playlist longer than its record says": lasting(half, 23000)}
        t.eq("an ordinary film goes, whatever of it is longer or shorter than the rest", ordinary, dict.fromkeys(ordinary, []))
        film_, seen_, claimed = whole_title(rec)
        rows_ = {}
        for n, (many, ends) in {"the film": (167, 1000000), "half of it, as its record says": (84, 504000), "half of it, and its record says the whole": (84, 1000000)}.items():
            less = changed(claimed, lambda k: [r.update(segments=many, durationMs=ends) for kind in ("video", "audio") for r in k["renditions"][kind]])
            dirs = [r["dir"] for kind in ("video", "audio") for r in less["renditions"][kind]]
            rows_[n] = (gate_of(rec, film_, seen_, less), len(asked(of=less, files={"subs/0.vtt": b"WEBVTT", **{
                p: body for d in dirs for p, body in {**segments_of(d, many), f"{d}/playlist.m3u8": playlist_of(many)}.items()}})))
        t.eq("a package of half a film keeps its original: by its record where that says so, and by its files where it says it is whole",
             rows_, {"the film": ([], 0), "half of it, as its record says": (["duration"], 0), "half of it, and its record says the whole": ([], 2)})

        # an original in its version's own folder: its checksums are of the record and the package
        own = {**named[1], "original.mkv": open(path, "rb").read()}
        inside = lambda name="original.mkv", then=lambda: None, **kw: (  # noqa: E731
            lambda k: (then(), rec.deletion_problems(os.path.join(folder, name), whole_sha, folder, k))[1])(packaged(files=own, **kw))
        both = {**own, "original-2.mkv": b"2"}
        kept_there = {"not listed": inside(originals=["original.mkv"]), "one of two": asked(files=both, originals=["original.mkv", "original-2.mkv"]),
                      "listed": inside(originals=["original.mkv"], listed=["original.mkv"]),
                      "one of the two gone before": inside(originals=["original.mkv", "original-2.mkv"])}
        t.eq("an original its version keeps in its own folder goes as one elsewhere does, whether its checksums list it or, as they should, not", kept_there, dict.fromkeys(kept_there, []))
        not_left_out = {"another file of the package, not listed": asked(files={**named[1], "hls/v0/seg-00009.m4s": a_part}, originals=["hls/v0/seg-00009.m4s"]),
                        "a listed one of other bytes": asked(files=both, originals=["original.mkv", "original-2.mkv"], listed=["original-2.mkv"], then=damage("original-2.mkv", b"3")),
                        "one that is another file": inside(originals=["original.mkv"], then=damage("original.mkv", b"x")), "one that is a link": inside(originals=["original.mkv"], then=lambda: (
                            damage("original.mkv")(), os.symlink(path, os.path.join(folder, "original.mkv"))))}
        t.eq("and nothing else is left out for it", {n: len(x) for n, x in not_left_out.items()}, dict.fromkeys(not_left_out, 1))

        # the path to delete is an original's, not a file's of the package itself
        def itself(name, **kw):
            k = packaged(files=own, **kw)
            return rec.deletion_problems(os.path.join(folder, name), "sha256:" + digest(os.path.join(folder, name)), folder, k)
        its_own = {n: itself(n, originals=["original.mkv"]) for n in ("hls/v0/seg-00001.m4s", "subs/0.vtt", "hls/master.m3u8", "package.json", "version.json", rec.SUMS)}
        its_own.update({"a file it names an original": itself("hls/v0/seg-00001.m4s", originals=["hls/v0/seg-00001.m4s"], listed=["hls/v0/seg-00001.m4s"]),
                        "its record, named one": itself("version.json", originals=["version.json"], listed=["version.json"]),
                        "a file of the folder it doesn't name": itself("original.mkv")})
        packaged()
        os.link(os.path.join(folder, "hls/v0/seg-00001.m4s"), os.path.join(tmp, "by another name"))
        its_own["one by another name"] = rec.deletion_problems(os.path.join(tmp, "by another name"), "sha256:" + digest(os.path.join(tmp, "by another name")), folder, asked_with)
        t.eq("a file of the package itself is no original, whatever says it is, by whatever name: it is refused",
             {n: [x for x in said if x.startswith("the file to delete is ")] != [] for n, said in its_own.items()}, dict.fromkeys(its_own, True))
        t.eq("and the original that lies beside them, and is named one, is", itself("original.mkv", originals=["original.mkv"]), [])

        # a folder that can't be listed may hold a link
        packaged()
        os.mkdir(os.path.join(folder, "notes"))
        listing = os.scandir

        def shut(at="."):
            if os.path.basename(os.fspath(at)) == "notes":
                raise PermissionError(13, "not for you")
            return listing(at)
        os.scandir = shut
        try:
            unlisted = rec.deletion_problems(path, whole_sha, folder, asked_with)
        finally:
            os.scandir = listing
        t.eq("a folder that can't be listed keeps the original", (unlisted, rec.deletion_problems(path, whole_sha, folder, asked_with)), (["the package can't be read: PermissionError"], []))

        # links
        beside = os.path.join(tmp, "beside")
        shutil.rmtree(beside, ignore_errors=True)
        shutil.copytree(os.path.join(folder, "hls", "a0"), beside)
        links = {"a segment, to the original": ("hls/v0/seg-00002.m4s", path), "to a file beside it": ("hls/v0/seg-00002.m4s", "seg-00001.m4s"), "a subtitle": ("subs/0.vtt", path)}
        linked = {n: asked(files={**named[1], at: to}, links=[at]) for n, (at, to) in links.items()}

        def with_link(where, to, first=lambda: None):
            packaged()
            first()
            os.symlink(to, os.path.join(folder, where) if where else folder)
            return rec.deletion_problems(path, whole_sha, folder, json.load(open(os.path.join(folder, "package.json"))))
        moved = lambda where: lambda: shutil.move(os.path.join(folder, where) if where else folder, os.path.join(tmp, "moved " + where.replace("/", " ")))  # noqa: E731
        linked["a rendition's folder"] = with_link("hls/a0", beside, lambda: shutil.rmtree(os.path.join(folder, "hls", "a0")))
        linked["the folder of all of them"] = with_link("hls", os.path.join(tmp, "moved hls"), moved("hls"))
        linked["the version's own folder"] = with_link("", os.path.join(tmp, "moved "), moved(""))
        linked["the same, by a path that ends in a slash"] = rec.deletion_problems(path, whole_sha, folder + "/", json.load(open(os.path.join(folder, "package.json"))))
        os.remove(folder)
        linked["one no file of the package goes by"] = with_link("hls/.DS_Store", path)
        linked["one that leads nowhere"] = with_link("notes", os.path.join(tmp, "nowhere"))
        t.eq("a link in the folder of a version keeps its original, wherever it leads and whatever hashes through it: what it leads to may be what is deleted",
             {n: any("is a link" in x for x in said) for n, said in linked.items()}, dict.fromkeys(linked, True))
        packaged()
        os.remove(os.path.join(folder, "hls/v0/seg-00002.m4s"))
        os.link(os.path.join(tmp, "o.mkv"), os.path.join(tmp, "second name"))
        with open(os.path.join(tmp, "segment"), "wb") as f:
            f.write(named[1]["hls/v0/seg-00002.m4s"])
        os.link(os.path.join(tmp, "segment"), os.path.join(folder, "hls/v0/seg-00002.m4s"))
        above = os.path.join(tmp, "above")
        os.symlink(tmp, above)
        t.eq("a second name of a segment's bytes is no such link, as they stay when one goes; and the library may lie behind one",
             (rec.deletion_problems(path, whole_sha, folder, asked_with), rec.deletion_problems(path, whole_sha, os.path.join(above, "v"), asked_with)), ([], []))
    t.eq("a package record names the sources its manifest does, and none where that gives no list of ids",
         [rec.package_record("0b5a4a55-0a8e-5c55-8f0e-3f6f2f1f7a11", {"sourceIds": x}, [])[0].get("sourceIds") for x in (ids, "x", [], ["x"], ids[:1] * 2)],
         [ids, None, None, None, None])


def test_ordinary_files(t):
    """A Matroska file whose sound runs on after the picture, and a transport stream whose seeks land between two keyframes:
    each goes where every read of it says so, and is kept with captions, a hole or an end cut off."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])

    def alike(ask):
        said = [ask(m) for m in readers]
        return said[0] if said == [said[0]] * len(readers) else said
    clock = lambda s: f"{int(s) // 3600:02d}:{int(s) // 60 % 60:02d}:{s % 60:012.9f}"  # noqa: E731

    def tailed(tail, picture=1000.0, sound=None, tags=None, more=None):
        """whole_title in Matroska with a sound tail seconds longer than its picture, each saying its end by its tag."""
        ends = 1000.0 + tail

        def of_probe(p):
            p["format"].update(duration=f"{ends:.6f}")
            p["streams"][0]["tags"].update({"DURATION": clock(picture)} if tags is None else tags)
            p["streams"][1]["tags"].update({"DURATION": clock(ends if sound is None else sound)} if sound is not False else {})
            if more:
                more(p)

        def of_manifest(m):
            m.update(durationMs=round(ends * 1000))
            m["renditions"]["audio"][0].update(durationMs=round(ends * 1000))
        return whole_title(rec, of_probe, of_manifest)
    held = ["closedCaptions", "interlaced"]
    goes = {f"{x} s": tailed(x) for x in (0.3, 0.6, 1.0, 5.0, 10.0)}
    goes["mkvmerge's tag, of a language"] = tailed(1.0, tags={"DURATION-eng": clock(1000.0), "NUMBER_OF_FRAMES": "25000"})
    t.eq("a Matroska original whose sound runs on after its picture goes: the picture ends where its own tag says, which "
         "the scan and the read-through bear out", {n: alike(lambda m, x=x: gate_of(m, *x)) for n, x in goes.items()}, dict.fromkeys(goes, []))
    in_ts = lambda p: p["format"].update(format_name="mpegts")  # noqa: E731
    of_text = lambda p: p["streams"][2]["tags"].update(DURATION=clock(1005.0))  # noqa: E731
    stays = {"a subtitle that runs to the end, and no sound": tailed(5.0, sound=False, more=of_text), "a tail of more than 10 s": tailed(10.2), "a picture without a tag": tailed(5.0, tags={}),
             "a tag that is no time": tailed(5.0, tags={"DURATION": "16:40"}), "one of two that is none": tailed(5.0, tags={
                 "DURATION": clock(1000.0), "DURATION-eng": None}), "a tag of 61 seconds": tailed(5.0, tags={"DURATION": "00:15:61.0"}),
             "a longer one beside it": tailed(5.0, tags={"DURATION": clock(1000.0), "DURATION-eng": clock(1004.0)}),
             "a sound that ends with the picture": tailed(5.0, sound=1000.0), "a sound without a tag": tailed(5.0, sound=False),
             "a tag short of the picture": tailed(5.0, picture=998.0), "another container": tailed(5.0, more=in_ts),
             "a picture with a duration of its own, the file's": tailed(5.0, more=lambda p: p["streams"][0].update(duration="1005.000000"))}
    t.eq("and stays where no tag tells, none can be read, no sound is known to run to the end, or it runs on for more than 10 s",
         {n: [k for k in alike(lambda m, x=x: gate_of(m, *x)) if k in held] for n, x in stays.items()}, dict.fromkeys(stays, held))

    def shortened(title, video):
        return title[0], title[1], changed(title[2], lambda k: k["renditions"]["video"][0].update(durationMs=round(video * 1000)))
    # the picture is there to 1000 s, whatever its tag says: a package may lack one tolerance of it (0.54 s), never two
    lacks = {"no tail, the tag right": (shortened(tailed(0.0), 999.47), []), "no tail, the tag right, more missing": (shortened(tailed(0.0), 999.4), ["duration"]),
             "no tail, the tag 0.53 s short": (shortened(tailed(0.0, picture=999.47), 998.94), ["duration"]),
             "no tail, the tag 0.53 s short, the package whole": (tailed(0.0, picture=999.47), []),
             "a tail, the tag right": (shortened(tailed(3.0), 999.47), []), "a tail, the tag a frame short": (tailed(3.0, picture=999.96), []),
             "a tail, the tag two frames short": (tailed(3.0, picture=999.92), ["closedCaptions"]),
             "a tail, the tag 0.53 s short": (shortened(tailed(3.0, picture=999.47), 998.94), ["closedCaptions"]),
             "a tail within the tolerance, the tag 0.5 s short": (shortened(tailed(0.0, picture=999.5), 998.96), ["duration"])}
    t.eq("a tag that is short never lets a package lack more of the picture than one that is right: within a frame step and 0.5 s of the "
         "file's end the file's counts, and further from it the scan has to end where the tag says, to a frame step",
         {n: [k for k in alike(lambda m, x=x: gate_of(m, *x)) if k != "records"] for n, (x, _) in lacks.items()}, {n: want for n, (_, want) in lacks.items()})

    def joined(tails, video, more=None):
        """What the gate names of a version of several files, each a picture of 1000 s with a sound tail of tails' seconds, and of a
        package of them that is as long as they are and whose picture ends at video's seconds."""
        of = [tailed(x, more=more)[:2] for x in tails]
        of = [(dict(s, sourceId=s["sourceId"][:-1] + str(n)), p) for n, (s, p) in enumerate(of)]
        whole = round(sum(1000 + x for x in tails) * 1000)

        def of_all(k):
            k.update(durationMs=whole, sourceIds=[s["sourceId"] for s, _ in of])
            k["renditions"]["video"][0].update(durationMs=round(video * 1000), pictures=25000 * len(of))
            k["renditions"]["audio"][0].update(durationMs=whole, sourceIds=k["sourceIds"])
            k["subtitles"][0].update(sourceIds=k["sourceIds"], cues=LINES * len(of))
            k["essence"] = rec.package_essence(k, None, None)
        k = changed(package_of_one, of_all)
        # but soundStart, which every version of several files with a sound in a later one has
        return alike(lambda m: sorted(set(m.version_gate(version_of(*of), [s for s, _ in of], k, None, [k], [p for _, p in of], [[] for _ in of])) - {"soundStart"}))
    package_of_one = whole_title(rec)[2]
    several = {"two, whole": (([10, 10], 2010), []), "two, 10 s short": (([10, 10], 2000), ["duration"]), "two, 11 s short": (([10, 10], 1999), ["duration"]),
               "two, short by the tolerance of each": (([10, 10], 2008.95), []), "two, by more": (([10, 10], 2008.9), ["duration"]),
               "three, whole": (([10, 10, 10], 3020), []), "three, 10 s short": (([10, 10, 10], 3010), ["duration"]),
               "three, 21.5 s short": (([10, 10, 10], 2998.5), ["duration"]),
               "a tail on the first alone, whole": (([10, 0], 2010), []), "a tail on the first alone, 10 s short": (([10, 0], 2000), ["duration"]),
               "a tail on the last alone, whole": (([0, 10], 2000), []), "a tail on the last alone, 10 s short": (([0, 10], 1990), ["duration"]),
               "no tail, whole": (([0, 0], 2000), []), "no tail, 2 s short": (([0, 0], 1998), ["duration"])}
    t.eq("of several originals each starts behind the whole of the one before, its sound's tail too, so the picture of a package ends where "
         "the last one's does: one with 10 s less of it keeps them", {n: joined(*x) for n, (x, _) in several.items()}, {n: want for n, (_, want) in several.items()})

    def as_mp4(p):
        p["format"].update(format_name=rec.CHAPTER_CONTAINER)
        for st, ends in zip(p["streams"], ("1000.000000", p["format"]["duration"])):
            st.update(duration=ends)
            st["tags"].pop("DURATION", None)
    t.eq("and so of two MP4s, which give their picture and their sound a duration each",
         {n: "duration" in joined([10, 10], x, as_mp4) for n, x in (("whole", 2010), ("10 s short", 2000))}, {"whole": False, "10 s short": True})
    long, short = clock(1010.0), clock(900.0)
    tags = {"a good one alone": {"DURATION": long}, "and one that can't be read": {"DURATION": long, "DURATION-eng": "n/a"},
            "and one that is no text": {"DURATION-eng": None, "DURATION": long}, "and one of 70 seconds": {"DURATION": long, "DURATION-eng": "00:15:70.0"},
            "a shorter one, and one of 70 seconds": {"DURATION": short, "DURATION-eng": "00:15:70.0"}, "one of 70 seconds alone": {"DURATION": "00:15:70.0"},
            "none that can be read": {"DURATION": "n/a"}}

    def sounding(of_sound, sound):
        s, p, k = whole_title(rec, lambda p: p["streams"][1]["tags"].update(of_sound), lambda m: (
            m.update(durationMs=max(1000000, sound)), m["renditions"]["audio"][0].update(durationMs=sound)))
        return alike(lambda m: gate_of(m, s, p, k))
    ends = {"a shorter one, and one of 70 seconds": 970, "one of 70 seconds alone": 970, "none that can be read": 1000}
    t.eq("the longest DURATION tag of a sound that can be read says where it ends, whatever stands beside it, in a file whose header says less: "
         "a package whose sound ends there lets it go, one whose sound ends 10 s before keeps it",
         {n: [sounding(x, (ends.get(n, 1010) - less) * 1000) for less in (0, 10)] for n, x in tags.items()}, dict.fromkeys(tags, [[], ["duration"]]))

    s, p, k = whole_title(rec, lambda p: p["streams"][1]["tags"].update(DURATION=long),
                          lambda m: m["renditions"]["audio"][0].update(durationMs=1010000))
    t.eq("a package that says it is as long as the picture, and has a sound that runs on for 10 s, keeps the original",
         alike(lambda m: gate_of(m, s, p, k)), ["duration"])

    def early(start, sound, lasts="5.000000"):
        """The keys of a title whose sound's header says that it starts at start and how long it lasts, with a rendition of sound's
        milliseconds."""
        s, p, k = whole_title(rec, lambda p: p["streams"][1].update(start_time=start, duration=lasts),
                              lambda m: m["renditions"]["audio"][0].update(durationMs=sound))
        return alike(lambda m: gate_of(m, s, p, k))
    t.eq("a header that says a sound lasts 0 s says nothing of its length, wherever it starts", [early("100.000000", ms, "0.000000") for ms in (1000000, 100000)],
         [[], ["duration"]])
    t.eq("a sound that ends before the picture starts, or as it does, by its header, is held to the length of the file: a rendition of 1 ms of "
         "it keeps the original", {x: [early(x, ms) for ms in (1000000, 1)] for x in ("-20.000000", "-5.000000")},
         dict.fromkeys(("-20.000000", "-5.000000"), [[], ["duration"]]))
    source, probe, package = tailed(5.0)
    scan_in = lambda s: rec.picture_of(s["streams"])["captionScan"]  # noqa: E731
    scanned = lambda **kw: changed(source, lambda s: scan_in(s).update(**kw))  # noqa: E731
    through = lambda **kw: changed(package, lambda k: k["scan"]["verified"].update(**kw))  # noqa: E731
    seen = {"captions in its tail": (scanned(captions=True), package, ["closedCaptions"]),
            "a scan that ends at 60 %": (scanned(packets=15000, span={"start": 0.0, "end": 600.0}), package, ["closedCaptions"]),
            "a scan to the end that counts too few": (scanned(packets=24900), package, ["closedCaptions"]),
            "a scan cut short": (changed(source, lambda s: rec.picture_of(s["streams"]).update(captionScan={
                "form": 5, "codec": "h264", "complete": False, "captions": False})), package, ["closedCaptions"]),
            "a read-through that ends at 60 %": (source, through(frames=15000, packets=15000, determined=14000, offCadence=3000), ["interlaced"]),
            "one that saw fields": (source, through(chunksInFields=1), ["interlaced"]),
            "a sound that ends with the picture in the package": (source, changed(package, lambda k: k["renditions"]["audio"][0].update(
                durationMs=1000000)), ["duration"])}
    t.eq("and so does one with captions, with fields, cut off or with a hole in it, whatever its tags say, and one whose package "
         "ends its sound with the picture", {n: [k for k in alike(lambda m, s=s, k=k: gate_of(m, s, probe, k)) if k != "records"]
                                             for n, (s, k, _) in seen.items()}, {n: want for n, (_, _, want) in seen.items()})
    with tempfile.TemporaryDirectory() as tmp:
        clips = captioned_clips(tmp)
        if clips is None:
            t.skip("windows of a transport stream, and of a Matroska file whose sound runs on", "no ffmpeg here that makes the clips")
            return
        ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *a], capture_output=True).returncode == 0  # noqa: E731
        ts = {n: os.path.join(tmp, n + ".ts") for n in ("LONG", "LONG_CC", "BETWEEN", "TAIL")}
        made = [ff("-i", clips[n], "-c", "copy", p) for n, p in ts.items()]
        tail = os.path.join(tmp, "tail.mkv")
        made.append(ff("-i", clips["LONG"], "-f", "lavfi", "-i", "sine=duration=123", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", tail))
        # a keyframe every 5 s and a sound between the pictures: a seek lands on neither, and 48 packets reach no keyframe
        seldom, reads = os.path.join(tmp, "seldom.ts"), []
        made.append(ff("-f", "lavfi", "-i", "testsrc2=size=160x120:rate=25:duration=157", "-f", "lavfi", "-i", "sine=duration=157", "-c:v", "libx264",
                       "-preset", "ultrafast", "-x264-params", "slices=1:keyint=125:min-keyint=125:scenecut=0", "-c:a", "aac", seldom))
        asked = rec.bounded_probe

        def counted(args, opened):
            if rec.FRAME_ENTRIES in args and "-read_intervals" in args:  # a window's, not the scan's look at the first frame
                reads.append(args[args.index("-read_intervals") + 1])
            return asked(args, opened)

        def told(path):
            probe = rec.ffprobe(path)
            index = rec.film_of(probe)["index"]
            read = dict(rec.caption_windows(path, probe)[index], scan=rec.caption_scan(path, probe)[index])
            size, qh1 = os.path.getsize(path), rec.qh1(path)
            plan = rec.plan_of(probe, rec.record_duration_ms(probe), {"sizeBytes": size, "fixity": {"qh1": qh1}})
            return (len(read["windows"]), all(w["frames"] >= rec.CAPTION_MIN_FRAMES for w in read["windows"]),
                    rec.windows_show(read["windows"]), rec.scan_shows(read["scan"]), rec.read_tells_none(read, plan))
        t.eq("a window of a transport stream is read on to the next keyframe where its seek lands off one, so all six have their "
             "frames, and the start's begins at the first picture; what lies between two windows or after the last the scan sees; "
             "and a Matroska file whose sound runs on for 3 s tells none as well",
             (made, {n: told(p) for n, p in {**ts, "tail": tail}.items()}),
             ([True] * 6, {"LONG": (6, True, False, False, True), "LONG_CC": (6, True, True, True, False),
                           "BETWEEN": (6, True, False, True, False), "TAIL": (6, True, False, True, False), "tail": (6, True, False, False, True)}))
        rec.bounded_probe = counted
        said = told(seldom)
        first = [x for x in reads if x.endswith(f"#{rec.CAPTION_PACKETS}")]
        t.eq("one with a sound and a keyframe every 5 s tells none too, by windows the first read of which gave too few frames: each such is "
             "read a second time, 48 packets and those of a gop",
             (said, len(first), len(reads) > len(first), {x.rsplit("#", 1)[1] for x in reads if x not in first}),
             ((6, True, False, False, True), 6, True, {str(rec.CAPTION_PACKETS + 125)}))


def test_a_disk_that_fails(t):
    """The two faults of a storage that let a scan say "no captions" of a file whose last pictures alone carry them, and the like for its first
    frame, on real files with the real tools: a reader that is told the file ends where it doesn't is given a copy cut there."""
    rec = load_tool(RECORDS)
    ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *a], capture_output=True).returncode == 0  # noqa: E731
    with tempfile.TemporaryDirectory() as tmp:
        at = lambda n: os.path.join(tmp, n)  # noqa: E731
        plain, sei = at("plain.h264"), b"\0\0\0\1\x06\x04\x0b\xb5\0\x31GA94%s\x41\xff\xfc\x80"
        made = bool(shutil.which("ffmpeg") and shutil.which("ffprobe")) and ff(
            "-f", "lavfi", "-i", "testsrc2=size=160x120:rate=25:duration=40", "-c:v", "libx264", "-preset", "ultrafast", "-x264-params", "slices=1:keyint=50:scenecut=0:bframes=0", plain)
        # captions, and bar data, which is none, in the last five of its 1000 pictures, or further from its end than the 64 KiB a qh1 reads
        for name, kind, first in (("carries", b"\3", 995), ("other", b"\6", 995), ("carries-before", b"\3", 850), ("other-before", b"\6", 850)) if made else ():
            spliced(plain, at(name + ".h264"), sei % kind, lambda b: b & 0x1F in (1, 5), first, first + 5)
            made = made and all(ff("-fflags", "+genpts", "-framerate", "25", "-i", at(name + ".h264"), "-c", "copy", *(["-mpegts_m2ts_mode", "1"] if ext == "m2ts" else []), "-fflags", "+bitexact", at(f"{name}.{ext}")) for ext in ("ts", "m2ts", "mkv"))
        if not made:
            t.skip("a scan of a file whose disk fails", "no ffmpeg here that makes the clips")
            if os.environ.get("LIBRARY_V2_CLIPS") == "required":
                t.ok("the clips are made: CI installs ffmpeg for them (LIBRARY_V2_CLIPS=required)", False, "no ffmpeg")
            return
        path, tools = os.environ["PATH"], {n: shutil.which(n) for n in ("ffmpeg", "ffprobe")}
        os.mkdir(at("bin"))

        def asked(name, cut=None, tool="ffmpeg", only="", after=""):
            """What a scan of the file says, and whether it tells none, where tool (or each of them), asked with the word only (or one of them), reads the file cut at the byte cut, and runs after when it is done."""
            file, probe = at(name), rec.ffprobe(at(name))
            for n, real in tools.items():
                with open(at(f"bin/{n}"), "w") as f:
                    f.write(f"#!{sys.executable}\nimport os, subprocess, sys\na = sys.argv[1:]\n"
                            f"if {n in tool} and any(x in ' '.join(a) for x in {[only] if isinstance(only, str) else only!r}):\n"
                            f"    a = [{at('cut')!r} if x.startswith('/dev/fd/') and {cut is not None} else x for x in a]\n"
                            f"    code = subprocess.run([{real!r}, *a], close_fds=False).returncode\n    {after or 'pass'}\n    sys.exit(code)\n"
                            f"os.execv({real!r}, [{real!r}, *a])\n")
                os.chmod(at(f"bin/{n}"), 0o755)
            with open(file, "rb") as f, open(at("cut"), "wb") as g:
                g.write(f.read()[:cut])
            plan = rec.plan_of(probe, rec.record_duration_ms(probe), {"sizeBytes": os.path.getsize(file), "fixity": {"qh1": rec.qh1(file)}})
            os.environ["PATH"] = at("bin") + os.pathsep + path
            try:
                scan = rec.caption_scan(file, probe)[0]
            finally:
                os.environ["PATH"] = path
            return scan["captions"], scan["complete"], rec.scan_tells_none(scan, plan), "firstFrame" in scan
        ends = open(at("carries.ts"), "rb").read()
        last = ends.index(b"\xb5\0\x31GA94") // 188 * 188
        while not (ends[last + 1] & 0x40 and ends[last + 1] & 0x1f == 1 and not ends[last + 2]):  # where the first picture that carries them begins
            last -= 188
        t.eq("a transport stream whose last five pictures carry captions: a scan finds them; where the disk tells one of its two readers that the file ends before them, it is not complete, whichever it is; "
             "the same file without them tells none, and is not complete either where a reader misses its end",
             [asked("carries.ts"), asked("carries.ts", last), asked("other.ts"), asked("other.ts", last), asked("other.ts", last, "ffprobe", "-of csv")],
             [(True, False, False, False), (False, False, False, False), (False, True, True, True), (False, False, False, False), (False, False, False, False)])
        # the same byte ends both readers, or every reader but the hash: their counts agree
        both, two = ("-copyts", "-of csv"), {}
        for ext, step in (("ts", 188), ("m2ts", 192)):
            data = open(at(f"carries.{ext}"), "rb").read()
            begins = data.index(b"\xb5\0\x31GA94") // step * step
            while not (data[begins + step - 187] & 0x40 and data[begins + step - 187] & 0x1f == 1 and not data[begins + step - 186]):
                begins -= step
            two[ext] = [asked(f"{name}.{ext}", to, ("ffmpeg", "ffprobe"), only)[:3] for name, to in (("carries", begins), ("other", begins), ("other", begins + step)) for only in (both, "")] + [asked(f"other.{ext}")[:3]]
        t.eq("where the disk tells both of its readers that a transport stream ends at the same place, before the pictures that carry captions or in the first of them, their counts agree, and the scan is not complete all the same: "
             "the stream goes on with that picture, by the bytes read for its hash; as a disc has it too", two, {ext: [(False, False, False)] * 6 +[(False, True, True)] for ext in ("ts", "m2ts")})
        # Matroska: what no packet and no probe shows, a tag's binary of 200 KiB, and chapters behind the clusters; one read of the walk that would see it ends early
        plain_, item = open(at("other.mkv"), "rb").read(), lambda kind, body: bytes.fromhex(kind) + (len(body) | 1 << 56).to_bytes(8, "big") + body
        whole_at = plain_.index(bytes.fromhex("18538067")) + 4
        chapter = lambda i: item("b6", item("73c4", bytes([i])) + item("91", (i * 10 ** 9).to_bytes(8, "big")) + item("80", item("85", b"c%d" % i) + item("437c", b"eng")))  # noqa: E731
        hides = {"tag": item("1254c367", item("7373", item("63c0", b"") + item("67c8", item("45a3", b"X") + item("4485", b"x" * (200 << 10))))),
                 "chapters": item("1043a770", item("45b9", b"".join(chapter(i) for i in range(1, 5))))}
        early = {}
        for name, more in hides.items():
            data = plain_[:whole_at] + (len(plain_) - whole_at - 8 + len(more) | 1 << 56).to_bytes(8, "big") + plain_[whole_at + 8:] + more
            with open(at(f"{name}.mkv"), "wb") as f:
                f.write(data)
            walk = "contents_end" if name == "tag" else "chapters_in"
            made_of, opens = getattr(rec, walk), rec.open_original

            class Early(io.FileIO):
                """The file, of which the read number at after the walk has begun gives nothing."""
                count, at = None, None

                def read(self, n=-1):
                    if Early.count is not None:
                        Early.count += 1
                    return b"" if Early.count is not None and Early.count == Early.at else super().read(n)

            def begun(f, *a):
                Early.count = 0
                try:
                    return made_of(f, *a)
                finally:
                    Early.reads, Early.count = Early.count, None
            setattr(rec, walk, begun)
            rec.open_original = Early
            try:
                probe, Early.at = rec.ffprobe(at(f"{name}.mkv")), None
                says = lambda: (lambda s: (s["complete"], s.get("endsAt") == len(data), s.get("chapters")))(rec.caption_scan(at(f"{name}.mkv"), probe)[0])  # noqa: E731
                true, reads, got = says(), Early.reads, set()
                for Early.at in sorted({1, 2, *range(max(1, reads - 9), reads + 1)}):
                    got.add(says())
            finally:
                rec.open_original = opens
                setattr(rec, walk, made_of)
            early[name] = (true, got)
        t.eq("a Matroska file that hides something from its probe - 200 KiB in a tag, chapters behind its clusters -: the walk through it says so, and where one of the walk's reads says that the file ends, "
             "the scan is not complete, rather than of a file that hides nothing", early, {"tag": ((True, False, 0), {(False, False, None)}), "chapters": ((True, True, 4), {(False, False, None)})})
        # the first frame's own read, cut where the second picture begins: a frame comes of it
        first = {}
        for name in ("other.ts", "other.mkv"):
            seen = json.loads(subprocess.run([tools["ffprobe"], "-v", "error", "-show_entries", "packet=pos", "-read_intervals", "%+#2", "-of", "json", at(name)], capture_output=True).stdout)["packets"]
            first[name] = [asked(name), asked(name, int(seen[1]["pos"]), "ffprobe", "-show_frames")]
        t.eq("where the read of the first frame ends early, though a frame may come of it, the scan is not complete",
             first, {n: [(False, True, True, True), (False, False, False, False)] for n in first})
        # written over in place behind the packets' read, by the file that carries captions
        same = [(os.path.getsize(at(f"{n}-before.mkv")), rec.qh1(at(f"{n}-before.mkv"))) for n in ("carries", "other")]
        work, stamp = at("work.mkv"), 10 ** 18

        def fresh():
            shutil.copyfile(at("other-before.mkv"), work)
            os.utime(work, ns=(stamp, stamp))
        writes = f"b = open({at('carries-before.mkv')!r}, 'rb').read(); f = open({work!r}, 'r+b'); f.write(b); f.close(); os.utime({work!r}, ns=({stamp}, {stamp}))"
        fresh()
        untouched = asked("work.mkv")
        over = []
        for tool, only in (("ffmpeg", ""), ("ffprobe", "-show_frames"), ("ffprobe", "-of csv")):
            fresh()
            over.append((*asked("work.mkv", None, tool, only, writes)[:3], os.stat(work).st_mtime_ns == stamp, rec.sha_file(work) == rec.sha_file(at("carries-before.mkv"))))
        t.eq("a file without captions, written over in its place by one with them after any of the scan's reads, of the same size and qh1, its time set back, is not complete: its record would say none, and name the file that has them",
             (same[0] == same[1], untouched, over), (True, (False, True, True, True), [(False, False, False, True, True)] * 3))
        # and its windows: they name no file then
        fresh()
        probe, asks = rec.ffprobe(work), rec.bounded_probe

        def overwritten(args, opened):
            said = asks(args, opened)
            with open(at("carries-before.mkv"), "rb") as f, open(work, "r+b") as g:
                g.write(f.read())
            os.utime(work, ns=(stamp, stamp))
            return said
        named = ["qh1" in rec.caption_windows(work, probe)[0]]
        rec.bounded_probe = overwritten
        named.append("qh1" in rec.caption_windows(work, probe)[0])
        t.eq("windows of a file written over in its place while they are read name no file", named, [True, False])


def test_gate_film_and_counts(t):
    """The record's picture and the probe's film, numbers that aren't finite, a gop past its listing, a whole read
    too short for its span, frames without a time, the cover rule's counts and marks, a rate below one frame a
    second, a scan whose counts say fields, a non-boolean captions."""
    rec = load_tool(RECORDS)
    readers = [rec, load_tool(REBUILD)] + ([load_tool(VALIDATOR)] if have_jsonschema() else [])
    film = {"index": 0, "codec_type": "video", "codec_name": "h264", "field_order": "progressive", "disposition": {},
            "start_time": "0.000000", "avg_frame_rate": "25/1"}
    probe = lambda *streams: {"format": {"format_name": "matroska,webm", "duration": "1000.0", "start_time": "0.000000"},
                              "streams": list(streams or [film])}
    plan = rec.plan_of(probe(), 1000000, ORIGINAL)
    six = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
           for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(plan))]
    record = lambda *streams: {"file": ORIGINAL, "streams": list(streams), "offList": [], "container": {"durationMs": 1000000},
                               "essence": {"closedCaptions": False, "closedCaptionsKnown": True, "interlaced": False}}
    picture = lambda **more: dict({"index": 0, "type": "video", "codec": "h264", "fieldOrder": "progressive",
                                   "dispositions": {}, "captionWindows": six, "captionSpan": {"start": 0.0, "end": 1000.0},
                                   "captionGop": 1.0, **WINDOWS_OF, "captionSignature": False,
                                   "captionScan": clean_scan(1000.0)}, **more)
    cases = [(record(picture()), probe()),
             (record(picture()), probe(dict(film, codec_name="hevc"))),
             (record(), probe()),
             (record(picture(dispositions={"attachedPic": True})), probe()),
             (record(picture(dispositions={"attachedPic": True}, fieldOrder="tt")),
              probe(dict(film, field_order="tt", disposition={"attached_pic": 1}))),
             (record(picture(index=1)), probe(dict(film, codec_name="mjpeg", tags={"filename": "c.jpg", "mimetype": "image/jpeg"},
                                                   nb_frames="1"), dict(film, index=1))),
             (record(picture()), probe(dict(film, field_order="tt", disposition={"attached_pic": 1}))),
             (record(picture()), probe(dict(film, codec_name="png", disposition={"attached_pic": 1}))),
             (record(picture(codec="hevc")), probe())]
    t.eq("the gate reads the probe's film beside the record's picture: of a film that is HEVC under an H.264 picture "
         "it keeps the captions; of a record that keeps no picture, or marks its picture an attachment, both; of an "
         "H.264 stream the probe and the record both mark attached_pic, field order tt, both; and lets go where the "
         "record's picture is the film, a cover before it or not; of an H.264 film the probe alone marks attached_pic, "
         "field order tt, its fields; of a probe whose one video stream is a cover, both; and of a record whose "
         "picture says HEVC over an H.264 film, the captions all the same; the same in all three copies",
         [[sorted(m.gate_holds([r], [proven(**stream_read(rec.film_of(p)))], [p])) for r, p in cases]
          for m in readers],
         [[[], ["closedCaptions"], ["closedCaptions", "interlaced"], ["closedCaptions", "interlaced"],
           ["closedCaptions", "interlaced"], [], ["interlaced"], ["closedCaptions", "interlaced"],
           ["closedCaptions"]]] * len(readers))
    # the record's picture is its first video stream not marked attachedPic, so the writer marks what the closed
    # lists' rule calls a cover - one its filename and mimetype tags alone mark among them - and nothing else: not
    # an H.264 stream or a webp the probe's attached_pic marks, which are no covers and stay pictures
    tag_cover = {"index": 0, "codec_type": "video", "codec_name": "mjpeg", "disposition": {},
                 "tags": {"filename": "cover.jpg", "mimetype": "image/jpeg"}}
    tagged_first = probe(tag_cover, dict(film, index=1))
    written = [rec.norm_stream(x) for x in tagged_first["streams"]]
    marked_film = probe(dict(film, disposition={"attached_pic": 1}))
    t.eq("the record logic marks attachedPic on what the cover rule calls a cover - one its tags alone mark, as one "
         "attached_pic marks - and nothing else: not on an H.264 stream or a webp still attached_pic marks, nor on a "
         "webp so tagged, nor on the film: so the record's picture, its first video stream not so marked, is its "
         "probe's film, one attached_pic marks among them",
         ([rec.norm_stream(x)["dispositions"].get("attachedPic", False)
           for x in (tag_cover, dict(tag_cover, codec_name="png", disposition={"attached_pic": 1}, tags={}),
                     dict(film, disposition={"attached_pic": 1}),
                     dict(tag_cover, codec_name="webp", disposition={"attached_pic": 1}, tags={}),
                     dict(tag_cover, codec_name="webp", tags={"filename": "c.webp", "mimetype": "image/webp"}), film)],
          next(x["index"] for x in written if x["type"] == "video" and not x["dispositions"].get("attachedPic")),
          rec.film_of(tagged_first)["index"],
          next(x["index"] for x in map(rec.norm_stream, marked_film["streams"])
               if x["type"] == "video" and not x["dispositions"].get("attachedPic")), rec.film_of(marked_film)["index"]),
         ([True, True, False, False, False, False], 1, 1, 0, 0))
    # tags that differ only by case and disagree are there, and make the stream no image, so no cover
    clashing = [dict(tag_cover, tags={"filename": "c.jpg", "mimetype": "image/jpeg", "MIMETYPE": "text/plain"}),
                dict(tag_cover, tags={"filename": "c.jpg", "MIMETYPE": "text/plain", "mimetype": "image/jpeg"}),
                dict(tag_cover, tags={"filename": "c.jpg", "mimetype": "image/jpeg", "MimeType": "image/jpeg"}),
                dict(tag_cover, tags={"filename": "c.jpg", "FILENAME": "d.jpg", "mimetype": "image/jpeg"})]
    t.eq("cover tags are read without case: two keys that differ only by it and disagree make no cover, whichever "
         "comes first; two that agree are one; the same in all three copies",
         [[m.attached_picture(c) for c in clashing] for m in readers], [[False, False, True, False]] * len(readers))
    # the record's own word of HEVC holds the captions where nothing else does: its essence knows nothing, and a
    # read tells none
    hevc_record = dict(record(picture(codec="hevc")), essence={"closedCaptions": False, "interlaced": False})
    clean = {"windows": six, "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF, "scan": clean_scan(1000.0)}
    t.eq("a record whose picture says HEVC, over an H.264 film, its essence not knowing its captions and a read "
         "telling none, keeps its captions by its own word; the same in all three copies",
         [sorted(m.gate_holds([hevc_record], [proven()], [probe()], [clean])) for m in readers],
         [["closedCaptions"]] * len(readers))
    nan, inf = float("nan"), float("inf")
    read = lambda **more: dict({"windows": six, "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0, **READ_OF}, **more)
    short = rec.plan_of({"streams": [dict(film, duration="60.0")]})
    # a 60 s picture's places are 0, 6, 18 and three times 30 s; windows within 10 s of them, on frames of their own
    six60 = [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
             for a, p in zip(rec.CAPTION_WINDOWS, (0.0, 6.0, 18.0, 30.0, 34.0, 38.0))]
    t.eq("a number that is not finite is no number: a span of NaN, or of infinity, tells nothing, and a gop of NaN "
         "makes no 60 s picture read in six windows tell none",
         ([m.gate_number(x) for m in readers for x in (nan, inf, -inf, 1.5)][:4],
          [rec.windows_tell_none(read(span={"start": nan, "end": nan}), plan),
           rec.windows_tell_none(read(span={"start": 0.0, "end": inf}), plan),
           rec.windows_tell_none({"windows": six60, "span": {"start": 0.0, "end": 60.0}, "gop": nan}, short),
           rec.windows_tell_none(read(), plan)]),
         ([None, None, None, 1.5], [False, False, False, True]))
    huge, digits = 10 ** 400, "9" * 5000
    t.eq("a whole number too large for a float is not stated - a gop or a record's container.durationMs of 10^400 -, "
         "and neither are digits past what a number holds, in a count or a rate; the same in all three copies",
         [[m.gate_number(huge), m.gate_seconds(huge), m.gate_digits(digits),
           m.frame_step_of(dict(film, avg_frame_rate="1/" + str(huge))), m.frame_step_of(dict(film, avg_frame_rate=digits + "/1")),
           m.windows_tell_none(read(gop=huge), plan), m.plan_of(probe(), huge) == m.plan_of(probe(), None)]
          for m in readers], [[None, None, None, None, None, False, True]] * len(readers))
    top = 2 ** 63 - 1
    t.eq("a count is a whole number to the largest a signed 64-bit one holds: the gate reads 2^63 - 1 and nothing above "
         "it, in digits or as a number, and a scan of more packets than that tells nothing and makes no reader raise",
         [([m.gate_count(n) for n in (top, top + 1, 10 ** 30, huge)], [m.gate_digits(str(n)) for n in (top, top + 1, 10 ** 30)],
           m.scan_tells_none(clean_scan(1000.0), plan),
           [(m.scan_of(clean_scan(1000.0, packets=n)), m.scan_tells_none(clean_scan(1000.0, packets=n), plan))
            for n in (top + 1, 10 ** 30, huge)]) for m in readers],
         [([top, None, None, None], [top, None, None], True, [(None, False)] * 3)] * len(readers))
    long_plan = rec.plan_of({"streams": [dict(film, duration="6000.0")]})
    far = [dict(w, start=round(w["start"] - (400 if w["at"] else 0), 3), end=round(w["end"] - (400 if w["at"] else 0), 3))
           for w in [{"at": a, "start": p, "end": p + 1.92, "frames": 48, "captions": False, "interlacedFrames": 0}
                     for a, p in zip(rec.CAPTION_WINDOWS, rec.plan_places(long_plan))]]
    t.eq("a gop above the run the first 1200 packets take at the frame step (48 s at 25 a second) tells nothing: "
         "windows 400 s before their places of a 6000 s picture do not tell none by a gop of 590 s; the gop "
         "of 48 s does not let them either",
         [rec.windows_tell_none({"windows": far, "span": {"start": 0.0, "end": 6000.0}, "gop": g}, long_plan)
          for g in (590.0, 48.0)], [False, False])
    whole = lambda frames, packets, end=1000.0: {"windows": [{"at": 0, "start": 0.0, "end": end, "frames": frames,
                                                              "captions": False, "whole": True, "packets": packets,
                                                              "leading": 0}],
                                                 "span": {"start": 0.0, "end": 1000.0}, "gop": 1.0}
    t.eq("a whole read needs packets enough at the frame step to cover the span within the tolerance - packets x "
         "frame step >= span - (frame step + 0.5 s) -: one frame of one packet over 1000 s tells nothing, 24986 "
         "packets of 0.04 s (999.44 s) don't, 24987 (999.48 s, past 999.46 s) and 25000 tell",
         [rec.windows_tell_none(whole(1, 1), plan), rec.windows_tell_none(whole(24986, 24986), plan),
          rec.windows_tell_none(whole(24987, 24987), plan), rec.windows_tell_none(whole(25000, 25000), plan)],
         [False, False, True, True])
    t.eq("a window one of whose frames has no time to place it by could not be read: the whole read's too",
         [rec.caption_window(0.2, [{"pts_time": "0.0", "duration_time": "0.04"}, {"duration_time": "0.04"}], 8.0)["frames"],
          rec.caption_window(0.2, [{"pts_time": "0.0", "duration_time": "0.04"},
                                   {"pts_time": "N/A", "best_effort_timestamp_time": "N/A", "duration_time": "0.04"}],
                             8.0)["frames"],
          rec.caption_window(0.2, [{"pts_time": "0.0", "duration_time": "0.04"}, {"pts_time": "0.04"}], 8.0)["frames"]],
         [0, 0, 2])
    cover = {"index": 0, "codec_type": "video", "codec_name": "png", "disposition": {"attached_pic": 1}}
    tagged = {"index": 0, "codec_type": "video", "codec_name": "mjpeg", "disposition": {},
              "tags": {"filename": "cover.jpg", "mimetype": "image/jpeg"}}
    covers = [cover, dict(cover, nb_frames="1"), dict(cover, nb_frames=1), dict(tagged, nb_frames="0"),
              *[dict(cover, nb_frames=v) for v in ("1e3", " 900", "+900", "0x384", ["900"], "1.0", 1.0, "2")],
              dict(tagged, tags=dict(tagged["tags"], **{"NUMBER_OF_FRAMES-eng": "900"})),
              dict(tagged, tags=dict(tagged["tags"], **{"NUMBER_OF_FRAMES-eng": "1"})),
              dict(cover, disposition={"attached_pic": "0"}), dict(cover, disposition={"attached_pic": "1"}),
              dict(cover, disposition={"attached_pic": True}), dict(cover, disposition={"attached_pic": 2}),
              dict(cover, disposition={"attached_pic": 1.0}),
              *[dict(cover, nb_frames=v) for v in (" 5", True, None, "-1", -1, "inf")]]
    t.eq("a cover's frame count is a whole number in digits alone of at most one, every one it is given, a tag that "
         "starts NUMBER_OF_FRAMES among them - one that is there but can't be read (1e3, ' 900', +900, 0x384, a "
         "list, 1.0, ' 5', a boolean, null, -1, inf) is no cover's -, and its mark the number 1 or true, so "
         "attached_pic '0', '1', 2 or 1.0 is none; the same in all three copies",
         [[m.attached_picture(c) for c in covers] for m in readers],
         [[True, True, True, True] + [False] * 8 + [False, True, False, False, True, False, False]
          + [False] * 6] * len(readers))
    t.eq("a stated rate below one frame a second gives no plan: 1/100 none, 1/1 one; and r_frame_rate does not "
         "stand in for an avg_frame_rate that states a slow rate (1/2), a rate of none (0/1) or one that can't be "
         "read (N/A): only for 0/0",
         [rec.plan_of({"streams": [dict(film, duration="100.0", avg_frame_rate=r, r_frame_rate="25/1")]})
          for r in ("1/100", "1/1", "1/2", "0/1", "N/A", "0/0")],
         [None, {"start": 0.0, "end": 100.0, "told": False, "step": 1.0, "codec": "h264", "index": 0, "file": (None, None), "sha256": [], "pictures": 0},
          None, None, None,
          {"start": 0.0, "end": 100.0, "told": False, "step": 0.04, "codec": "h264", "index": 0, "file": (None, None), "sha256": [], "pictures": 0}])
    rates = [({"r_frame_rate": "25/1"}, None), ({"avg_frame_rate": None, "r_frame_rate": "25/1"}, None),
             ({"avg_frame_rate": 25, "r_frame_rate": "25/1"}, None), ({"avg_frame_rate": "25"}, None),
             ({"avg_frame_rate": " 25/1"}, None), ({"avg_frame_rate": "+25/1"}, None),
             ({"avg_frame_rate": "25.0/1"}, None), ({"avg_frame_rate": "25/0"}, None),
             ({"avg_frame_rate": "\u0662\u0665/\u0661"}, None),
             ({"avg_frame_rate": "0/0 ", "r_frame_rate": "25/1"}, None), ({"avg_frame_rate": "0/0", "r_frame_rate": " 25/1"}, None),
             ({"avg_frame_rate": "0/0", "r_frame_rate": "1/2"}, None), ({"avg_frame_rate": "0/0"}, None),
             ({"avg_frame_rate": "0/0", "r_frame_rate": "50/1"}, 0.02), ({"avg_frame_rate": "30000/1001"}, 1001 / 30000)]
    t.eq("the rate is avg_frame_rate, or r_frame_rate only where avg_frame_rate is exactly 0/0, each a ratio of digits "
         "alone: an avg_frame_rate missing, null, a number, no ratio (25, ' 25/1', +25/1, 25.0/1, 25/0, digits of "
         "another script) or 0/0 with a space gives no plan, with no fallback; so does an r_frame_rate standing in "
         "that is no such ratio or below one frame a second, or none at all; the same in all three copies",
         [[m.frame_step_of(r) for r, _ in rates] for m in readers], [[want for _, want in rates]] * len(readers))
    full = {"ok": True, "complete": True, "frames": 1000, "packets": 1002, "leading": 2}
    scan = {"found": "progressive", "done": "progressive", "verified": full}
    idet = {"frames": 1000, "tff": 0, "bff": 0, "progressive": 1000}
    t.eq("a scan whose own counts say fields is no progressive one: chunks in fields in its read-through, or more "
         "top- and bottom-field pictures than whole frames in its examination, or counts it can't be read for; a "
         "few of them among many whole frames say nothing; the same in all three copies",
         [[m.scan_holds({"scan": x}) is None for x in (
             scan, dict(scan, verified=dict(full, chunksInFields=40)), dict(scan, verified=dict(full, chunksInFields=0)),
             dict(scan, idet=dict(idet, tff=980, progressive=0)), dict(scan, idet=dict(idet, tff=5, bff=5, progressive=990)),
             dict(scan, idet=dict(idet, tff="980")), dict(scan, idet="x"), dict(scan, verified=dict(full, chunksInFields="0")))]
          for m in readers],
         [[True, False, True, False, True, False, False, False]] * len(readers))
    t.eq("an essence that says closed captions in no boolean, read as none by a clean read, still carries them",
         [m.essence_as_read({"closedCaptions": x}, read(scan=clean_scan(1000.0)), plan)["closedCaptions"]
          for m in readers for x in ("yes", False)],
         [True, False] * len(readers))


def test_arrivals(t):
    """An original waits at the arrivals until its package is recorded, and is deleted then: --compare
    does not hold the tree to the export's rows of files there, nor ever to a retired original's row."""
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"))
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out,
                         "--media-mode", "none")
        e = jload(export)
        row = e["items"][0]
        row["subtitleAssets"].append({"id": "s9", "path": "/var/lib/katalog/media/Example Film (2024).de.srt",
                                      "format": "srt", "language": "de", "label": "Deutsch", "isDefault": False})
        jwrite(export, e)
        ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
        code, text = run(REBUILD, out, "--compare", export, "--ignore-fields", ignore)
        t.ok("the export's rows of an original and its sidecar waiting outside the library differ from the tree",
             code == 1 and "playbackAssets" in text and "subtitleAssets" in text, text)
        code, text = run(REBUILD, out, "--compare", export, "--ignore-fields", ignore, "--arrivals-root",
                         "/var/lib/katalog/media")
        t.ok("--arrivals-root leaves them out, and the tree agrees with the database",
             code == 0 and "the tree and the database agree" in text, text)
        primary = next(a for a in row["playbackAssets"] if a["kind"] == "primary")
        primary.update(kind="original", isPrimary=False,
                       path=os.path.join(out, "movies", iid[:2], iid, "sources", "x"))
        row["subtitleAssets"] = row["subtitleAssets"][:1]
        jwrite(export, e)
        code, text = run(REBUILD, out, "--compare", export, "--ignore-fields", ignore)
        t.ok("and the row of an original that was retired is never compared",
             code == 0 and "the tree and the database agree" in text, text)


# ---------------------------------------------------------------- the example tree
def test_round_trip(t):
    rows, doc = rows_of(EXAMPLES)
    # what the example set states, read from the records themselves rather than from the rebuild
    stated = {}
    for p in sorted(glob.glob(os.path.join(EXAMPLES, "movies", "*", "*")) +
                    glob.glob(os.path.join(EXAMPLES, "series", "*", "*")) +
                    glob.glob(os.path.join(EXAMPLES, "series", "*", "*", "episodes", "*"))):
        item = jload(os.path.join(p, "item.json"))
        meta = jload(os.path.join(p, "metadata.json"))
        events = [jload(x) for x in sorted(glob.glob(os.path.join(p, "events", "*", "event.json")))]
        superseded = {e.get("packageId") for e in events if e["kind"] == "package-superseded"}
        removed = {e.get("versionId") for e in events if e["kind"] == "version-removed"}
        deleted = {e.get("versionId") for e in events if e["kind"] == "original-deleted"}
        gone_sources = {e.get("sourceId") for e in events if e["kind"] == "original-deleted"}
        packaged = originals = subs = 0
        for vp in sorted(glob.glob(os.path.join(p, "versions", "*"))):
            if os.path.basename(vp) in removed or not os.path.isfile(os.path.join(vp, "version.json")):
                continue
            version = jload(os.path.join(vp, "version.json"))
            if os.path.basename(vp) not in deleted:
                originals += len(version["originalFiles"])
            if os.path.isfile(os.path.join(vp, "package.json")):
                package = jload(os.path.join(vp, "package.json"))
                if package["packageId"] not in superseded:
                    packaged += 1
                    # a subtitle made from a sidecar has a row of its own once the original is gone; while
                    # it waits beside the sidecar, the catalog's row of the sidecar stands for it
                    subs += sum(1 for x in package.get("subtitles") or []
                                if not x.get("fromSidecar") or x["fromSidecar"].split("/")[1] in gone_sources)
        stated[item["itemId"]] = {"type": item["type"], "title": meta["titles"]["primary"],
                                  "packaged": packaged, "primary": originals, "subtitles": subs,
                                  "images": len(meta["images"])}
    t.eq("the rebuild finds exactly the items the example set holds", sorted(rows), sorted(stated))
    for iid, want in sorted(stated.items()):
        row = rows.get(iid) or {}
        got = {"type": row.get("type"), "title": row.get("title"),
               "packaged": sum(1 for a in row.get("playbackAssets") or [] if a["kind"] == "packaged"),
               "primary": sum(1 for a in row.get("playbackAssets") or [] if a["kind"] == "primary"),
               "subtitles": len(row.get("subtitleAssets") or []),
               "images": len(row.get("artwork") or [])}
        t.eq(f"the row for {want['title']} is the one the records state", got, want)
    movie = next(r for r in rows.values() if r["type"] == "movie")
    t.eq("a movie's series fields stay empty", (movie["parentId"], movie["seasonNumber"]), (None, None))
    episode = next(r for r in rows.values() if r["type"] == "episode" and r["seasonNumber"] == 1
                   and r["episodeNumber"] == 2)
    t.ok("an episode carries its series and its numbers",
         episode["parentId"] and episode["episodeNumber"] == 2)
    covers = {c: jload(p)["covers"][0] for p in glob.glob(os.path.join(EXAMPLES, "series", "*", "*", "episodes", "*",
                                                                       "sources", "*", "source.json"))
              for c in jload(p)["covers"][1:]}
    t.eq("an episode another's source covers is covered by that holder, as the catalog links it, and no other row is",
         {iid: r["coveredBy"] for iid, r in rows.items() if r["coveredBy"]}, covers)
    t.ok("and a covered episode has nothing of its own to play: it plays its holder's",
         covers and all(not rows[c]["playbackAssets"] and not rows[c]["subtitleAssets"] for c in covers)
         and all(rows[h]["playbackAssets"] for h in covers.values()), covers)
    t.ok("the rebuild says which version lost its original for good",
         any(v["permanentLoss"] for s in doc["storage"] for v in s["versions"]))
    t.ok("running it twice gives the same rows", rows_of(EXAMPLES)[0] == rows)
    people = {p["personId"]: p for p in (jload(x) for x in glob.glob(os.path.join(EXAMPLES, "people", "*", "*",
                                                                               "person.json")))}
    t.eq("the rebuild finds exactly the people the example set holds", sorted(p["id"] for p in doc["people"]),
         sorted(people))
    t.ok("with each person's texts, dates and portraits as the record states them",
         all(p["name"] == people[p["id"]]["name"] and p["biography"] == people[p["id"]]["biography"]
             and p["birthDate"] == people[p["id"]]["birthDate"]
             and [a["sha256"] for a in p["artwork"]] == [i["sha256"] for i in people[p["id"]]["images"]]
             for p in doc["people"]))
    credited = {c["personId"] for r in rows.values() for c in r["people"]}
    t.eq("and every person a credit names is one of them", credited, set(people))

    # ---- bonus material: rows of its own, as extra.json and the projection state them
    stated = {}
    for xj in sorted(glob.glob(os.path.join(EXAMPLES, "*", "*", "*", "extras", "*", "extra.json"))):
        xp, x = os.path.dirname(xj), jload(xj)
        item_dir = os.path.dirname(os.path.dirname(xp))
        decision = (jload(os.path.join(item_dir, "metadata.json"))["library"].get("extras") or {}).get(x["extraId"]) or {}
        packaged = os.path.isfile(os.path.join(xp, ".complete"))
        stated[x["extraId"]] = {
            "itemId": jload(os.path.join(item_dir, "item.json"))["itemId"], "kind": x["kind"], "title": x["title"],
            "seasonNumber": x.get("seasonNumber"), "order": decision.get("order"),
            "hidden": bool(decision.get("hidden")), "label": decision.get("label"),
            "assets": sorted(["primary"] * len(x["originalFiles"]) + ["packaged"] * packaged),
            "subtitles": len(jload(os.path.join(xp, "package.json"))["subtitles"]) if packaged else 0}
    got = {r["id"]: {"itemId": r["itemId"], "kind": r["kind"], "title": r["title"], "seasonNumber": r["seasonNumber"],
                     "order": r["order"], "hidden": r["hidden"], "label": r["label"],
                     "assets": sorted(a["kind"] for a in r["playbackAssets"]), "subtitles": len(r["subtitleAssets"])}
           for r in doc["extras"]}
    t.eq("the rebuild finds exactly the extras the example set holds, as their records and the projection state them",
         got, stated)
    t.ok("and each one's original is played from its own folder",
         all(a["path"].startswith(os.path.join(os.path.abspath(EXAMPLES), "")) and "/extras/" + r["id"] + "/" in a["path"]
             for r in doc["extras"] for a in r["playbackAssets"]), doc["extras"])
    sizes = {(jload(p)["extraId"], o["name"]): o["sizeBytes"]
             for p in glob.glob(os.path.join(EXAMPLES, "*", "*", "*", "extras", "*", "extra.json")) for o in jload(p)["originals"]}
    handed = [(r["id"], os.path.basename(a["path"]), a["sizeBytes"]) for r in doc["extras"] for a in r["playbackAssets"]
              if a["kind"] == "primary"]
    t.ok("with the size extra.json records of it", handed and all(s == sizes[(x, n)] for x, n, s in handed), handed)
    trailer = extra_of(os.path.abspath(EXAMPLES), "trailer")
    kept = os.path.join(trailer, jload(os.path.join(trailer, "extra.json"))["originalFiles"][0])
    movie_row = next(r for r in rows.values() if r["type"] == "movie")
    t.eq("a link an extra was downloaded from gets its local copy back: the original that extra keeps",
         [(v["site"], v["externalId"], v["localPath"]) for v in movie_row["trailers"]],
         [("example.org", "tears-of-steel-trailer", kept)])

    with tempfile.TemporaryDirectory() as tmp:
        tree = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, tree)
        movie_dir = glob.glob(os.path.join(tree, "movies", "*", "*"))[0]
        featurette, trailer, scene = extra_of(tree, "featurette"), extra_of(tree, "trailer"), extra_of(tree, "deleted-scene")
        early, late = "00000000-0000-4000-8000-0000000000e1", "00000000-0000-4000-8000-0000000000e2"
        for xid, at in ((late, "2026-09-19T09:00:00Z"), (early, "2026-09-19T07:00:00Z")):
            shutil.copytree(featurette, os.path.join(movie_dir, "extras", xid))
            jwrite(os.path.join(movie_dir, "extras", xid, "extra.json"),
                   dict(jload(os.path.join(featurette, "extra.json")), extraId=xid, createdAt=at))
        meta = os.path.join(movie_dir, "metadata.json")
        projected = jload(meta)
        projected["library"]["extras"][late] = {"hidden": True}
        jwrite(meta, projected)
        extras = rows_of(tree)[1]["extras"]
        t.eq("an item's extras are listed as a viewer sees them: by the order a person gave, then as they were taken in",
             [r["id"] for r in extras if r["itemId"] == os.path.basename(movie_dir)],
             [os.path.basename(featurette), early, late, os.path.basename(scene), os.path.basename(trailer)])
        t.ok("and one a person hid is still a row, marked hidden",
             next(r for r in extras if r["id"] == late)["hidden"] is True)

        bts = glob.glob(os.path.join(tree, "series", "*", "*", "extras", "*"))[0]
        os.unlink(os.path.join(bts, "checksums.sha256"))
        os.unlink(os.path.join(featurette, ".complete"))
        _, built = rows_of(tree)
        ids = {r["id"] for r in built["extras"]}
        t.ok("an extra that never finished is left out — one with no checksums, a packaged one without its .complete — "
             "and the rebuild says so",
             not ids & {os.path.basename(bts), os.path.basename(featurette)}
             and ids == {early, late, os.path.basename(scene), os.path.basename(trailer)}
             and sum("never finished, so it is left out" in n for n in built["notes"]) == 2, built["notes"])

        episode = glob.glob(os.path.join(tree, "series", "*", "*", "episodes", "*"))[0]
        shutil.copytree(bts, os.path.join(episode, "extras", os.path.basename(bts)))
        write_sums(os.path.join(episode, "extras", os.path.basename(bts)), ["extra.json", jload(
            os.path.join(bts, "extra.json"))["originalFiles"][0]])
        _, built = rows_of(tree)
        t.ok("an episode's extras/ folder is ignored, and the rebuild says so",
             os.path.basename(bts) not in {r["id"] for r in built["extras"]}
             and any("an episode has no extras" in n for n in built["notes"]), built["notes"])

    # a covered episode's link is the record's: its projection decides only where nothing records the holder's file
    with tempfile.TemporaryDirectory() as tmp:
        tree = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, tree)
        (covered, holder), = covers.items()
        folder = {jload(p)["itemId"]: os.path.dirname(p)
                  for p in glob.glob(os.path.join(tree, "series", "*", "*", "episodes", "*", "item.json"))}
        meta = os.path.join(folder[covered], "metadata.json")
        decided = jload(meta)["library"]
        jwrite(meta, dict(jload(meta), library={k: v for k, v in decided.items() if k != "coveredBy"}))
        t.eq("a covered episode whose projection does not name its holder is covered by it all the same: the record "
             "restores the link", rows_of(tree)[0][covered]["coveredBy"], holder)
        source = glob.glob(os.path.join(folder[holder], "sources", "*", "source.json"))[0]
        jwrite(source, dict(jload(source), covers=[]))
        jwrite(meta, dict(jload(meta), library=decided))
        rebuilt, built = rows_of(tree)
        t.ok("one whose projection names a holder no source of which covers it is covered by nothing, and the rebuild "
             "says the record won", rebuilt[covered]["coveredBy"] is None
             and any("the record wins, and the row is covered by nothing" in n for n in built["notes"]), built["notes"])
        shutil.rmtree(os.path.dirname(source))
        t.eq("and one whose holder has no source recorded yet is covered as its projection says: nothing contradicts it",
             rows_of(tree)[0][covered]["coveredBy"], holder)


def test_work_tree(t):
    """The share's root holds .work/ beside the record: every tool reads past it."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        before, _ = rows_of(root)
        work_tree(root)
        after, _ = rows_of(root)
        t.eq("the rebuild gives the same rows with the work tree beside the record", after, before)
        code, text = run(SWEEP, root, "--grace", "0")
        t.ok("and the sweep finds nothing in it to sweep", code == 0 and swept(text, root) == [], text)
        if have_jsonschema():
            code, text = run(VALIDATOR, root)
            t.ok("and the validator does not look at it", code == 0 and text.strip().endswith("OK"), text)


def told(tool, *argv):
    """main() of a loaded tool with these arguments: (its exit, what it printed); an exception is left to pass."""
    out, args = io.TextIOWrapper(io.BytesIO(), encoding="utf-8"), sys.argv
    sys.argv = ["tool", *map(str, argv)]
    try:
        with contextlib.redirect_stdout(out):
            code = tool.main() or 0
    except SystemExit as e:
        code = e.code or 0
    finally:
        sys.argv = args
    out.flush()
    return code, out.buffer.getvalue().decode("utf-8")


# What a record's place is given instead of what a writer gives it: another kind of value, a number no reader
# holds, a text no encoding or no path does.
MISSHAPEN = (None, True, 0, -1, 2 ** 63, 10 ** 400, 1e308, "", "x", "\ud800", "a\x00b", "9" * 5000, "../..", [], [[]],
             [None], ["x"], {}, {"x": {}}, "2026-12-24T00:00:00Z")


def places_of(doc, path=()):
    """Every place of a JSON document, each as the keys and indexes that lead to it."""
    yield path
    for k, v in doc.items() if isinstance(doc, dict) else enumerate(doc) if isinstance(doc, list) else ():
        yield from places_of(v, path + (k,))


def test_misshapen(t):
    """No record ends a tool with a traceback, and none that can't be read lets an original go: records of the
    example tree changed at random places (the same ones every run) and files that are no JSON, given to the
    validator, the rebuild and the gate."""
    rebuild, rec = load_tool(REBUILD), load_tool(RECORDS)
    validator = load_tool(VALIDATOR) if have_jsonschema() else None
    if validator:
        schemas = validator.load_schemas(os.path.join(TOOLS, "..", "library", "v2"))
        validator.load_schemas = lambda where: schemas
    rnd, raised, wrong, asked = random.Random(8), [], [], 0
    with tempfile.TemporaryDirectory() as tmp:
        root, out = os.path.join(tmp, "library"), os.path.join(tmp, "rows.json")
        shutil.copytree(EXAMPLES, root)
        files = sorted(glob.glob(os.path.join(root, "**", "*.json"), recursive=True))

        def ask(p, data, what):
            """The tools on the tree with data at p, and p as it was again."""
            before = open(p, "rb").read()
            with open(p, "wb") as f:
                f.write(data)
            for name, tool, argv in (("validator", validator, [root]), ("rebuild", rebuild, [root, "--out", out])):
                if tool is None:
                    continue
                try:
                    code, _ = told(tool, *argv)
                    if name == "validator" and what.startswith("file"):
                        wrong.extend([(name, what)] if code == 0 else [])
                    if name == "rebuild":
                        jload(out)
                except Exception as e:  # noqa: BLE001 - what a user would see as a traceback
                    raised.append((name, what, f"{type(e).__name__}: {e}"[:200]))
            with open(p, "wb") as f:
                f.write(before)

        for i in range(150):
            p = files[i % len(files)]
            doc = jload(p)
            path = rnd.choice([x for x in places_of(doc) if x])
            at = doc
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = rnd.choice(MISSHAPEN)
            ask(p, json.dumps(doc).encode(), f"{os.path.basename(p)} {path} = {str(at[path[-1]])[:20]!r}")
            asked += 1
        for name in ("item.json", "source.json", "ffprobe.json", "event.json", "version.json", "package.json", "extra.json",
                     "person.json", "metadata.json"):
            p = next(x for x in files if os.path.basename(x) == name)
            for what, data in (("cut", b'{"a": '), ("empty", b""), ("a list", b"[]"), ("no utf-8", b"\xff\xfe\x00"),
                               ("nested deep", b"[" * 200000 + b"]" * 200000), ("a number", b"7"),
                               ("digits", b'{"schema": ' + b"9" * 5000 + b"}")):
                ask(p, data, f"file {name}: {what}")
                asked += 1
        t.eq(f"none of {asked} trees with a record or a probe no writer gives ends the validator or the rebuild with a "
             f"traceback, what the rebuild writes is JSON, and the validator passes no file that is no record",
             (raised, wrong), ([], []))
        movie = next(os.path.dirname(p) for p in files if os.path.basename(p) == "item.json"
                     and jload(p)["type"] == "movie")
        jwrite(os.path.join(movie, "item.json"), dict(jload(os.path.join(movie, "item.json")), itemId=["x"]))
        told(rebuild, root, "--out", out)
        lost = [v["permanentLoss"] for s in jload(out)["storage"] if s["itemId"] == os.path.basename(movie)
                for v in s["versions"]]
        t.ok("an item whose record can't be read makes no row, and every version of it is kept for every key no deletion accepts",
             lost and all(x == sorted(load_tool(REBUILD).NEVER_ACCEPTED) for x in lost)
             and os.path.basename(movie) not in {r["id"] for r in jload(out)["items"]}, lost)
        people = [p["id"] for p in jload(out)["people"]]
        person = next(p for p in files if os.path.basename(p) == "person.json")
        jwrite(person, dict(jload(person), personId=0.5))
        code, text = run(REBUILD, root, "--out", out)
        t.eq("a person whose personId is a number makes no row and ends nothing: the others are written, in their order",
             (code, [p["id"] for p in jload(out)["people"]]),
             (0, [x for x in people if x != os.path.basename(os.path.dirname(person))]))
        code, text = run(REBUILD, root, "--compare", os.path.join(movie, "item.json"))
        jwrite(os.path.join(tmp, "export.json"), [1])
        t.ok("an export that is no export is an answer of exit 2, not a traceback, and never one that agrees",
             run(REBUILD, root, "--compare", os.path.join(tmp, "export.json"))[0] == 2 and "Traceback" not in text
             and code != 0, text)
    shapes = [None, 7, "x", [], {}, [[]], [{}], {"streams": 7}, {"streams": [7, None, {"type": "video", "dispositions": 7}]},
              {"streams": [{"type": "video", "codec": ["h264"], "captionScan": 7, "captionWindows": 7}], "essence": 7},
              {"essence": {"maxAudioChannels": "6", "audioLanguages": 7, "closedCaptionsKnown": 1}, "container": 7},
              {"essence": {"maxAudioChannels": 10 ** 400}, "container": {"durationMs": 10 ** 400}, "offList": 7}]
    readers = [rec, rebuild] + ([validator] if validator else [])
    kept, failures = [], []
    for s in shapes:
        for p in shapes:
            for other in (None, 7, [], {"windows": 7}, {"scan": 7}, {"essence": 7, "scan": 7}):
                answers = []
                for m in readers:
                    try:
                        box = s.get("essence") if isinstance(s, dict) else s
                        lost = m.deletion_gate([m.essence_as_read(box, other, m.plan_of(p, 7))], other,
                                               m.gate_holds([s], [other], [p], [other]))
                    except Exception as e:  # noqa: BLE001
                        failures.append((s, p, other, f"{type(e).__name__}: {e}"))
                        lost = None
                    answers.append(lost)
                kept.append(all(a == answers[0] and a is not None and {"closedCaptions", "interlaced"} <= set(a)
                                for a in answers))
    t.eq(f"{len(kept)} records, probes, packages and reads of a wrong shape: the gate answers each, keeps it for both of "
         f"its own keys, and all three copies say the same", (failures[:3], kept.count(False)), ([], 0))


def test_proves_itself(t):
    """Every folder written once carries the checksums of what it holds, in the format the
    system's own sha256sum checks; a version's chain holds link by link; projections carry none."""
    folders = sorted(os.path.dirname(p) for p in glob.glob(os.path.join(EXAMPLES, "**", "checksums.sha256"),
                                                           recursive=True))
    kinds = {}
    for f in folders:
        kind = ("item" if os.path.isfile(os.path.join(f, "item.json")) else
                "source" if os.path.isfile(os.path.join(f, "source.json")) else
                "event" if os.path.isfile(os.path.join(f, "event.json")) else
                "version" if os.path.isfile(os.path.join(f, "version.json")) else
                "extra" if os.path.isfile(os.path.join(f, "extra.json")) else "other")
        kinds[kind] = kinds.get(kind, 0) + 1
    items = len(glob.glob(os.path.join(EXAMPLES, "**", "item.json"), recursive=True))
    t.eq("every item, source, event, version and extra folder has its checksums, and nothing else does",
         kinds, {"item": items, "source": len(glob.glob(os.path.join(EXAMPLES, "**", "source.json"), recursive=True)),
                 "event": len(glob.glob(os.path.join(EXAMPLES, "**", "event.json"), recursive=True)),
                 "version": len(glob.glob(os.path.join(EXAMPLES, "**", "versions", "*", ".complete"), recursive=True)),
                 "extra": len(glob.glob(os.path.join(EXAMPLES, "**", "extra.json"), recursive=True))})
    tool = shutil.which("sha256sum") and ["sha256sum", "-c", "--quiet"] or \
        shutil.which("shasum") and ["shasum", "-a", "256", "-c", "--quiet"]
    if tool:
        failed = [f for f in folders if subprocess.run(tool + ["checksums.sha256"], cwd=f, capture_output=True).returncode]
        t.ok(f"`{' '.join(tool[:-1])} checksums.sha256` passes in all {len(folders)} of them", not failed, failed)
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "library")
            shutil.copytree(EXAMPLES, root)
            vj = glob.glob(os.path.join(root, "movies", "*", "*", "versions", "*", "version.json"))[0]
            jwrite(vj, dict(jload(vj), runtimeMs=1))
            t.ok("and fails in a version folder whose version.json changed",
                 subprocess.run(tool + ["checksums.sha256"], cwd=os.path.dirname(vj), capture_output=True).returncode != 0)
    else:
        t.skip("sha256sum -c passes in every one of them", "neither sha256sum nor shasum is on PATH")
    chain = True
    for mark in glob.glob(os.path.join(EXAMPLES, "**", ".complete"), recursive=True):
        vp = os.path.dirname(mark)
        package = jload(os.path.join(vp, "package.json"))
        record = "version.json" if os.path.isfile(os.path.join(vp, "version.json")) else "extra.json"
        chain &= open(mark).read().strip() == "sha256:" + digest(os.path.join(vp, "package.json"))
        chain &= package["checksums"]["sha256"] == "sha256:" + digest(os.path.join(vp, "checksums.sha256"))
        chain &= record in listing(vp) and not {".complete", "package.json", "checksums.sha256"} & set(listing(vp))
    t.ok("each version and each packaged extra is one chain: .complete names package.json, which names "
         "checksums.sha256, which lists the record it was made for and never a link above it", chain)
    extras = [os.path.dirname(p) for p in glob.glob(os.path.join(EXAMPLES, "**", "extra.json"), recursive=True)]
    t.ok("an extra's checksums list its originals too, as a version's never do: an extra is written whole and keeps them",
         extras and all(set(jload(os.path.join(x, "extra.json"))["originalFiles"]) <= set(listing(x)) for x in extras)
         and not any(n.endswith(".mkv") for vp in glob.glob(os.path.join(EXAMPLES, "**", "versions", "*"), recursive=True)
                     if os.path.isfile(os.path.join(vp, "checksums.sha256")) for n in listing(vp)), extras)
    listed = [n for f in folders for n in listing(f)]
    t.ok("and no checksums file covers a projection or an image: those are replaced whole, or named by their hash",
         not {"metadata.json", "person.json"} & set(listed)
         and not any(n.startswith("metadata/") or n.endswith((".jpg", ".png", ".webp")) and "trickplay/" not in n
                     for n in listed), listed)


def test_events(t):
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, base)
        before, doc = rows_of(base)

        # ---- package-superseded: the successor is the one to use
        ev = glob.glob(os.path.join(base, "series", "*", "*", "episodes", "*", "events",
                                    "*-package-superseded"))[0]
        aside = os.path.join(tmp, "aside")
        shutil.move(ev, aside)
        after, _ = rows_of(base)
        t.ok("package-superseded keeps the superseded package out of the rows",
             len(assets(after, "packaged")) == len(assets(before, "packaged")) + 1)
        shutil.move(aside, ev)
        t.eq("and putting the event back takes it out again", assets(rows_of(base)[0]), assets(before))

        # ---- version-removed: the folder is ignored even when it is still there
        item = os.path.dirname(os.path.dirname(ev))
        vp = sorted(glob.glob(os.path.join(item, "versions", "*")))[0]
        vid = os.path.basename(vp)
        removal = write_event(item, {"schema": "zaentrum.library.event/2", "eventId": str(uuid.uuid4()),
                                     "at": "2026-09-21T10:00:00Z", "by": "test", "kind": "version-removed",
                                     "versionId": vid})
        after, doc2 = rows_of(base)
        gone = set(assets(before)) - set(assets(after))
        t.ok("version-removed drops everything the version held", bool(gone))
        t.ok("and the rebuild says the folder was ignored",
             any("was removed by an event" in n for n in doc2["notes"]))
        shutil.rmtree(removal)
        t.eq("and without the event the version is part of the item again", assets(rows_of(base)[0]),
             assets(before))

        # ---- original-deleted: the original is not a playback asset any more
        deletion = glob.glob(os.path.join(base, "movies", "*", "*", "events", "*-original-deleted"))[0]
        shutil.move(deletion, aside)
        after, _ = rows_of(base)
        t.ok("original-deleted keeps the deleted original out of the rows",
             len(assets(after, "primary")) == len(assets(before, "primary")) + 1)
        shutil.move(aside, deletion)
        t.eq("and putting it back removes it again", assets(rows_of(base)[0]), assets(before))
        loss = [v for s in rows_of(base)[1]["storage"] for v in s["versions"] if v["permanentLoss"]]
        t.ok("the version it names is canonical and its losses are permanent",
             bool(loss) and loss[0]["canonical"] and "surround" in loss[0]["permanentLoss"])
        event_path = os.path.join(deletion, "event.json")
        kept_event = open(event_path, "rb").read()
        named = jload(event_path)["versionId"]
        lost_now = lambda: next(v for s in rows_of(base)[1]["storage"] for v in s["versions"]
                                if v["versionId"] == named)["permanentLoss"]
        losses = [lost_now()]
        for change in (lambda d: d.pop("captionsRead"),
                       lambda d: d["captionsRead"]["windows"][1].update(frames=0, end=d["captionsRead"]["windows"][1]["start"]),
                       lambda d: d["captionsRead"]["windows"][1].update(interlacedFrames=3),
                       lambda d: d.pop("sourceId"),
                       lambda d: (d.pop("sourceId"), d["captionsRead"]["windows"][1].update(interlacedFrames=3))):
            doc = jload(event_path)
            change(doc)
            with open(event_path, "w") as f:
                json.dump(doc, f)
            losses.append(lost_now())
            with open(event_path, "wb") as f:
                f.write(kept_event)
        t.eq("a deletion whose read tells the original's captions are none costs none of them, though its record "
             "keeps no read; without the read, or with a window of it that failed, its captions are lost for good, "
             "and a read that counted interlaced frames loses its fields; a deletion of the whole version, naming no "
             "source, carries the read of its one source alike",
             [("closedCaptions" in x, "interlaced" in x) for x in losses],
             [(False, False), (True, False), (True, False), (False, True), (False, False), (False, True)])
        movie_dir = os.path.dirname(os.path.dirname(deletion))
        source_dir = os.path.join(movie_dir, "sources", jload(event_path)["sourceId"])
        probe_path = os.path.join(source_dir, "ffprobe.json")
        kept_probe = open(probe_path, "rb").read()
        trials = []
        # every read of the source is kept, and the worst decides: a second deletion's clean read, after a first
        # whose read shows captions or counted fields
        for change in (lambda w: w[2].update(captions=True), lambda w: w[2].update(interlacedFrames=30),
                       lambda w: w[2].update(captions="true"), lambda w: w[2].update(frames="0")):
            first = jload(event_path)
            change(first["captionsRead"]["windows"])
            with open(event_path, "w") as f:
                json.dump(first, f)
            second = os.path.join(os.path.dirname(deletion), "20261119T081500Z-aaaaaaaa-original-deleted")
            os.makedirs(second)
            with open(os.path.join(second, "event.json"), "w") as f:
                json.dump(dict(json.loads(kept_event),
                               eventId="aaaaaaaa-5152-4b39-aa31-808de93dc3a1", at="2026-11-19T08:15:00Z"), f)
            trials.append(lost_now())
            shutil.rmtree(second)
            with open(event_path, "wb") as f:
                f.write(kept_event)
        # a probe that can't be read, or is no probe, holds both
        for text in ("{ not json", "{}", "[]"):
            with open(probe_path, "w") as f:
                f.write(text)
            trials.append(lost_now())
        with open(probe_path, "wb") as f:
            f.write(kept_probe)
        # the deleted original's record gone, or not JSON: both, and its original counts as deleted
        aside_source = os.path.join(tmp, "aside-source")
        shutil.move(source_dir, aside_source)
        gone_row = next(v for s in rows_of(base)[1]["storage"] for v in s["versions"] if v["versionId"] == named)
        trials.append(gone_row["permanentLoss"])
        shutil.move(aside_source, source_dir)
        kept_record = open(os.path.join(source_dir, "source.json"), "rb").read()
        with open(os.path.join(source_dir, "source.json"), "w") as f:
            f.write("{ not json")
        trials.append(lost_now())
        # a record whose essence says it knows it has no captions, though its picture keeps one window at its start,
        # or windows that show them, or found a signature: the read its deletion carries is clean, the record is not
        for picture in ({"captionWindows": [{"at": 0, "start": 0.0, "end": 2.0, "frames": 48, "captions": False}]},
                        {"captionWindows": [{"at": a, "start": a * 6000, "end": a * 6000 + 2, "frames": 48,
                                             "captions": a == 0.5} for a in (0.0, 0.1, 0.3, 0.5, 0.7, 0.9)]},
                        {"captionSignature": True}):
            doc = json.loads(kept_record)
            next(x for x in doc["streams"] if x["type"] == "video").update(picture)
            doc["essence"].update(closedCaptions=False, closedCaptionsKnown=True)
            with open(os.path.join(source_dir, "source.json"), "w") as f:
                json.dump(doc, f)
            trials.append(lost_now())
        # a key given twice, which a reader keeps one of: in the deletion's read (captions true, then false), and
        # in the deleted source's record (closedCaptions true, then false)
        for path, kept_bytes, key in ((event_path, kept_event, b'"captions": false'),
                                      (os.path.join(source_dir, "source.json"), kept_record, b'"closedCaptions": false')):
            assert key in kept_bytes, key
            with open(path, "wb") as f:
                f.write(kept_bytes.replace(key, key.replace(b"false", b"true") + b", " + key, 1))
            trials.append(lost_now())
            with open(path, "wb") as f:
                f.write(kept_bytes)
        # NaN in the deletion's read, which a reader takes as a number that is none, and 1e999, which is Infinity:
        # the read can't be told
        assert b'"frames": 48' in kept_event
        for bad in (b"NaN", b"1e999"):
            with open(event_path, "wb") as f:
                f.write(kept_event.replace(b'"frames": 48', b'"frames": ' + bad, 1))
            trials.append(lost_now())
        with open(event_path, "wb") as f:
            f.write(kept_event)
        with open(os.path.join(source_dir, "source.json"), "wb") as f:
            f.write(kept_record)
        t.eq("every read a source's deletions carry decides, the worst of them - one that shows captions, counted "
             "fields, says captions or frames in no form a window has -; a kept probe that can't be read or is no "
             "probe holds both; a deleted source whose record is gone or can't be read loses both; and one whose "
             "essence says it knows it has no captions loses them where its picture doesn't bear that out - one "
             "window at its start - or carries them - windows that show them, a signature found -, whatever the "
             "read says; a read or a record that gives a key twice can't be read: both; nor can a read that gives NaN, "
             "or 1e999",
             [("closedCaptions" in x, "interlaced" in x) for x in trials],
             [(True, False), (False, True), (True, False), (True, False), (True, True), (True, True), (True, True),
              (True, True), (True, True), (True, False), (True, False), (True, False), (True, True), (True, True),
              (True, True), (True, True)])
        t.eq("and its version's original counts as deleted with it",
             (gone_row["canonical"], gone_row["originalsKept"]), (True, []))

        # ---- an original in the folder of the version before a package made again is the title's file
        superseding = glob.glob(os.path.join(base, "series", "*", "*", "episodes", "*", "events",
                                             "*-package-superseded"))[0]
        episode = os.path.basename(os.path.dirname(os.path.dirname(superseding)))
        originals = [a for a in rows_of(base)[0][episode]["playbackAssets"] if a["kind"] == "primary"]
        t.ok("an original kept beside a package that was made again, in the folder of the version before, is the "
             "title's file", len(originals) == 1 and originals[0]["isPrimary"] is True, originals)
        # that folder removed by hand, the original in it, and no event saying the original was deleted
        superseded_event = jload(os.path.join(superseding, "event.json"))
        before_v, now_v = superseded_event["versionId"], superseded_event["supersededBy"]["versionId"]
        episode_dir = os.path.dirname(os.path.dirname(superseding))
        aside_version = os.path.join(tmp, "aside-version")
        shutil.move(os.path.join(episode_dir, "versions", before_v), aside_version)
        removal_event = write_event(episode_dir, {"schema": "zaentrum.library.event/2",
                                                  "eventId": "5e000000-0000-4000-8000-0000000000e2",
                                                  "at": "2026-09-21T00:00:00Z", "by": "test", "kind": "version-removed",
                                                  "versionId": before_v})
        _, by_hand = rows_of(base)
        row = next(v for s in by_hand["storage"] for v in s["versions"] if v["versionId"] == now_v)
        t.ok("and where that folder is removed by hand, the original in it and no event saying it was deleted, the "
             "original counts as deleted, with a note, and the version that plays loses what the gate says: the "
             "closed captions its picture carries",
             "closedCaptions" in row["permanentLoss"]
             and any("is listed by no version folder" in n for n in by_hand["notes"]), (row, by_hand["notes"]))
        shutil.rmtree(removal_event)
        shutil.move(aside_version, os.path.join(episode_dir, "versions", before_v))
        # a deletion of that original whose read counted interlaced frames, on the event of the version before - which
        # an event removes a day later: the read is its source's, and reaches the version that plays
        source_id = jload(os.path.join(episode_dir, "versions", before_v, "version.json"))["sourceIds"][0]
        shutil.move(os.path.join(episode_dir, "versions", before_v), aside_version)
        deleted_event = write_event(episode_dir, {
            "schema": "zaentrum.library.event/2", "eventId": "5e000000-0000-4000-8000-0000000000e3",
            "at": "2026-09-20T23:00:00Z", "by": "test", "kind": "original-deleted", "versionId": before_v,
            "sourceId": source_id, "reason": "test", "accepted": [],
            "captionsRead": {"windows": [{"at": 0.1, "start": 270.0, "end": 271.92, "frames": 48, "captions": False,
                                          "interlacedFrames": 30}], "at": "2026-09-20T22:00:00Z"}})
        removal_event = write_event(episode_dir, {"schema": "zaentrum.library.event/2",
                                                  "eventId": "5e000000-0000-4000-8000-0000000000e4",
                                                  "at": "2026-09-21T00:00:00Z", "by": "test", "kind": "version-removed",
                                                  "versionId": before_v})
        row = next(v for s_ in rows_of(base)[1]["storage"] for v in s_["versions"] if v["versionId"] == now_v)
        t.ok("a read on the event of a version since removed is its source's: it reaches the version that plays, "
             "which loses the fields it counted", "interlaced" in row["permanentLoss"], row)
        shutil.rmtree(removal_event)
        shutil.rmtree(deleted_event)
        shutil.move(aside_version, os.path.join(episode_dir, "versions", before_v))

        # ---- extra-removed: the extra has no row, even while its folder is still there
        featurette = extra_of(base, "featurette")
        movie_dir = os.path.dirname(os.path.dirname(featurette))
        xid = os.path.basename(featurette)
        retirement = write_event(movie_dir, {"schema": "zaentrum.library.event/2", "eventId": str(uuid.uuid4()),
                                             "at": "2026-09-21T10:30:00Z", "by": "test", "kind": "extra-removed",
                                             "extraId": xid})
        _, doc3 = rows_of(base)
        t.ok("extra-removed drops the extra's row, though its folder is still there",
             xid not in [r["id"] for r in doc3["extras"]] and os.path.isdir(featurette)
             and any(f"extra {xid} was removed by an event" in n for n in doc3["notes"]), doc3["notes"])
        shutil.rmtree(retirement)
        t.ok("and without the event it is a row again", xid in [r["id"] for r in rows_of(base)[1]["extras"]])

        # ---- note: nothing
        write_event(item, {"schema": "zaentrum.library.event/2", "eventId": str(uuid.uuid4()),
                           "at": "2026-09-21T11:00:00Z", "by": "test", "kind": "note",
                           "reason": "something no other record holds"})
        t.eq("a note changes nothing", assets(rows_of(base)[0]), assets(before))


# ---------------------------------------------------------------- an orphan, a loss, a missing record
def report_section(text, label):
    """The ids listed under one class of a compare report."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("  ") and not line.startswith("      "):
            inside = line.strip().startswith(label)
        elif inside and line.startswith("      "):
            out.append(line.split()[0])
    return out


# What the catalog's export query prints, verbatim: a catalog with its deletion log, and one from
# before the log existed, where deletedItems is null rather than empty.
EXPORT_SAMPLE = r'''{"exportedAt" : "2026-10-02T14:01:54Z", "items" : [{"id" : "7a9c1e3a-5b7d-4e9f-8a1c-3e5a7c9e1b3d", "type" : "movie", "title" : "Kept Film", "sortTitle" : "kept film", "year" : 2022, "description" : null, "tagline" : null, "rating" : null, "durationMs" : null, "parentId" : null, "seasonNumber" : null, "episodeNumber" : null, "metadataLocked" : false, "createdAt" : "2026-10-02T16:01:20Z", "createdBy" : null, "modifiedAt" : "2026-10-02T16:01:20Z", "externalIds" : [], "genres" : [], "tags" : [], "people" : [], "chapters" : [], "segments" : [], "playbackAssets" : [], "subtitleAssets" : [], "trailers" : [], "artwork" : []}], "deletedItems" : [{"id" : "2c4e6a8b-0d1f-4a3c-9b5d-7e9f1a3c5e7a", "deletedAt" : "2026-10-02T14:01:37Z", "deletedBy" : "anonymous"}, {"id" : "4e6a8c0e-2f3b-4c5e-8d7f-9a1b3c5e7a9c", "deletedAt" : "2026-10-02T14:01:37Z", "deletedBy" : "anonymous"}, {"id" : "6d2f1c3e-8a4b-4c1d-9e2f-0a1b2c3d4e5f", "deletedAt" : "2026-10-02T14:01:37Z", "deletedBy" : "anonymous"}, {"id" : "9b7e5d3c-1a2b-4c3d-8e4f-5a6b7c8d9e0f", "deletedAt" : "2026-10-02T14:01:37Z", "deletedBy" : "anonymous"}]}'''
EXPORT_BEFORE_LOG = r'''{"exportedAt" : "2026-10-02T14:01:03Z", "items" : [], "deletedItems" : null}'''


def outlive(tree, iid):
    """A folder the catalog deleted that outlived its item: the example movie under another id, its
    records as old as the example's."""
    src = glob.glob(os.path.join(EXAMPLES, "movies", "*", "*"))[0]
    d = os.path.join(tree, "movies", iid[:2], iid)
    shutil.copytree(src, d)
    for name in ("item.json", "metadata.json"):
        jwrite(os.path.join(d, name), dict(jload(os.path.join(d, name)), itemId=iid))
    write_sums(d, ["item.json"])
    return d


def test_export_sample(t):
    """The export the catalog's query prints, read by the tools as it is: four ids in the deletion
    log whose folders outlived them, one item kept, and the same tree against a catalog that keeps
    no log yet."""
    sample = json.loads(EXPORT_SAMPLE)
    deleted = sorted(e["id"] for e in sample["deletedItems"])
    kept = sample["items"][0]["id"]
    with tempfile.TemporaryDirectory() as tmp:
        export, before = os.path.join(tmp, "catalog.json"), os.path.join(tmp, "before-the-log.json")
        with open(export, "w") as f:
            f.write(EXPORT_SAMPLE)
        with open(before, "w") as f:
            f.write(EXPORT_BEFORE_LOG)
        empty = os.path.join(tmp, "share")
        os.makedirs(empty)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", empty, "--media", empty, "--out", out)
        t.ok("the export query's output becomes a tree",
             code == 0 and os.path.isfile(os.path.join(out, "movies", kept[:2], kept, "item.json")), text)
        for iid in deleted:
            outlive(out, iid)
        code, text = run(REBUILD, out, "--compare", export)
        t.ok("every folder its deletion log names is an orphan, and the item it keeps agrees",
             code == 0 and sorted(report_section(text, "orphan")) == deleted
             and not report_section(text, "lost") and "4 orphan(s) on storage are safe to remove" in text, text)
        code, text = run(REBUILD, out, "--compare", before)
        t.ok("against a catalog from before the log, every folder is lost and none an orphan",
             code == 1 and sorted(report_section(text, "lost")) == sorted(deleted + [kept])
             and not report_section(text, "orphan") and "deletedItems is null" in text, text)

        # the sweep reads the same export; its deletions are recent, so the grace is said, not assumed
        code, text = run(SWEEP, out, "--export", export, "--grace", "0")
        t.eq("the sweep would remove exactly the folders the log names, and keeps the item that exists",
             swept(text, out), sorted(os.path.join(out, "movies", i[:2], i) for i in deleted))
        deleted_at = datetime.datetime(2026, 10, 2, 14, 1, 37, tzinfo=datetime.timezone.utc)
        grace = int((datetime.datetime.now(datetime.timezone.utc) - deleted_at).total_seconds()) + 86400
        for iid in deleted:
            aged(os.path.join(out, "movies", iid[:2], iid), days=grace / 86400 + 1)
        code, text = run(SWEEP, out, "--export", export, "--grace", f"{grace}s")
        t.ok("but not while the deletion is younger than the grace, however old the folder", swept(text, out) == []
             and "deleted 2026-10-02T14:01:37Z, within the grace period" in text, text)
        code, text = run(SWEEP, out, "--export", before, "--grace", "0")
        t.ok("and against a catalog from before the log it sweeps no item folder at all",
             swept(text, out) == [] and "deletedItems is null" in text, text)
        code, text = run(SWEEP, out, "--export", export, "--grace", "0", "--apply")
        t.ok("--apply removes them, and the item the database holds is still there",
             code == 0 and not any(os.path.exists(os.path.join(out, "movies", i[:2], i)) for i in deleted)
             and os.path.isfile(os.path.join(out, "movies", kept[:2], kept, "item.json")), text)

    # the same export as the catalog prints it once it logs people: every entry says what it deleted, and
    # a person no title credits any more is deleted and logged as a person
    typed = json.loads(EXPORT_SAMPLE)
    for e in typed["deletedItems"]:
        e["type"] = "movie"
    person = "5f5f5f5f-0000-4000-8000-0000000000aa"
    typed["deletedItems"].append({"id": person, "type": "person", "deletedAt": "2026-10-02T14:01:37Z", "deletedBy": "catalog"})
    with tempfile.TemporaryDirectory() as tmp:
        export, empty, out = os.path.join(tmp, "catalog.json"), os.path.join(tmp, "share"), os.path.join(tmp, "library")
        jwrite(export, typed)
        os.makedirs(empty)
        run(FROM_CATALOG, "--export", export, "--packages", empty, "--media", empty, "--out", out)
        for iid in deleted:
            outlive(out, iid)
        folder = os.path.join(out, "people", person[:2], person)
        shutil.copytree(sorted(glob.glob(os.path.join(EXAMPLES, "people", "*", "*")))[0], folder)
        jwrite(os.path.join(folder, "person.json"), dict(jload(os.path.join(folder, "person.json")), personId=person))
        code, text = run(REBUILD, out, "--compare", export)
        t.ok("with typed entries the item folders it names are orphans, and so is the folder of the person it names",
             code == 0 and sorted(report_section(text, "orphan")) == deleted and report_section(text, "people: orphan") == [person]
             and "5 orphan(s) on storage are safe to remove" in text, text)
        code, text = run(SWEEP, out, "--export", export, "--grace", "0", "--apply")
        t.ok("and the sweep removes them all, the person's folder with them, and keeps the item that exists",
             code == 0 and "removed 5 target(s)" in text and not os.path.exists(folder)
             and not any(os.path.exists(os.path.join(out, "movies", i[:2], i)) for i in deleted)
             and os.path.isfile(os.path.join(out, "movies", kept[:2], kept, "item.json")), text)


def test_compare(t):
    """The export a tree is compared with starts as the rows the tree rebuilds to, so the two agree;
    each case then changes what the database holds or remembers deleting, and checks the class the
    item lands in, the id listed under it, and the exit code."""
    rows, _ = rows_of(EXAMPLES)
    movie = next(r for r in rows.values() if r["type"] == "movie")
    series = next(r for r in rows.values() if r["type"] == "series")
    episodes = sorted(iid for iid, r in rows.items() if r["type"] == "episode")

    def compare(change, *extra, tree=EXAMPLES):
        export = {"exportedAt": "2026-10-01T12:00:00Z", "items": json.loads(json.dumps(list(rows.values()))),
                  "deletedItems": []}
        change(export)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "catalog.json")
            jwrite(path, export)
            code, text = run(REBUILD, tree, "--compare", path, "--text-language", "en", *extra)
        return code, text

    section = report_section

    def drop(*ids):
        return lambda e: e.update(items=[r for r in e["items"] if r["id"] not in ids])

    def deleted(iid, at="2026-09-30T10:00:00Z", by="librarian"):
        return lambda e: e["deletedItems"].append({"id": iid, "deletedAt": at, "deletedBy": by})

    def both(*changes):
        return lambda e: [c(e) for c in changes]

    code, text = compare(lambda e: None)
    t.ok("a tree and the export it rebuilds to agree", code == 0 and "the tree and the database agree" in text, text)
    t.ok("and its extras are counted, not compared: the catalog has no table for them yet",
         "extras: 4 on storage, not compared" in text, text)

    subtitled = next(r for r in rows.values() if r["subtitleAssets"])

    def subtitle(change):
        """Change the database's row of one subtitle of an item that has one."""
        return lambda e: change(next(r for r in e["items"] if r["id"] == subtitled["id"])["subtitleAssets"][0])

    code, text = compare(subtitle(lambda x: x.update(isDefault=True)), "--ignore-fields", "id,path,hash")
    t.ok("a subtitle default a person chose is behaviour the database keeps, which no record holds: never "
         "compared, whatever --ignore-fields says", code == 0 and "the tree and the database agree" in text, text)
    code, text = compare(subtitle(lambda x: x.update(label="Chosen")), "--ignore-fields", "id,path,hash")
    t.ok("while the rest of a subtitle row is compared",
         code == 1 and "subtitleAssets.label: 1 difference(s)" in text, text)

    covered = next(r for r in rows.values() if r["coveredBy"])
    code, text = compare(lambda e: next(r for r in e["items"] if r["id"] == covered["id"]).update(coveredBy=None))
    t.ok("a covered episode the database does not link to its holder is a difference",
         code == 1 and "coveredBy: 1 difference(s)" in text and f"storage {covered['coveredBy']!r} != database None" in text,
         text)
    code, text = compare(lambda e: [r.pop("coveredBy") for r in e["items"]])
    t.ok("and an export from before the catalog linked covered episodes, which carries no coveredBy, makes no tree "
         "differ", code == 0 and "the tree and the database agree" in text, text)

    code, text = compare(both(drop(movie["id"]), deleted(movie["id"])))
    t.ok("an item the database deleted is an orphan, and an orphan alone does not fail",
         code == 0 and section(text, "orphan") == [movie["id"]] and "1 orphan(s) on storage are safe" in text, text)
    t.ok("the orphan says when and by whom", "deleted 2026-09-30T10:00:00Z by librarian" in text, text)
    director = movie["people"][0]["personId"]
    t.ok("a person only a deleted item credits, whom the log does not name, is unreferenced: kept, and not a failure",
         section(text, "people: unreferenced") == [director] and "only items the database deleted credit them" in text
         and not section(text, "people: lost"), text)

    code, text = compare(drop(movie["id"]))
    t.ok("an item the database neither holds nor deleted is lost, and fails",
         code == 1 and section(text, "lost —") == [movie["id"]] and not section(text, "orphan"), text)

    code, text = compare(both(drop(movie["id"]), deleted(movie["id"]), lambda e: e.update(deletedItems=None)))
    t.ok("a log that is null is no log: nothing can be called deleted, so the item is lost",
         code == 1 and section(text, "lost —") == [movie["id"]] and not section(text, "orphan")
         and "deletedItems is null" in text, text)
    code, text = compare(both(drop(movie["id"]), lambda e: e.pop("deletedItems")))
    t.ok("and so is an export without one",
         code == 1 and section(text, "lost —") == [movie["id"]] and "deletedItems is absent" in text, text)

    code, text = compare(lambda e: e["items"].append(
        {"id": "00000000-0000-4000-8000-0000000000aa", "type": "movie", "title": "Only Here"}))
    t.ok("an item only the database holds is a missing record, and fails",
         code == 1 and section(text, "missing record") == ["00000000-0000-4000-8000-0000000000aa"], text)
    code, text = compare(lambda e: e["items"].append(
        {"id": "00000000-0000-4000-8000-0000000000aa", "type": "movie", "title": "Only Here"}), "--subset")
    t.ok("and in a subset it is listed without failing",
         code == 0 and section(text, "missing record") == ["00000000-0000-4000-8000-0000000000aa"], text)

    code, text = compare(both(drop(series["id"], *episodes), deleted(series["id"])))
    t.ok("deleting a series makes orphans of its episodes too",
         code == 0 and sorted(section(text, "orphan")) == sorted([series["id"], *episodes]), text)
    t.ok("and says the episodes went with their series", "its series was deleted" in text, text)

    code, text = compare(both(drop(movie["id"]), deleted(movie["id"], at="2026-09-01T00:00:00Z")))
    t.ok("a record created after the deletion the log names is lost, not an orphan",
         code == 1 and section(text, "lost —") == [movie["id"]] and "created again since" in text, text)

    # the movie was created on 2026-09-18 and projected on 2026-09-20: a deletion in between explains
    # its item.json, but not the projection written after it
    code, text = compare(both(drop(movie["id"]), deleted(movie["id"], at="2026-09-19T00:00:00Z")))
    t.ok("any record newer than the deletion makes a lost item, not only its creation",
         code == 1 and section(text, "lost —") == [movie["id"]] and "holds a record of 2026-09-20T12:00:00Z" in text, text)

    with tempfile.TemporaryDirectory() as tmp:
        tree = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, tree)
        newer = os.path.join(tree, "series", series["id"][:2], series["id"], "episodes", episodes[0], "metadata.json")
        jwrite(newer, dict(jload(newer), asOf="2026-10-01T08:00:00Z"))
        code, text = compare(both(drop(series["id"], *episodes), deleted(series["id"])), tree=tree)
        t.ok("an episode's newer record keeps its deleted series, and every episode in it, from being an orphan",
             code == 1 and sorted(section(text, "lost —")) == sorted([series["id"], *episodes])
             and not section(text, "orphan"), text)

        extra = os.path.join(extra_of(tree, "featurette"), "extra.json")
        jwrite(extra, dict(jload(extra), createdAt="2026-10-01T08:00:00Z"))
        code, text = compare(both(drop(movie["id"]), deleted(movie["id"])), tree=tree)
        t.ok("an extra taken in after the deletion keeps its item from being an orphan",
             code == 1 and section(text, "lost —") == [movie["id"]] and "holds a record of 2026-10-01T08:00:00Z" in text, text)
        jwrite(extra, dict(jload(extra), createdAt="2026-09-19T08:00:00Z"))

        # a projection written before the deletion, of a row the database modified after it: on the
        # database's own clock the row outlived the deletion, so the id was created again since
        projection = os.path.join(tree, "movies", movie["id"][:2], movie["id"], "metadata.json")
        written = jload(projection)
        for what, field, value in (("reflects a row modified", "databaseUpdatedAt", "2026-10-01T08:00:00Z"),
                                   ("holds TMDB data fetched", "sources", {"tmdb": {"fetchedAt": "2026-10-01T08:00:00Z"}})):
            jwrite(projection, dict(written, **{field: value}))
            code, text = compare(both(drop(movie["id"]), deleted(movie["id"])), tree=tree)
            t.ok(f"a projection that {what} after the deletion keeps its item from being an orphan",
                 code == 1 and section(text, "lost —") == [movie["id"]] and "holds a record of 2026-10-01T08:00:00Z" in text,
                 text)
        jwrite(projection, written)

        meta = os.path.join(tree, "movies", movie["id"][:2], movie["id"], "metadata.json")
        doc = jload(meta)
        doc.pop("asOf")
        jwrite(meta, doc)
        code, text = compare(both(drop(movie["id"]), deleted(movie["id"])), tree=tree)
        t.ok("a projection without its asOf still states the moments of the row it reflects",
             code == 0 and section(text, "orphan") == [movie["id"]], text)
        for field in ("databaseUpdatedAt", "sources"):
            doc.pop(field)
        jwrite(meta, doc)
        code, text = compare(both(drop(movie["id"]), deleted(movie["id"])), tree=tree)
        t.ok("a record that states no moment counts with its file's time, which is after the deletion",
             code == 1 and section(text, "lost —") == [movie["id"]], text)
        old = datetime.datetime(2026, 9, 1, tzinfo=datetime.timezone.utc).timestamp()
        os.utime(meta, (old, old))
        code, text = compare(both(drop(movie["id"]), deleted(movie["id"])), tree=tree)
        t.ok("and before it once the file is older than the deletion",
             code == 0 and section(text, "orphan") == [movie["id"]], text)

    code, text = compare(both(drop(movie["id"]), lambda e: e["deletedItems"].append({"id": movie["id"]})))
    t.ok("a log entry with no deletedAt proves nothing, so the item is lost",
         code == 1 and section(text, "lost —") == [movie["id"]] and "no deletedAt" in text, text)

    code, text = compare(deleted(movie["id"]))
    t.ok("an item the database deleted and holds again is live, and compared as one",
         code == 0 and "held by the database again: 1" in text and not section(text, "orphan"), text)

    # ---- people: the database's people are its list when it has one, else whom its items credit
    lead = series["people"][0]["personId"]
    creator = next(c["personId"] for c in series["people"] if c["role"] == "creator")

    def uncredit(iid):
        return lambda e: [r.update(people=[]) for r in e["items"] if r["id"] == iid]

    code, text = compare(drop(movie["id"]))
    t.ok("a person a lost item credits is lost with it",
         code == 1 and section(text, "people: lost") == [director] and "which is lost" in text, text)

    code, text = compare(both(drop(movie["id"]), lambda e: e.update(deletedItems=None)))
    t.ok("with no log the item is lost, and so is the person it credits",
         code == 1 and section(text, "people: lost") == [director], text)

    with tempfile.TemporaryDirectory() as tmp:
        tree = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, tree)
        stray = "00000000-0000-4000-8000-0000000000dd"
        p = os.path.join(tree, "people", stray[:2], stray)
        shutil.copytree(os.path.join(tree, "people", director[:2], director), p)
        doc = jload(os.path.join(p, "person.json"))
        jwrite(os.path.join(p, "person.json"), dict(doc, personId=stray, name="Credited By Nothing"))
        code, text = compare(lambda e: None, tree=tree)
        t.ok("a person nothing on storage credits, whom the database does not hold, is unreferenced",
             code == 0 and section(text, "people: unreferenced") == [stray]
             and "nothing on storage credits them" in text, text)

        # ---- the catalog deletes a person no title credits any more, and logs them as a person
        def logged(pid, at="2026-09-30T10:00:00Z", **entry):
            return lambda e: e["deletedItems"].append({"id": pid, "type": "person", "deletedAt": at,
                                                       "deletedBy": "catalog", **entry})

        code, text = compare(logged(stray), tree=tree)
        t.ok("a person the log names as deleted, nothing in their folder newer, is an orphan, and an orphan alone "
             "does not fail", code == 0 and section(text, "people: orphan") == [stray]
             and not section(text, "people: unreferenced") and "deleted 2026-09-30T10:00:00Z by catalog" in text
             and "1 orphan(s) on storage are safe to remove" in text, text)
        code, text = compare(lambda e: e["deletedItems"].append({"id": stray, "deletedAt": "2026-09-30T10:00:00Z"}),
                             tree=tree)
        t.ok("an entry without a type is an item's, as in an export from before people were logged: the person "
             "stays unreferenced, and the compare says why", code == 0 and section(text, "people: unreferenced") == [stray]
             and not section(text, "people: orphan") and "no person on storage can be called deleted" in text, text)
        for kind in ("movie", "collection"):
            code, text = compare(logged(stray, type=kind), tree=tree)
            t.ok(f"and one of the type {kind!r} names no person either",
                 code == 0 and section(text, "people: unreferenced") == [stray] and not section(text, "people: orphan"), text)
        code, text = compare(logged(stray, at="2026-09-20T11:00:00Z"), tree=tree)
        t.ok("a person whose record is newer than the deletion was created again since: not an orphan",
             code == 0 and section(text, "people: unreferenced") == [stray] and "created again since" in text, text)
        code, text = compare(logged(stray, deletedAt=None), tree=tree)
        t.ok("and a log entry with no deletedAt proves nothing", code == 0 and section(text, "people: unreferenced") == [stray]
             and "no deletedAt to prove it" in text, text)

        record = jload(os.path.join(p, "person.json"))
        jwrite(os.path.join(p, "person.json"), dict(record, images=[dict(record["images"][0], fetchedAt="2026-10-01T08:00:00Z",
                                                                          origin={"source": "manual"})]))
        code, text = compare(logged(stray), tree=tree)
        t.ok("a portrait fetched after the deletion keeps the person from being an orphan",
             code == 0 and section(text, "people: unreferenced") == [stray] and "holds a record of 2026-10-01T08:00:00Z" in text,
             text)
        jwrite(os.path.join(p, "person.json"), record)
        dropped = os.path.join(p, hashlib.sha256(b"\xff\xd8 dropped portrait").hexdigest() + ".jpg")
        with open(dropped, "wb") as f:
            f.write(b"\xff\xd8 dropped portrait")
        code, text = compare(logged(stray), tree=tree)
        t.ok("and so does a file the record says nothing of, by its time, written after the deletion",
             code == 0 and section(text, "people: unreferenced") == [stray] and "created again since" in text, text)
        old = datetime.datetime(2026, 9, 1, tzinfo=datetime.timezone.utc).timestamp()
        os.utime(dropped, (old, old))
        code, text = compare(logged(stray), tree=tree)
        t.ok("but not once that file is older than the deletion", code == 0 and section(text, "people: orphan") == [stray], text)

    code, text = compare(both(uncredit(movie["id"]), logged(director)))
    t.ok("an item record on storage that still credits a deleted person is a note: they are an orphan all the same, "
         "and not one safe to remove", section(text, "people: orphan") == [director]
         and f"a note: {movie['id']} on storage still credits them" in text
         and "orphan(s) on storage are safe to remove" not in text, text)
    code, text = compare(logged(lead))
    t.ok("a deleted person the database holds again is present, and compared as the live person they are",
         code == 0 and not section(text, "people: orphan") and "people in the deletion log but held by the database again: 1" in text,
         text)
    typed = lambda kind: lambda e: e["deletedItems"].append({"id": movie["id"], "type": kind, "deletedAt": "2026-09-30T10:00:00Z",
                                                            "deletedBy": "librarian"})
    code, text = compare(both(drop(movie["id"]), typed("movie")))
    t.ok("an entry of an item's own type is the item's", code == 0 and section(text, "orphan") == [movie["id"]], text)
    for kind in ("person", "collection"):
        code, text = compare(both(drop(movie["id"]), typed(kind)))
        t.ok(f"and one of the type {kind!r} proves nothing of an item, which is lost",
             code == 1 and section(text, "lost —") == [movie["id"]] and not section(text, "orphan"), text)

    code, text = compare(uncredit(series["id"]))
    t.ok("a person on storage that an item the database holds still credits is lost",
         code == 1 and section(text, "people: lost") == sorted([lead, creator]) and "which the database holds" in text, text)

    code, text = compare(lambda e: e.update(people=[{"id": director, "name": "Ian Hubert"},
                                                    {"id": creator, "name": "Noor Example"}]))
    t.ok("with a people list, a person it does not hold is judged by the list",
         code == 1 and section(text, "people: lost") == [lead], text)

    code, text = compare(lambda e: e["items"][0].setdefault("people", []).append(
        {"personId": "00000000-0000-4000-8000-0000000000bb", "name": "Nobody Recorded", "role": "actor"}))
    t.ok("a person the database credits who has no record on storage is a missing record",
         code == 1 and section(text, "people: missing record") == ["00000000-0000-4000-8000-0000000000bb"], text)

    code, text = compare(lambda e: e.update(people=[
        {"id": director, "name": "Ian Hubert", "biography": "Someone else's life."},
        {"id": lead, "name": "Mara Example"}, {"id": creator, "name": "Noor Example"}]), "--text-language", "en")
    t.ok("a field the people list carries is compared", code == 1 and "people.biography: 1 difference" in text, text)
    code, text = compare(lambda e: e.update(people=[{"id": director, "name": "Ian Hubert"},
                                                    {"id": lead, "name": "Mara Example"},
                                                    {"id": creator, "name": "Noor Example"}]))
    t.ok("and a field it does not carry is not", code == 0 and "the tree and the database agree" in text, text)

    listed = lambda e: e.update(people=[{"id": director, "name": "Ian Hubert"}, {"id": lead, "name": "Mara Example"},
                                        {"id": creator, "name": "Noor Example"},
                                        {"id": "00000000-0000-4000-8000-0000000000cc", "name": "Only Listed"}])
    code, text = compare(listed)
    t.ok("a person the people list holds who is not on storage is a missing record",
         code == 1 and section(text, "people: missing record") == ["00000000-0000-4000-8000-0000000000cc"], text)
    code, text = compare(listed, "--subset")
    t.ok("and in a subset, when no item on storage credits them, it is listed without failing",
         code == 0 and section(text, "people: missing record") == ["00000000-0000-4000-8000-0000000000cc"]
         and "1 of which a subset is expected to lack" in text, text)

    # ---- how fresh a projection is: the state of its row it reflects, against the row the export holds
    def modified(iid, at):
        return lambda e: [r.update(modifiedAt=at) for r in e["items"] if r["id"] == iid]

    code, text = compare(modified(movie["id"], "2026-09-25T00:00:00Z"))
    t.ok("a projection whose row the database modified since is stale, and fails though no field it holds differs",
         code == 1 and section(text, "stale projection") == [movie["id"]] and "1 difference(s)" in text
         and "project it again, never edit the file" in text, text)
    code, text = compare(both(modified(movie["id"], "2026-09-25T00:00:00Z"),
                              lambda e: [r.update(title="Tears of Steel (Remastered)") for r in e["items"] if r["id"] == movie["id"]]))
    t.ok("and the differences a stale projection explains are marked as its",
         code == 1 and f"{movie['id']}: storage 'Tears of Steel' != database 'Tears of Steel (Remastered)' — stale projection"
         in text, text)
    code, text = compare(modified(movie["id"], "2026-09-01T00:00:00Z"))
    t.ok("a projection that reflects a later state of its row than the export holds is ahead of it, and fails",
         code == 1 and section(text, "projection ahead of the database") == [movie["id"]]
         and not section(text, "stale projection"), text)
    code, text = compare(modified(movie["id"], "2026-09-20T11:55:00.400Z"))
    t.ok("to the second: a row modified within the second its projection reflects is not stale",
         code == 0 and not section(text, "stale projection"), text)
    code, text = compare(modified(movie["id"], "2026-09-20T13:55:00+02:00"))
    t.ok("and one moment written in another zone is the same moment", code == 0, text)
    code, text = compare(lambda e: [r.pop("modifiedAt") for r in e["items"]])
    t.ok("a row the export gives no modification time is not judged",
         code == 0 and "the tree and the database agree" in text, text)
    code, text = compare(modified(movie["id"], "2026-09-25T00:00:00Z"), "--ignore-fields", "id,path,hash,modifiedAt")
    t.ok("and with modifiedAt ignored, no projection is", code == 0 and not section(text, "stale projection"), text)
    with tempfile.TemporaryDirectory() as tmp:
        tree = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, tree)
        meta = os.path.join(tree, "movies", movie["id"][:2], movie["id"], "metadata.json")
        jwrite(meta, {k: v for k, v in jload(meta).items() if k != "databaseUpdatedAt"})
        code, text = compare(modified(movie["id"], "2026-09-25T00:00:00Z"), tree=tree)
        t.ok("a projection that does not say which state it reflects is of unknown freshness: said, and not a failure",
             code == 0 and "freshness unknown: 1 projection(s)" in text and not section(text, "stale projection"), text)

    _, built = rows_of(EXAMPLES)

    def people_list(**lead_changes):
        """The export's people list as the tree's own people rows, the lead's changed."""
        return lambda e: e.update(people=[dict(p, **(lead_changes if p["id"] == lead else {}))
                                          for p in json.loads(json.dumps(built["people"]))])

    code, text = compare(people_list())
    t.ok("an export whose people list is the tree's own people agrees: every field of it compared, portraits included",
         code == 0 and "the tree and the database agree" in text, text)
    code, text = compare(people_list(modifiedAt="2026-09-25T00:00:00Z"))
    t.ok("a person whose row changed after their projection is a stale projection, and fails",
         code == 1 and section(text, "people: stale projection") == [lead] and not section(text, "stale projection"), text)

    code, text = compare(lambda e: [r.update(tmdbFetchedAt="2026-09-21T00:00:00Z") for r in e["items"] if r["id"] == movie["id"]])
    t.ok("an item row's TMDB freshness is compared where the export carries it",
         code == 1 and "tmdbFetchedAt: 1 difference(s)" in text, text)
    code, text = compare(lambda e: [[r.pop(k) for k in ("tmdbFetchedAt", "tmdbChangedAt")] for r in e["items"]])
    t.ok("and an export that does not carry it, as the catalog's items do not yet, makes no difference", code == 0, text)
    code, text = compare(lambda e: [a.update(isPrimary=False) for r in e["items"] if r["id"] == movie["id"] for a in r["artwork"]])
    t.ok("an image row's primary flag is compared where the export carries it",
         code == 1 and "artwork.isPrimary: 1 difference(s)" in text, text)
    code, text = compare(lambda e: [[a.pop(k) for k in ("isPrimary", "sourcePath", "width", "height")]
                                    for r in e["items"] for a in r["artwork"]])
    t.ok("and an export from before image rows carried it, its dimensions or its TMDB path makes no difference",
         code == 0, text)


# ---------------------------------------------------------------- v1 -> v2
def test_from_v1(t):
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "v1")
        shutil.copytree(V1_EXAMPLES, src)
        v1_manifests = {os.path.basename(os.path.dirname(p)): jload(p)
                        for p in glob.glob(os.path.join(src, "**", "manifest.json"), recursive=True)}
        code, text = run(FROM_V1, "--in", src, "--in-place")
        t.ok("the v1 example tree converts", code == 0 and "converted" in text, text)
        t.ok("no manifest.json is left", not glob.glob(os.path.join(src, "**", "manifest.json"), recursive=True))
        t.ok("every item folder has an item.json",
             len(glob.glob(os.path.join(src, "**", "item.json"), recursive=True)) == len(v1_manifests))

        if have_jsonschema():
            code, text = run(VALIDATOR, src)
            t.ok("the records keep the names v1 gave the files, which the validator names the tool for",
                 code == 1 and "is a name the original arrived under" in text and "library-v2-neutral-names.py" in text,
                 text)
        code, text = run(NEUTRAL, src, "--apply")
        t.ok("library-v2-neutral-names.py gives the tree the names the library gives its files", code == 0, text)
        if have_jsonschema():
            code, text = run(VALIDATOR, "--check-checksums", src)
            t.ok("the result passes validate-library-v2.py", code == 0 and text.strip().endswith("OK"), text)
        else:
            t.skip("the result passes validate-library-v2.py", "jsonschema is not importable here")
        code, text = run(MEDIA_CHECK, "--checksums", src)
        t.ok("the result passes the media check", code == 0, text)

        rows, _ = rows_of(src)
        for iid, man in v1_manifests.items():
            row = rows.get(iid)
            t.ok(f"{man['title']} survived the split", row is not None and row["title"] == man["title"])
            if row and man.get("durationMs"):
                packaged = [a for a in row["playbackAssets"] if a["kind"] == "packaged"]
                t.ok(f"{man['title']} kept the duration of the package v1 held",
                     any(a["durationMs"] == man["durationMs"] for a in packaged))
        episode = next(r for r in rows.values() if r["type"] == "episode")
        t.ok("the episode kept both of its versions",
             len([a for a in episode["playbackAssets"] if a["kind"] == "packaged"]) == 2)
        item = jload(glob.glob(os.path.join(src, "movies", "*", "*", "item.json"))[0])
        t.ok("the item records where it came from",
             (item.get("provenance") or {}).get("legacyItemId") == item["itemId"])
        meta = jload(glob.glob(os.path.join(src, "movies", "*", "*", "metadata.json"))[0])
        t.ok("the images are named by their own content",
             all(i["file"].split(".")[0] == i["sha256"].split(":")[1] for i in meta["images"]))
        t.ok("a backdrop v1 held as the poster's bytes is still a backdrop, sharing the poster's one file",
             {i["kind"] for i in meta["images"]} >= {"poster", "backdrop"}
             and len({i["file"] for i in meta["images"] if i["kind"] in ("poster", "backdrop")}) == 1
             and len(os.listdir(os.path.join(os.path.dirname(glob.glob(os.path.join(src, "movies", "*", "*",
                                                                                     "metadata.json"))[0]),
                                             "metadata"))) == len({i["file"] for i in meta["images"]}),
             meta["images"])
        t.ok("the decisions the database held are projected, not lost",
             meta["library"]["primaryVersionId"] and meta["library"]["match"]["status"] == "matched")

        before = tree_files(src)
        code, text = run(FROM_V1, "--in", src, "--in-place")
        t.ok("a second run changes nothing", code == 0 and tree_files(src) == before, text)
        code, text = run(NEUTRAL, src, "--apply")
        t.ok("and neither does the tool a second time", code == 0 and "nothing to do" in text and tree_files(src) == before,
             text)

    # a deleted original becomes an event
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "v1")
        shutil.copytree(V1_EXAMPLES, src)
        mp = glob.glob(os.path.join(src, "movies", "*", "*", "manifest.json"))[0]
        man = jload(mp)
        source = man["versions"][0]["sources"][0]
        source["state"] = "deleted"
        source["file"]["deletedAt"] = "2026-09-15T08:00:00Z"
        source["file"]["path"] = None
        jwrite(mp, man)
        os.unlink(os.path.join(os.path.dirname(mp), source["file"]["name"]))
        code, text = run(FROM_V1, "--in", src, "--in-place")
        run(NEUTRAL, src, "--apply")
        events = glob.glob(os.path.join(src, "movies", "*", "*", "events", "*-original-deleted", "event.json"))
        t.ok("a v1 source that said it was deleted becomes an original-deleted event",
             code == 0 and len(events) == 1, text)
        if events:
            ev = jload(events[0])
            t.ok("the event accepts what the records say the package failed to carry",
                 ev["accepted"] and all(":" in x or x[0].islower() for x in ev["accepted"]))
            t.eq("and its folder is named for the moment it happened, its id and its kind",
                 os.path.basename(os.path.dirname(events[0])),
                 f"20260915T080000Z-{ev['eventId'][:8]}-original-deleted")
        if have_jsonschema():
            code, text = run(VALIDATOR, "--check-media", src)
            t.ok("a tree with a deletion still validates", code == 0, text)


# ---------------------------------------------------------------- catalog -> v2
TRAILER = "Example Film - Trailer.mp4"


def fake_export(root, with_original=True, trailer=False):
    """A catalog export, a package store and a source file, as the demo share holds them; with
    trailer, the trailer link was downloaded too, to media/trailers/."""
    media, packages = os.path.join(root, "media"), os.path.join(root, "packages")
    iid = "11111111-2222-4333-8444-555555555555"
    name = "Example Film (2024).mkv"
    os.makedirs(media, exist_ok=True)
    original = b"an original that no probe here can read\n" * 100
    if with_original:
        with open(os.path.join(media, name), "wb") as f:
            f.write(original)
    if trailer:
        os.makedirs(os.path.join(media, "trailers"), exist_ok=True)
        with open(os.path.join(media, "trailers", TRAILER), "wb") as f:
            f.write(b"a downloaded trailer that no probe here can read\n" * 20)
    pkg = os.path.join(packages, "movies", iid[:2], iid)
    for rel, body in (("hls/master.m3u8", "#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=4200000\nv0/playlist.m3u8\n"),
                      ("hls/v0/playlist.m3u8", "#EXTM3U\n#EXT-X-ENDLIST\n"),
                      ("hls/a0/playlist.m3u8", "#EXTM3U\n#EXT-X-ENDLIST\n"),
                      ("subs/0.vtt", "WEBVTT\n\n00:00:00.000 --> 00:00:02.000\nhello\n"),
                      (".complete", "2026-09-01T10:00:00+00:00\n")):
        os.makedirs(os.path.dirname(os.path.join(pkg, rel)), exist_ok=True)
        with open(os.path.join(pkg, rel), "w") as f:
            f.write(body)
    jwrite(os.path.join(pkg, "manifest.json"), {
        "version": 2, "itemId": iid, "type": "movie", "title": "Example Film", "year": 2024,
        "tmdbId": "1234", "durationMs": 600000, "packagedAt": "2026-09-01T10:00:00+00:00",
        "packager": "shaka-packager version 3.0.4",
        "renditions": {"video": [{"id": "v0", "dir": "hls/v0", "codec": "hev1.1.6.L120.B0", "width": 1920,
                                  "height": 800, "bitrateBps": 4000000, "hdr": False, "frameRate": "24/1",
                                  "segments": 100, "targetDuration": 6}],
                       "audio": [{"id": "a0", "dir": "hls/a0", "codec": "mp4a.40.2", "language": "eng",
                                  "title": "", "default": True, "channels": 2, "bitrateBps": 192000,
                                  "segments": 100, "visible": True}]},
        "subtitles": [{"id": "sub0", "path": "subs/0.vtt", "language": "ger", "title": "", "default": True,
                       "forced": False, "format": "webvtt", "visible": True}]})
    png = (b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR" + (2).to_bytes(4, "big") +
           (3).to_bytes(4, "big") + b"\x08\x06\x00\x00\x00" + b"\x00" * 4)
    export = {"exportedAt": "2026-09-21T17:00:00Z", "items": [{
        "id": iid, "type": "movie", "title": "Example Film", "sortTitle": "example film", "year": 2024,
        "description": "A film that stands in for a real one.", "tagline": "Only an example.",
        "rating": 7.5, "durationMs": 600000, "parentId": None, "seasonNumber": None,
        "episodeNumber": None, "metadataLocked": False, "createdAt": "2026-07-01T09:00:00Z",
        "createdBy": None, "modifiedAt": "2026-08-01T09:00:00Z",
        "externalIds": [{"source": "tmdb", "externalId": "1234"}, {"source": "imdb", "externalId": "tt9999999"}],
        "genres": ["Drama"], "tags": ["example"],
        "people": [{"personId": "99999999-8888-4777-8666-555555555555", "name": "A Director", "role": "director"}],
        "chapters": [{"startMs": 0, "endMs": 300000, "title": "One", "ordinal": 1},
                     {"startMs": 300000, "endMs": 600000, "title": "Two", "ordinal": 2}],
        "segments": [{"kind": "credits", "startMs": 580000, "endMs": 600000, "source": "blackframe",
                      "confidence": 0.8, "label": "black 20.0s"}],
        "playbackAssets": [
            {"id": "a1", "path": f"/var/lib/katalog/media/{name}", "kind": "primary", "codec": None,
             "resolution": None, "bitrateKbps": None, "sizeBytes": len(original), "hash": None, "isPrimary": True,
             "audioCodec": None, "audioLanguage": None, "audioChannels": None, "audioBitrateKbps": None,
             "audioTrackCount": None, "subtitleTrackCount": None, "durationMs": None},
            {"id": "a2", "path": f"/var/lib/katalog/packages/movies/{iid[:2]}/{iid}/manifest.json",
             "kind": "packaged", "codec": "hev1.1.6.L120.B0", "resolution": "1920x800", "bitrateKbps": 4200,
             "sizeBytes": 0, "hash": None, "isPrimary": False, "audioCodec": "mp4a.40.2",
             "audioLanguage": "eng", "audioChannels": 2, "audioBitrateKbps": 192, "audioTrackCount": 1,
             "subtitleTrackCount": 1, "durationMs": 600000}],
        "subtitleAssets": [{"id": "s1", "path": f"/var/lib/katalog/packages/movies/{iid[:2]}/{iid}/subs/0.vtt",
                            "format": "webvtt", "language": "ger", "label": "", "isDefault": True}],
        "trailers": [{"source": "tmdb", "site": "YouTube", "externalId": "abc123",
                      "url": "https://example.org/abc123", "title": "Trailer", "durationSec": 90,
                      "localPath": f"/var/lib/katalog/media/trailers/{TRAILER}" if trailer else None}],
        "artwork": [{"kind": "poster", "contentType": "image/png", "fetchedAt": "2026-07-01T09:05:00Z",
                     "base64": base64.b64encode(png).decode()}]}]}
    path = os.path.join(root, "catalog.json")
    jwrite(path, export)
    return path, media, packages, iid, len(original)


def test_images_of_several_kinds(t):
    """An artwork row is an image of its kind, so rows of several kinds with one image's bytes — a backdrop
    that is the poster, as the catalog makes an episode's — are an entry of each kind sharing the one
    file, listed by kind whatever order the export lists them in, and the rebuild gives every kind back."""
    ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
    for kinds in (("poster", "backdrop"), ("thumb", "poster", "backdrop")):
        with tempfile.TemporaryDirectory() as tmp:
            export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"))
            e = jload(export)
            art = e["items"][0]["artwork"][0]
            e["items"][0]["artwork"] = [dict(art, kind=k) for k in kinds]
            jwrite(export, e)
            out = os.path.join(tmp, "library")
            code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
            d = os.path.join(out, "movies", iid[:2], iid)
            images = jload(os.path.join(d, "metadata.json"))["images"]
            named = f"{len(kinds)} kinds of one image's bytes"
            t.eq(f"{named} are an entry of each kind, listed by kind whatever order the export lists them in",
                 [i["kind"] for i in images], sorted(kinds))
            digest = hashlib.sha256(base64.b64decode(art["base64"])).hexdigest()
            t.ok(f"{named} share the one file, which metadata/ holds once, and the run has nothing to say of it",
                 code == 0 and {i["file"] for i in images} == {digest + ".png"}
                 and os.listdir(os.path.join(d, "metadata")) == [digest + ".png"] and "byte-identical" not in text,
                 text)
            if have_jsonschema():
                code, vtext = run(VALIDATOR, "--check-media", out)
                t.ok(f"{named}: the validator accepts them", code == 0 and vtext.strip().endswith("OK"), vtext)
            else:
                t.skip(f"{named}: the validator accepts them", "jsonschema is not importable here")
            code, mtext = run(MEDIA_CHECK, out)
            t.ok(f"{named}: and the media check", code == 0 and mtext.strip().endswith("OK"), mtext)
            rows, _ = rows_of(out, "--text-language", "und")
            t.eq(f"{named}: the rebuild gives every kind back, each of those bytes",
                 sorted((a["kind"], a["sha256"]) for a in rows[iid]["artwork"]),
                 sorted((k, "sha256:" + digest) for k in kinds))
            code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und", "--ignore-fields", ignore)
            t.ok(f"{named}: and --compare of the title is clean", code == 0 and "the tree and the database agree" in ctext,
                 ctext)
            if len(kinds) == 2:
                mp = os.path.join(d, "metadata.json")
                jwrite(mp, dict(jload(mp), images=[i for i in images if i["kind"] == "poster"]))
                code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und", "--ignore-fields",
                                  ignore)
                t.ok("a tree that lists the backdrop only as the poster, as one written before did, has lost the "
                     "backdrop, and --compare says so",
                     code == 1 and "artwork: 1 difference(s)" in ctext and "storage 'missing'" in ctext
                     and "'kind': 'backdrop'" in ctext, ctext)


def test_from_catalog(t):
    with tempfile.TemporaryDirectory() as tmp:
        share = os.path.join(tmp, "share")
        export, media, packages, iid, size = fake_export(share)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media,
                         "--out", out)
        t.ok("an export, a package store and an original become a tree", code == 0, text)
        if have_jsonschema():
            code, text = run(VALIDATOR, "--check-checksums", out)
            t.ok("the tree passes validate-library-v2.py", code == 0 and text.strip().endswith("OK"), text)
        else:
            t.skip("the tree passes validate-library-v2.py", "jsonschema is not importable here")
        code, text = run(MEDIA_CHECK, "--checksums", out)
        t.ok("the tree passes the media check", code == 0, text)

        code, text = run(REBUILD, out, "--compare", export, "--text-language", "und",
                         "--ignore-fields", "id,path,hash,codec,resolution,bitrateKbps,"
                                            "durationMs,sizeBytes")
        t.ok("the rebuilt rows agree with the export they came from — its subtitle's default, behaviour the "
             "database keeps, not compared, as the compare says",
             code == 0 and "the tree and the database agree" in text
             and "(ignoring bitrateKbps, codec, durationMs, hash, id, isDefault, path, resolution, sizeBytes)" in text,
             text)

        rows, _ = rows_of(out, "--text-language", "und")
        row = rows[iid]
        t.eq("the texts come back", (row["title"], row["tagline"], row["description"][:5]),
             ("Example Film", "Only an example.", "A fil"))
        t.eq("the chapters come back on the version's timeline", [c["startMs"] for c in row["chapters"]],
             [0, 300000])
        t.eq("the segments keep the detector that found them",
             [(s["kind"], s["source"]) for s in row["segments"]], [("credits", "blackframe")])
        t.eq("the package's subtitle is a subtitle asset again, and no default — which subtitle a viewer gets is "
             "behaviour, which no record holds, not the default its playlist says",
             [(s["language"], s["isDefault"]) for s in row["subtitleAssets"]], [("ger", False)])
        t.eq("the image comes back with the hash of its own bytes",
             [a["sha256"] == "sha256:" + hashlib.sha256(
                 open(os.path.join(out, "movies", iid[:2], iid, "metadata",
                                   a["file"].split(os.sep)[-1]), "rb").read()).hexdigest()
              for a in row["artwork"]], [True])

        source = jload(glob.glob(os.path.join(out, "movies", "*", "*", "sources", "*", "source.json"))[0])
        t.ok("a source that could not be probed says so rather than guessing",
             source["probe"]["at"] is not None or "not available" in (source["probe"].get("note") or ""))
        t.ok("and it still carries the file's size, mtime and fingerprint",
             source["file"]["sizeBytes"] == size and source["file"]["mtime"].endswith("Z")
             and source["file"]["fixity"]["qh1"].startswith("sha256:"))
        version = jload(glob.glob(os.path.join(out, "movies", "*", "*", "versions", "*", "version.json"))[0])
        vp = glob.glob(os.path.join(out, "movies", "*", "*", "versions", "*"))[0]
        t.eq("the version keeps the original it was given, under the name the library gives it, which its source "
             "record names too", (version["originalFiles"], source["file"]["name"], "origin" in source,
                                  os.path.getsize(os.path.join(vp, "original.mkv"))),
             (["original.mkv"], "original.mkv", False, size))
        package = jload(glob.glob(os.path.join(out, "movies", "*", "*", "versions", "*", "package.json"))[0])
        t.eq("the package is derived while the original is beside it", package["role"], "derived")
        t.eq("its peak bandwidth is the one the master playlist advertises",
             package["peakBandwidthBps"], 4200000)
        t.eq("every playback field crossed over", (package["durationMs"], package["renditions"]["video"][0]["codec"],
                                                   package["renditions"]["audio"][0]["language"],
                                                   package["subtitles"][0]["path"]),
             (600000, "hev1.1.6.L120.B0", "eng", "subs/0.vtt"))

        # two runs, the same bytes
        again = os.path.join(tmp, "library-again")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media,
                         "--out", again)
        t.ok("a second run into a fresh folder writes the same bytes",
             code == 0 and tree_files(out) == tree_files(again), text)

    # --media-mode none leaves the bytes where they are and the package is the only copy
    with tempfile.TemporaryDirectory() as tmp:
        share = os.path.join(tmp, "share")
        export, media, packages, iid, size = fake_export(share)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media,
                         "--out", out, "--media-mode", "none")
        package = jload(glob.glob(os.path.join(out, "movies", "*", "*", "versions", "*", "package.json"))[0])
        t.ok("with the original left where it is, the package is canonical",
             code == 0 and package["role"] == "canonical", text)
        t.ok("and the original is still on the share", os.path.isfile(os.path.join(media, os.listdir(media)[0])))

    # an item whose original is gone keeps its texts and loses its versions
    with tempfile.TemporaryDirectory() as tmp:
        share = os.path.join(tmp, "share")
        export, media, packages, iid, size = fake_export(share, with_original=False)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media,
                         "--out", out)
        d = os.path.join(out, "movies", iid[:2], iid)
        t.ok("an item whose original cannot be read keeps its identity and its texts",
             os.path.isfile(os.path.join(d, "item.json")) and os.path.isfile(os.path.join(d, "metadata.json")))
        t.ok("and says why it has no version", "no original could be read" in text, text)
        t.ok("and writes no version folder", not os.path.isdir(os.path.join(d, "versions")))

    # a dry run touches nothing
    with tempfile.TemporaryDirectory() as tmp:
        share = os.path.join(tmp, "share")
        export, media, packages, iid, size = fake_export(share)
        out = os.path.join(tmp, "library")
        before = tree_files(share)
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media,
                         "--out", out, "--dry-run")
        t.ok("a dry run writes nothing and moves nothing",
             code == 0 and not os.path.exists(out) and tree_files(share) == before, text)


def fake_ffprobe(bin_dir):
    """An ffprobe that reports one 1080p video and one English stereo audio stream for any file, so a
    probed record can be written where no real probe could read the placeholder bytes."""
    os.makedirs(bin_dir, exist_ok=True)
    probe = {"format": {"format_name": "mov,mp4,m4a,3gp,3g2,mj2", "duration": "90.000", "bit_rate": "4000000", "tags": {}},
             "streams": [{"index": 0, "codec_type": "video", "codec_name": "h264", "profile": "High", "width": 1920,
                          "height": 1080, "pix_fmt": "yuv420p", "avg_frame_rate": "24/1", "field_order": "progressive",
                          "disposition": {"default": 1}, "tags": {}},
                         {"index": 1, "codec_type": "audio", "codec_name": "aac", "channels": 2,
                          "channel_layout": "stereo", "sample_rate": "48000", "disposition": {"default": 1},
                          "tags": {"language": "eng"}}],
             "chapters": []}
    path = os.path.join(bin_dir, "ffprobe")
    with open(path, "w") as f:
        f.write(f"#!{sys.executable}\nimport sys\n"
                f"print('ffprobe version 9.9-test') if '-version' in sys.argv else print({json.dumps(json.dumps(probe))})\n")
    os.chmod(path, 0o755)
    return dict(os.environ, PATH=bin_dir + os.pathsep + os.environ.get("PATH", ""))


def run_with(env, *args):
    r = subprocess.run([sys.executable, *[str(a) for a in args]], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def test_from_catalog_extras(t):
    """A trailer the catalog downloaded is a local file of its own: an extra of kind trailer beside its
    movie or series, while its link stays a link."""
    with tempfile.TemporaryDirectory() as tmp:
        share = os.path.join(tmp, "share")
        export, media, packages, iid, _ = fake_export(share, trailer=True)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        d = os.path.join(out, "movies", iid[:2], iid)
        found = glob.glob(os.path.join(d, "extras", "*", "extra.json"))
        x = jload(found[0]) if found else {}
        xp = os.path.dirname(found[0]) if found else tmp
        t.ok("a downloaded trailer becomes an extra of kind trailer beside its movie",
             code == 0 and len(found) == 1 and x.get("kind") == "trailer", text)
        t.eq("which keeps the file under the name the library gives an original, with the title of its link",
             (x.get("originalFiles"), x.get("title")), (["original.mp4"], "Trailer"))
        t.ok("copied in, so the share keeps its own",
             os.path.isfile(os.path.join(xp, "original.mp4")) and open(os.path.join(xp, "original.mp4"), "rb").read()
             == open(os.path.join(media, "trailers", TRAILER), "rb").read())
        kept, mc = os.path.join(xp, "original.mp4"), load_tool(MEDIA_CHECK)
        t.eq("and described as a source record describes its file: its size, its qh1 and its sha256",
             x.get("originals"), [{"name": "original.mp4", "sizeBytes": os.path.getsize(kept) if found else None,
                                   "fixity": {"qh1": mc.qh1(kept) if found else None,
                                              "sha256": mc.sha_file(kept) if found else None,
                                              "sha256At": "2026-09-21T17:00:00Z"}}])
        t.eq("and finished by the checksums written last, over the record and the file",
             sorted(listing(xp)) if os.path.isfile(os.path.join(xp, "checksums.sha256")) else None,
             sorted(["extra.json", "original.mp4"]))
        t.ok("and nothing in its folder names the file as it came", not any(
            b"Trailer.mp4" in open(os.path.join(xp, n), "rb").read() for n in ("extra.json", "checksums.sha256")))
        t.ok("a trailer nothing could probe says so rather than guessing", "probe" not in x and x.get("runtimeMs") is None
             and "trailer Example Film - Trailer.mp4 was not probed" in text, text)
        t.eq("its link is still a link", [(v["site"], v["key"]) for v in jload(os.path.join(d, "metadata.json"))["videos"]],
             [("YouTube", "abc123")])
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", out)
            t.ok("the tree passes validate-library-v2.py", code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("the tree passes validate-library-v2.py", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--checksums", out)
        t.ok("and the media check", code == 0 and "'extras': 1" in mtext, mtext)
        t.eq("whose origin names the link it was downloaded from", x.get("origin"),
             {"kind": "link", "site": "YouTube", "externalId": "abc123", "url": "https://example.org/abc123"})
        rows, built = rows_of(out, "--text-language", "und")
        t.eq("the rebuild gives the trailer back as an extra row, played from its folder",
             [(r["itemId"], r["kind"], [a["kind"] for a in r["playbackAssets"]]) for r in built["extras"]],
             [(iid, "trailer", ["primary"])])
        t.eq("and gives the link its local copy back: the trailer the extra keeps",
             [v["localPath"] for v in rows[iid]["trailers"]], [os.path.join(xp, "original.mp4")])
        code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und",
                          "--ignore-fields", "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes")
        t.ok("so it agrees with the export it came from, the link's localPath included: it has its local copy",
             code == 0 and "the tree and the database agree" in ctext and "localPath" not in ctext, ctext)
        e = jload(export)
        e["items"][0]["trailers"][0]["localPath"] = None
        jwrite(os.path.join(tmp, "no-copy.json"), e)
        code, ctext = run(REBUILD, out, "--compare", os.path.join(tmp, "no-copy.json"), "--text-language", "und",
                          "--ignore-fields", "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes")
        t.ok("and a link the database holds no local copy of differs from one the tree gives its copy back",
             code == 1 and "localPath" in ctext, ctext)
        again = os.path.join(tmp, "library-again")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", again)
        t.ok("a second run into a fresh folder writes the same bytes", code == 0 and tree_files(out) == tree_files(again), text)
        dry = os.path.join(tmp, "library-dry")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", dry, "--dry-run")
        t.ok("and a dry run writes nothing", code == 0 and not os.path.exists(dry), text)

    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"), trailer=True)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out,
                         "--media-mode", "move")
        xp = (glob.glob(os.path.join(out, "movies", "*", "*", "extras", "*")) or [tmp])[0]
        t.ok("with --media-mode move the trailer moves into its extra",
             code == 0 and os.path.isfile(os.path.join(xp, "original.mp4"))
             and not os.path.exists(os.path.join(media, "trailers", TRAILER)), text)

    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"), trailer=True)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out,
                         "--media-mode", "none")
        t.ok("with --media-mode none it stays a link: an extra holds its own file",
             code == 0 and not glob.glob(os.path.join(out, "movies", "*", "*", "extras"))
             and "--media-mode none leaves its file where it is" in text, text)
        os.unlink(os.path.join(media, "trailers", TRAILER))
        out = os.path.join(tmp, "library-gone")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        t.ok("and so does a trailer whose localPath is not on the share",
             code == 0 and not glob.glob(os.path.join(out, "movies", "*", "*", "extras"))
             and "is not on this share, so it stays a link" in text, text)

    # ---- a series' trailer is the series' extra; an episode has none
    with tempfile.TemporaryDirectory() as tmp:
        media = os.path.join(tmp, "share", "media")
        os.makedirs(os.path.join(media, "trailers"))
        sid, eid = "aaaaaaaa-2222-4333-8444-555555555555", "bbbbbbbb-2222-4333-8444-555555555555"
        for who in ("series", "episode"):
            with open(os.path.join(media, "trailers", f"{who}.mp4"), "wb") as f:
                f.write(f"the {who}'s trailer\n".encode() * 20)

        def trailer_of(who):
            return [{"source": "tmdb", "site": "YouTube", "externalId": who, "url": None, "title": None,
                     "durationSec": None, "localPath": f"/var/lib/katalog/media/trailers/{who}.mp4"}]
        export = os.path.join(tmp, "catalog.json")
        jwrite(export, {"exportedAt": "2026-09-21T17:00:00Z", "deletedItems": [], "items": [
            {"id": sid, "type": "series", "title": "Example Series", "createdAt": "2026-07-01T09:00:00Z",
             "trailers": trailer_of("series")},
            {"id": eid, "type": "episode", "title": "Pilot", "parentId": sid, "seasonNumber": 1, "episodeNumber": 1,
             "createdAt": "2026-07-01T09:00:00Z", "trailers": trailer_of("episode")}]})
        out = os.path.join(tmp, "library")
        env = fake_ffprobe(os.path.join(tmp, "bin"))
        code, text = run_with(env, FROM_CATALOG, "--export", export, "--packages", os.path.join(tmp, "share"),
                              "--media", media, "--out", out)
        sdir = os.path.join(out, "series", sid[:2], sid)
        found = glob.glob(os.path.join(sdir, "extras", "*", "extra.json"))
        x = jload(found[0]) if found else {}
        t.ok("a series' downloaded trailer is the series' extra, of no particular season",
             code == 0 and len(found) == 1 and x.get("kind") == "trailer" and "seasonNumber" not in x, text)
        t.eq("titled Trailer when its link has no title — never by the name of its file — its origin naming only "
             "what the link says",
             (x.get("title"), x.get("origin")), ("Trailer", {"kind": "link", "site": "YouTube", "externalId": "series"}))
        t.ok("an episode's stays a link, because an episode has no extras",
             not os.path.exists(os.path.join(sdir, "episodes", eid, "extras"))
             and "trailer episode.mp4 stays a link: an episode has no extras" in text, text)
        t.eq("a trailer that was probed carries what the probe found, as a source record would",
             (x.get("language"), x.get("runtimeMs"), (x.get("probe") or {}).get("version"),
              [s["type"] for s in x.get("streams") or []], (x.get("essence") or {}).get("maxVideoHeight")),
             ("en", 90000, "ffprobe version 9.9-test", ["video", "audio"], 1080))
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", out)
            t.ok("and the tree passes validate-library-v2.py", code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("and the tree passes validate-library-v2.py", "jsonschema is not importable here")


# ---------------------------------------------------------------- the platform's library, staged and adopted
PF_MOVIE = "a1000000-0000-4000-8000-000000000001"     # an original, a sidecar and a companion beside it, a package
PF_GONE = "b2000000-0000-4000-8000-000000000002"      # a package whose original is gone
PF_SERIES = "c3000000-0000-4000-8000-000000000003"
PF_EPISODE = "d4000000-0000-4000-8000-000000000004"
PF_EXTRA = "e5000000-0000-4000-8000-000000000005"     # the movie's trailer, packaged
PF_PENDING = "f6000000-0000-4000-8000-000000000006"   # an extra never packaged
PF_TAKEN = "a7a00000-0000-4000-8000-000000000007"     # an original and a forced subtitle beside it, no package
PF_PERSON = "99000000-0000-4000-8000-000000000009"
PF_RUN = "2026-10-07a"


def legacy_package(folder, duration_ms, subtitles=(), extra=False):
    """A package folder of the store before the library: manifest.json, the HLS folders, the subtitles,
    trickplay covering the duration, and .complete holding when it finished."""
    files = {"hls/master.m3u8": "#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=4400000\nv0/playlist.m3u8\n",
             "hls/v0/playlist.m3u8": "#EXTM3U\n#EXT-X-ENDLIST\n", "hls/v0/seg-00001.m4s": "video",
             "hls/a0/playlist.m3u8": "#EXTM3U\n#EXT-X-ENDLIST\n", "hls/a0/seg-00001.m4s": "audio"}
    if not extra:
        cues = duration_ms // 10000
        files["trickplay/thumbnails.vtt"] = "WEBVTT\n\n" + "".join(
            f"00:00:{i * 10:02d}.000 --> 00:00:{i * 10 + 10:02d}.000\nsprite-0000.jpg#xywh=0,0,320,180\n\n"
            for i in range(cues))
        files["trickplay/sprite-0000.jpg"] = "sprite"
    for sub in subtitles:
        files[sub["path"]] = "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nline\n"
    files[".complete"] = "2026-09-01T10:00:00+00:00\n"
    for rel, body in files.items():
        os.makedirs(os.path.dirname(os.path.join(folder, rel)), exist_ok=True)
        with open(os.path.join(folder, rel), "w") as f:
            f.write(body)
    manifest = {"version": 2, "durationMs": duration_ms, "packagedAt": "2026-09-01T10:00:00+00:00",
                "packager": "packager example",
                "renditions": {"video": [{"id": "v0", "dir": "hls/v0", "codec": "hev1.1.6.L120.B0", "width": 1920,
                                          "height": 800, "bitrateBps": 4000000, "peakBitrateBps": 4200000,
                                          "hdr": False, "videoRange": "SDR", "frameRate": "24/1", "segments": 1,
                                          "targetDuration": 6, "label": "source", "encoder": "copy"}],
                               "audio": [{"id": "a0", "dir": "hls/a0", "codec": "mp4a.40.2", "language": "eng",
                                          "title": "", "default": True, "channels": 2, "bitrateBps": 192000,
                                          "segments": 1, "visible": True, "group": "audio", "name": "English"}],
                               "audioSurround": []},
                "subtitles": list(subtitles),
                "hls": {"master": "hls/master.m3u8", "segmentSeconds": 6, "audioGroups": ["audio"],
                        "subtitleGroup": None}}
    if not extra:
        manifest["trickplay"] = {"vttPath": "trickplay/thumbnails.vtt", "spritePattern": "trickplay/sprite-%04d.jpg",
                                 "intervalSec": 10, "thumbWidth": 320, "thumbHeight": 180, "gridCols": 10,
                                 "gridRows": 10}
    jwrite(os.path.join(folder, "manifest.json"), manifest)


def store_asset(aid, path, kind, **fields):
    """A playback row of the catalog's export, as the store before the library held it."""
    return {"id": aid, "path": path, "kind": kind, "codec": None, "resolution": None, "bitrateKbps": 4400,
            "sizeBytes": fields.pop("sizeBytes", None), "hash": None, "isPrimary": kind == "primary",
            "audioCodec": "mp4a.40.2", "audioLanguage": "eng", "audioChannels": 2, "audioBitrateKbps": 192,
            "audioTrackCount": 1, "subtitleTrackCount": fields.pop("subtitleTrackCount", 0),
            "durationMs": 20000, **fields}


def store_row(iid, kind, title, **fields):
    """An item row of the catalog's export."""
    return {"id": iid, "type": kind, "title": title, "sortTitle": title.lower(), "year": 2024,
            "description": f"{title}, an example.", "tagline": None, "rating": None, "durationMs": 20000,
            "parentId": None, "seasonNumber": None, "episodeNumber": None, "metadataLocked": False,
            "createdAt": "2026-07-01T09:00:00Z", "createdBy": "scanner", "modifiedAt": "2026-09-30T09:00:00Z",
            "externalIds": [], "genres": [], "tags": [], "people": [], "chapters": [], "segments": [],
            "playbackAssets": [], "subtitleAssets": [], "trailers": [], "artwork": [], **fields}


def store_original(aid, path, size):
    """A primary row as the catalog fills it from the probe of its file: codec, resolution, bitrate and
    duration, and no audio fields."""
    return store_asset(aid, path, "primary", sizeBytes=size, codec="h264", resolution="1920x1080", bitrateKbps=4000,
                       durationMs=90000, audioCodec=None, audioLanguage=None, audioChannels=None, audioBitrateKbps=None,
                       audioTrackCount=None, subtitleTrackCount=None)


def legacy_store(root):
    """A share as the platform holds it before the library: its originals under media/, its packages
    under packages/, an extra taken in under extras/ — and the catalog's export of it, with paths as
    the services see the share. Returns the export's path."""
    asset, row, original = store_asset, store_row, store_original
    media, packages, extras = (os.path.join(root, n) for n in ("media", "packages", "extras"))
    svc = "/var/lib/katalog"
    film, other = "Example Film (2024)/Example Film (2024).mkv", "Other Film (2025)/Other Film (2025).mkv"
    episode = "tv/Example Show/Season 01/Example Show - S01E01.mkv"
    bodies = {film: b"an original of an example film\n" * 500, other: b"an original nothing packaged yet\n" * 300,
              episode: b"an episode\n" * 400}
    for rel, body in (*bodies.items(),
                      ("Example Film (2024)/Example Film (2024).de.srt", b"1\n00:00:01,000 --> 00:00:02,000\nHallo\n"),
                      ("Example Film (2024)/Example Film (2024).nfo", b"<movie/>\n"),
                      ("Other Film (2025)/Other Film (2025).en.forced.srt", b"1\n00:00:01,000 --> 00:00:02,000\nHi\n")):
        os.makedirs(os.path.dirname(os.path.join(media, rel)), exist_ok=True)
        with open(os.path.join(media, rel), "wb") as f:
            f.write(body)
    os.makedirs(os.path.join(extras, "example-film"))
    with open(os.path.join(extras, "example-film", "trailer.mov"), "wb") as f:
        f.write(b"a trailer\n" * 300)
    with open(os.path.join(extras, "example-film", "making-of.mov"), "wb") as f:
        f.write(b"a making-of\n" * 300)
    movie_subs = [{"id": "sub0", "path": "subs/0.vtt", "language": "eng", "title": "", "default": False,
                   "forced": False, "format": "webvtt", "visible": True},
                  {"id": "sub1", "path": "subs/1.vtt", "language": "ger", "title": "Deutsch", "default": False,
                   "forced": False, "format": "webvtt", "visible": True, "external": True}]
    legacy_package(os.path.join(packages, "movies", PF_MOVIE[:2], PF_MOVIE), 20000, movie_subs)
    legacy_package(os.path.join(packages, "movies", PF_GONE[:2], PF_GONE), 20000)
    legacy_package(os.path.join(packages, "shows", PF_EPISODE[:2], PF_EPISODE), 20000)
    legacy_package(os.path.join(packages, "extras", PF_EXTRA[:2], PF_EXTRA), 20000, extra=True)
    png = (b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR" + (2).to_bytes(4, "big") +
           (3).to_bytes(4, "big") + b"\x08\x06\x00\x00\x00" + b"\x00" * 4)
    pm, pg, pe = (f"{svc}/packages/{cat}/{i[:2]}/{i}" for cat, i in (("movies", PF_MOVIE), ("movies", PF_GONE),
                                                                      ("shows", PF_EPISODE)))
    items = [
        row(PF_MOVIE, "movie", "Example Film", externalIds=[{"source": "tmdb", "externalId": "1234"}],
            people=[{"personId": PF_PERSON, "name": "A Director", "role": "director"}],
            chapters=[{"startMs": 0, "endMs": 10000, "title": "One", "ordinal": 1},
                      {"startMs": 10000, "endMs": 20000, "title": "Two", "ordinal": 2}],
            segments=[{"kind": "credits", "startMs": 18000, "endMs": 20000, "source": "blackframe", "confidence": 0.8,
                       "label": None}],
            playbackAssets=[original("pa1", f"{svc}/media/{film}", len(bodies[film])),
                            asset("pa2", f"{pm}/manifest.json", "packaged", subtitleTrackCount=2)],
            # sa1 a default a person chose, which the database keeps: behaviour, which no record holds
            subtitleAssets=[{"id": "sa1", "path": f"{pm}/subs/0.vtt", "format": "webvtt", "language": "eng",
                             "label": "", "isDefault": True},
                            {"id": "sa2", "path": f"{svc}/media/Example Film (2024)/Example Film (2024).de.srt",
                             "format": "srt", "language": "de", "label": "German", "isDefault": False}],
            # a backdrop that is the poster's bytes, as the catalog makes an episode's
            artwork=[{"kind": kind, "contentType": "image/png", "fetchedAt": "2026-07-01T09:05:00Z",
                      "base64": base64.b64encode(png).decode()} for kind in ("poster", "backdrop")]),
        row(PF_GONE, "movie", "Gone Film",
            playbackAssets=[asset("pb1", f"{svc}/media/Gone Film (2023).mkv", "primary", sizeBytes=777),
                            asset("pb2", f"{pg}/manifest.json", "packaged")]),
        row(PF_SERIES, "series", "Example Show", durationMs=None),
        row(PF_EPISODE, "episode", "Pilot", parentId=PF_SERIES, seasonNumber=1, episodeNumber=1,
            playbackAssets=[original("pd1", f"{svc}/media/{episode}", len(bodies[episode])),
                            asset("pd2", f"{pe}/manifest.json", "packaged")]),
        # nothing packaged it yet: it is taken in, its version the original alone
        row(PF_TAKEN, "movie", "Other Film",
            playbackAssets=[original("pt1", f"{svc}/media/{other}", len(bodies[other]))],
            subtitleAssets=[{"id": "st1", "path": f"{svc}/media/Other Film (2025)/Other Film (2025).en.forced.srt",
                             "format": "srt", "language": "en", "label": "English", "isDefault": False}])]
    extras_rows = [
        {"id": PF_EXTRA, "itemId": PF_MOVIE, "kind": "trailer", "title": "Trailer", "localizedTitles": {"de": "Vorschau"},
         "language": None, "seasonNumber": None, "origin": None,
         "sourcePath": f"{svc}/extras/example-film/trailer.mov", "sourceSize": 3000, "sourceQh1": None,
         "recordPath": None, "registeredBy": "api", "sortOrder": 1, "hidden": False, "label": "The Trailer",
         "state": "ready", "packageId": None, "packagePath": f"{svc}/packages/extras/{PF_EXTRA[:2]}/{PF_EXTRA}",
         "packagedAt": "2026-09-02T10:00:00Z", "recordedAt": None, "durationMs": 20000,
         "createdAt": "2026-09-02T09:00:00Z", "createdBy": "api", "modifiedAt": "2026-09-02T10:00:00Z"},
        {"id": PF_PENDING, "itemId": PF_MOVIE, "kind": "making-of", "title": "Making of", "localizedTitles": {},
         "language": None, "seasonNumber": None, "origin": None,
         "sourcePath": f"{svc}/extras/example-film/making-of.mov", "sourceSize": 3600, "sourceQh1": None,
         "recordPath": None, "registeredBy": "api", "sortOrder": None, "hidden": False, "label": None,
         "state": "failed", "packageId": None, "packagePath": None, "packagedAt": None, "recordedAt": None,
         "durationMs": None, "createdAt": "2026-09-03T09:00:00Z", "createdBy": "api",
         "modifiedAt": "2026-09-03T09:00:00Z"}]
    export = os.path.join(os.path.dirname(root), "catalog.json")
    jwrite(export, {"exportedAt": "2026-10-01T12:00:00Z", "shard": None, "items": items, "deletedItems": [],
                    "people": [{"id": PF_PERSON, "name": "A Director", "modifiedAt": "2026-09-30T09:00:00Z"}],
                    "extras": extras_rows, "versions": None, "sources": None})
    return export


def services_to(root, export):
    """The export with the services' paths as this share's: the adopt and a fresh export see the share where
    the services do, and so does this test, at root."""
    text_ = open(export, encoding="utf-8").read().replace("/var/lib/katalog", root)
    with open(export, "w", encoding="utf-8") as f:
        f.write(text_)


def listing_of(folders):
    """The guard a unit records of its package folders, computed as its plan documents it: sha256 over
    '<size> <path>' lines, the folders in order, each one's files by path."""
    h = hashlib.sha256()
    for folder in folders:
        rels = sorted(os.path.relpath(os.path.join(b, f), folder) for b, _, fs in os.walk(folder) for f in fs)
        for rel in rels:
            h.update(f"{os.path.getsize(os.path.join(folder, rel))} {os.path.join(folder, rel)}\n".encode())
    return "sha256:" + h.hexdigest()


def adopt(root, run, export, fresh):
    """katalog-manager's adopt, by hand, as the unit plans say: per unit — series before episodes — the
    guards checked, then every move in its order, then the database changes the db block names, written
    into fresh as an export taken afterwards shows them: the packaged row as packaging-complete writes it
    from package.json, the subtitle rows' paths — each keeps its default, a person's choice the database
    keeps and no record holds — an original gone before the library was recorded a retired one, with
    its original-deleted event, and every episode a source covers after its holder linked to the holder
    (coveredBy). The staged people last."""
    rundir = os.path.join(root, ".work", "migration", run)
    units = sorted((jload(p) for p in glob.glob(os.path.join(rundir, "units", "*.json"))),
                   key=lambda u: ({"series": 0, "movie": 1, "episode": 2}[u["type"]], u["itemId"]))
    e = jload(export)
    rows = {r["id"]: r for r in e["items"]}
    stale = []
    for u in units:
        g = u["guards"]
        packages = [m["from"] for m in u["moves"] if m["kind"] == "package"]
        mp = next((os.path.join(os.path.dirname(m["from"]), "manifest.json") for m in u["moves"] if m["kind"] == "package"
                   and os.path.dirname(m["from"]).find(u["itemId"]) >= 0), None)
        if (g["listingSha256"] or None) != (listing_of(packages) if packages else None) or \
                (g["manifestSha256"] and g["manifestSha256"] != "sha256:" + digest(mp)):
            stale.append(u["itemId"])
            continue
        for m in u["moves"]:
            os.makedirs(os.path.dirname(m["to"]), exist_ok=True)
            # a link leaves the original where the old library plays it: a second name for the same file
            (os.link if m["kind"] == "link" else os.rename)(m["from"], m["to"])
        row, db = rows[u["itemId"]], u["db"]
        assets = {a["id"]: a for a in row["playbackAssets"]}
        keep = set()
        for a in db["assets"]:
            asset = assets[a["id"]]
            keep.add(a["id"])
            asset["path"] = a["path"]
            if a.get("versionId"):
                pkg = jload(a["path"])
                ren = pkg["renditions"]
                v0 = ren["video"][0]
                aud = next((x for x in ren["audio"] if x.get("default")), ren["audio"][0] if ren["audio"] else {})
                asset.update(codec=v0["codec"], resolution=f"{v0['width']}x{v0['height']}",
                             bitrateKbps=pkg["peakBandwidthBps"] // 1000, sizeBytes=pkg["sizeBytes"],
                             audioCodec=aud.get("codec"), audioLanguage=aud.get("language"),
                             audioChannels=aud.get("channels"),
                             audioBitrateKbps=aud["bitrateBps"] // 1000 if aud.get("bitrateBps") else None,
                             audioTrackCount=len(ren["audio"]), subtitleTrackCount=len(pkg["subtitles"]),
                             durationMs=pkg["durationMs"])
            elif a["path"].startswith(os.path.join(u["itemDir"], "sources", "")):
                asset.update(kind="original", isPrimary=False)
            elif a.get("probed"):
                asset.update(a["probed"])   # what the record probed of the original, in the row's own fields
        row["playbackAssets"] = [a for a in row["playbackAssets"] if a["kind"] != "packaged" or a["id"] in keep]
        subs = {x["id"]: x for x in row["subtitleAssets"]}
        for x in db["subtitles"]:
            subs[x["id"]]["path"] = x["path"]
        for src in db["sources"]:
            for covered in src["covers"][1:]:
                rows[covered]["coveredBy"] = u["itemId"]
            if src["arrivalPath"] is None and src["recordDir"]:
                write_event(u["itemDir"], {"schema": "zaentrum.library.event/2",
                                           "eventId": str(uuid.uuid5(uuid.NAMESPACE_URL, src["sourceId"])),
                                           "at": "2026-11-20T10:00:00Z", "by": "katalog-manager (migration)",
                                           "kind": "original-deleted", "versionId": db["versions"][0]["versionId"],
                                           "sourceId": src["sourceId"],
                                           "reason": "gone before the library was recorded", "accepted": []})
    for p in glob.glob(os.path.join(rundir, "staged-people", "*")):
        pid = os.path.basename(p)
        target = os.path.join(root, "people", pid[:2], pid)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        os.rename(p, target)
    jwrite(fresh, e)
    return units, stale


def test_platform(t):
    """--platform stages the library from the store before it, every record under .work/migration/<run>/
    and a plan per item that moves every original into its version folder, under the name the library
    gives it — a title nothing packaged yet taken in, its version the original alone — and the adopt the
    plans describe leaves a library that validates, passes the media check, names no file as it arrived,
    and rebuilds to the database the adopt left, the arrivals aside."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "katalog")
        export = legacy_store(root)
        services_to(root, export)
        env = fake_ffprobe(os.path.join(tmp, "bin"))
        before = tree_files(root)
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                              "--dry-run")
        rundir = os.path.join(root, ".work", "migration", PF_RUN)
        report = jload(os.path.join(rundir, "report.json")) if os.path.isfile(os.path.join(rundir, "report.json")) else {}
        t.ok("a dry run writes report.json and nothing else",
             code == 0 and sorted(os.listdir(rundir)) == ["report.json"]
             and {k: v for k, v in tree_files(root).items() if not k.startswith(".work")} == before, text)
        t.eq("it says what is ready and what is not, by class, and how many titles are taken in without a package",
             (report.get("dryRun"), report.get("counts", {}).get("staged"), report.get("counts", {}).get("takenIn"),
              report.get("problems")),
             (True, 5, 1, {"extra not packaged": 1, "missing original": 1}))
        t.ok("and what deleting every original would cost, from the probes", report.get("loss", {}).get("measured") == 2
             and report["loss"]["unmeasured"] == 1, report.get("loss"))

        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN)
        t.ok("--platform stages every item", code == 0 and len(glob.glob(os.path.join(rundir, "units", "*.json"))) == 5,
             text)
        t.ok("and touches nothing outside the run's folder",
             {k: v for k, v in tree_files(root).items() if not k.startswith(".work")} == before)
        staged = {k: v for k, v in tree_files(os.path.join(rundir, "staged")).items()}
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN)
        t.ok("a second run stages the same records", code == 0 and tree_files(os.path.join(rundir, "staged")) == staged,
             text)
        unit = jload(os.path.join(rundir, "units", PF_MOVIE + ".json"))
        movie_dir = os.path.join(root, "movies", PF_MOVIE[:2], PF_MOVIE)
        vid = unit["db"]["versions"][0]["versionId"]
        vdir = os.path.join(movie_dir, "versions", vid)
        staged_rel = os.path.relpath(unit["stagedDir"], root)
        legacy = os.path.join(".work", "migration", PF_RUN, "legacy")
        pkg_rel = os.path.join("packages", "movies", PF_MOVIE[:2], PF_MOVIE)
        xpkg_rel = os.path.join("packages", "extras", PF_EXTRA[:2], PF_EXTRA)
        t.eq("a unit plan moves the package folders into the staged records, publishes the item, moves the original "
             "into its version folder under the name the library gives it, the subtitle file beside it and the "
             "extras' originals to the arrivals and what is left of the old package folders aside, in that order",
             [(m["kind"], os.path.relpath(m["from"], root), os.path.relpath(m["to"], root)) for m in unit["moves"]],
             [("package", os.path.join(pkg_rel, d), os.path.join(staged_rel, "versions", vid, d))
              for d in ("hls", "subs", "trickplay")]
             + [("package", os.path.join(xpkg_rel, "hls"), os.path.join(staged_rel, "extras", PF_EXTRA, "hls")),
                ("publish", staged_rel, os.path.relpath(movie_dir, root)),
                ("original", "media/Example Film (2024)/Example Film (2024).mkv",
                 os.path.relpath(os.path.join(vdir, "original.mkv"), root)),
                ("sidecar", "media/Example Film (2024)/Example Film (2024).de.srt",
                 ".work/incoming/Example Film (2024)/Example Film (2024).de.srt"),
                ("original", "extras/example-film/trailer.mov", ".work/extras/example-film/trailer.mov"),
                ("original", "extras/example-film/making-of.mov", ".work/extras/example-film/making-of.mov"),
                ("legacy", pkg_rel, os.path.join(legacy, "movies", PF_MOVIE[:2], PF_MOVIE)),
                ("legacy", xpkg_rel, os.path.join(legacy, "extras", PF_EXTRA[:2], PF_EXTRA))])
        sid = unit["db"]["sources"][0]["sourceId"]
        source = unit["db"]["sources"][0]
        t.eq("the database changes it names: the source by the library's name and at its version folder, and its "
             "sidecar's rendition, the version verified in full, the rows' new paths, the extras",
             ((source["filename"], source["arrivalPath"], source["libraryPath"], source["sidecars"]),
              (unit["db"]["versions"][0]["verifiedLevel"], unit["db"]["versions"][0]["takenIn"]),
              sorted((a["id"], a["path"]) for a in unit["db"]["assets"]), sorted(x["id"] for x in unit["db"]["subtitles"]),
              sorted((x["id"], x["dir"] is not None) for x in unit["db"]["extras"])),
             (("original.mkv", os.path.join(vdir, "original.mkv"), None,
               [{"subtitleAssetId": "sa2", "rendition": "sub1", "path": "subs/1.vtt"}]),
              ("full", False), [("pa1", os.path.join(vdir, "original.mkv")), ("pa2", os.path.join(vdir, "package.json"))],
              ["sa1", "sa2"], [(PF_EXTRA, True), (PF_PENDING, False)]))
        staged_images = jload(os.path.join(unit["stagedDir"], "metadata.json"))["images"]
        t.ok("the backdrop that is the poster's bytes is staged as both, sharing one file",
             [i["kind"] for i in staged_images] == ["backdrop", "poster"] and len({i["file"] for i in staged_images}) == 1
             and os.listdir(os.path.join(unit["stagedDir"], "metadata")) == [staged_images[0]["file"]], staged_images)
        staged_version = os.path.join(unit["stagedDir"], "versions", vid)
        package = jload(os.path.join(staged_version, "package.json"))
        t.eq("the version names the original it keeps beside its package, which is derived, and the staged folder "
             "holds the records over the package but neither the package nor the original",
             (jload(os.path.join(staged_version, "version.json"))["originalFiles"], package["role"],
              sorted(os.listdir(staged_version))),
             (["original.mkv"], "derived", [".complete", "checksums.sha256", "package.json", "version.json"]))
        t.eq("the subtitle made from the sidecar names the copy the source folder keeps, under the name the library "
             "gives it — and the .nfo beside the original is neither copied nor moved",
             ([s.get("fromSidecar") for s in package["subtitles"]],
              sorted(os.listdir(os.path.join(unit["stagedDir"], "sources", sid)))),
             ([None, f"sources/{sid}/subtitle-1.de.srt"],
              ["checksums.sha256", "ffprobe.json", "source.json", "subtitle-1.de.srt"]))
        gone = jload(os.path.join(rundir, "units", PF_GONE + ".json"))
        gone_source = jload(glob.glob(os.path.join(gone["stagedDir"], "sources", "*", "source.json"))[0])
        t.ok("a package whose original is gone gets a source record without fixity, which says why, and a version "
             "that keeps no original, its package canonical",
             "fixity" not in gone_source["file"] and gone_source["file"]["sizeBytes"] == 777
             and "gone before the library was recorded" in gone_source["probe"]["note"]
             and gone["db"]["sources"][0]["arrivalPath"] is None
             and jload(glob.glob(os.path.join(gone["stagedDir"], "versions", "*", "version.json"))[0])["originalFiles"] == []
             and jload(glob.glob(os.path.join(gone["stagedDir"], "versions", "*", "package.json"))[0])["role"] == "canonical",
             gone_source)
        t.ok("every id is the one the item and a stable name make, and the extra's is its row's",
             os.path.isdir(os.path.join(unit["stagedDir"], "extras", PF_EXTRA))
             and unit["db"]["versions"][0]["versionId"] == load_tool(RECORDS).did(
                 PF_MOVIE, "version", os.path.join("movies", PF_MOVIE[:2], PF_MOVIE)))

        # a title nothing packaged yet is taken in: its version is the original alone
        taken = jload(os.path.join(rundir, "units", PF_TAKEN + ".json"))
        taken_dir = os.path.join(root, "movies", PF_TAKEN[:2], PF_TAKEN)
        tvid = taken["db"]["versions"][0]["versionId"]
        tsid = taken["db"]["sources"][0]["sourceId"]
        t.eq("a title nothing packaged yet is staged with its source and a version holding version.json alone, which "
             "names the original the adopt renames in, and nothing guards a package it has not got",
             (sorted(os.listdir(os.path.join(taken["stagedDir"], "versions", tvid))),
              jload(os.path.join(taken["stagedDir"], "versions", tvid, "version.json"))["originalFiles"],
              sorted(os.listdir(os.path.join(taken["stagedDir"], "sources", tsid))),
              [(m["kind"], os.path.relpath(m["to"], root)) for m in taken["moves"]], taken["guards"]),
             (["version.json"], ["original.mkv"],
              ["checksums.sha256", "ffprobe.json", "source.json", "subtitle-1.en.forced.srt"],
              [("publish", os.path.relpath(taken_dir, root)),
               ("original", os.path.relpath(os.path.join(taken_dir, "versions", tvid, "original.mkv"), root)),
               ("sidecar", ".work/incoming/Other Film (2025)/Other Film (2025).en.forced.srt")],
              {"manifestSha256": None, "completeMtime": None, "listingSha256": None}))
        t.eq("and the database records the version taken in, with no package",
             (taken["db"]["versions"], taken["db"]["sources"][0]["recordDir"], taken["db"]["assets"]),
             ([{"versionId": tvid, "packageId": None, "dir": os.path.join(taken_dir, "versions", tvid), "completedAt": None,
                "sourceIds": [tsid], "verifiedAt": None, "verifiedLevel": None, "takenIn": True}],
              os.path.join(taken_dir, "sources", tsid),
              [{"id": "pt1", "path": os.path.join(taken_dir, "versions", tvid, "original.mkv"), "sourceId": tsid,
                "probed": {"codec": "h264", "resolution": "1920x1080", "bitrateKbps": 4000, "durationMs": 90000}}]))

        fresh = os.path.join(tmp, "after.json")
        units, stale = adopt(root, PF_RUN, export, fresh)
        t.ok("the guards hold: nothing changed since the plans were made", stale == [] and len(units) == 5, stale)
        t.ok("the share holds the library now, every original in its version folder, the subtitle files and the "
             "extras' originals among the arrivals, and what is no part of the record where it was",
             os.path.isfile(os.path.join(movie_dir, "item.json")) and os.path.isfile(os.path.join(vdir, "original.mkv"))
             and os.path.isfile(os.path.join(taken_dir, "versions", tvid, "original.mkv"))
             and os.path.isfile(os.path.join(root, ".work", "incoming", "Example Film (2024)", "Example Film (2024).de.srt"))
             and os.path.isfile(os.path.join(root, ".work", "extras", "example-film", "trailer.mov"))
             and not glob.glob(os.path.join(root, ".work", "incoming", "**", "*.mkv"), recursive=True)
             and not glob.glob(os.path.join(root, "media", "**", "*.mkv"), recursive=True)
             and os.path.isfile(os.path.join(root, "media", "Example Film (2024)", "Example Film (2024).nfo"))
             and not glob.glob(os.path.join(root, "packages", "*", "*", "*", "hls")))
        library = {rel: data for rel, data in tree_files(root).items() if rel.split(os.sep)[0] in ("movies", "series", "people")}
        arrived = (b"Example Film (2024)", b"Other Film (2025)", b"Example Show - S01E01", b"trailer.mov", b"making-of.mov")
        t.eq("and nothing in the library names a file as it arrived, every name in it of letters, digits, dots and "
             "dashes",
             (sorted(rel for rel, data in library.items() if any(a in data for a in arrived)),
              sorted(rel for rel in library if not all(re.fullmatch(r"[A-Za-z0-9.-]+", p) for p in rel.split(os.sep)))),
             ([], []))
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", root)
            t.ok("validate-library-v2.py --check-checksums finds the adopted library valid, .work/ beside it",
                 code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("validate-library-v2.py finds the adopted library valid", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--checksums", root)
        t.ok("and the media check", code == 0 and mtext.strip().endswith("OK"), mtext)
        after = {x["id"]: x for r in jload(fresh)["items"] for x in r["subtitleAssets"]}
        t.ok("the adopt keeps the subtitle default a person chose, of a row it carries into the version folder",
             after["sa1"]["isDefault"] is True
             and after["sa1"]["path"] == os.path.join(vdir, "subs", "0.vtt"), after["sa1"])
        rebuilt, _ = rows_of(root, "--text-language", "und")
        t.eq("which the rebuild cannot know: the subtitle row it writes has no default",
             [x["isDefault"] for x in rebuilt[PF_MOVIE]["subtitleAssets"]], [False])
        t.eq("and it plays each original from its version folder, the one taken in with no package",
             [sorted((a["kind"], os.path.relpath(a["path"], root)) for a in rebuilt[i]["playbackAssets"])
              for i in (PF_MOVIE, PF_TAKEN)],
             [[("packaged", os.path.relpath(os.path.join(vdir, "package.json"), root)),
               ("primary", os.path.relpath(os.path.join(vdir, "original.mkv"), root))],
              [("primary", os.path.relpath(os.path.join(taken_dir, "versions", tvid, "original.mkv"), root))]])
        code, ctext = run(REBUILD, root, "--compare", fresh, "--arrivals-root", os.path.join(root, ".work"),
                          "--ignore-fields", "id,path,hash", "--text-language", "und")
        t.ok("and the rebuild agrees with the database the adopt left — the originals in their version folders "
             "compared, the arrivals aside and the chosen default not compared",
             code == 0 and "the tree and the database agree" in ctext, ctext)

        # a catalog too large for one export is compared shard by shard
        e = jload(fresh)
        shard = PF_MOVIE[:2]
        mine = [r for r in e["items"] if r["id"][:2] == shard and r["type"] == "movie"]
        credited = {c["personId"] for r in mine for c in r.get("people") or []}
        part = dict(e, shard=shard, items=mine, people=[p for p in e.get("people") or [] if p["id"] in credited],
                    extras=[x for x in e.get("extras") or [] if x.get("itemId") in {r["id"] for r in mine}])
        jwrite(os.path.join(tmp, "after-shard.json"), part)
        code, ctext = run(REBUILD, root, "--shard", shard, "--compare", os.path.join(tmp, "after-shard.json"),
                          "--arrivals-root", os.path.join(root, ".work"), "--ignore-fields", "id,path,hash",
                          "--text-language", "und")
        t.ok("--shard reads one shard of the tree and the people its items credit, and agrees with an export of it",
             code == 0 and "rebuilt: {'movie': 1}, people: 1," in ctext and "the tree and the database agree" in ctext, ctext)

        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", fresh, "--root", root, "--run", PF_RUN + "b")
        report = jload(os.path.join(root, ".work", "migration", PF_RUN + "b", "report.json"))
        t.ok("a run after the adopt stages nothing: every item is recorded",
             code == 0 and report["counts"]["staged"] == 0 and report["counts"]["recorded"] == 5, report["counts"])


def test_platform_beside_the_old(t):
    """--originals link --checksums pending stages the library beside the one before it: each original
    stays where the old library plays it and its version folder gets a second name for the same file,
    the subtitle files beside it stay too, and a package is staged without one of its files read — its
    record counts them, says its checksums are pending, and the version is planned as not verified. The
    adopt leaves a library that validates with what it shares named, and library-v2-fill-checksums.py
    closes every chain afterwards, once, journaled, and never over a folder that changed."""
    FILL = os.path.join(TOOLS, "library-v2-fill-checksums.py")
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "katalog")
        export = legacy_store(root)
        services_to(root, export)
        env = fake_ffprobe(os.path.join(tmp, "bin"))
        film = os.path.join(root, "media", "Example Film (2024)", "Example Film (2024).mkv")
        other = os.path.join(root, "media", "Other Film (2025)", "Other Film (2025).mkv")
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                              "--originals", "link", "--checksums", "pending")
        rundir = os.path.join(root, ".work", "migration", PF_RUN)
        report = jload(os.path.join(rundir, "report.json")) if code == 0 else {}
        t.eq("the report counts the packages staged with their checksums pending and the originals it links",
             (code, report.get("counts", {}).get("staged"), report.get("counts", {}).get("pending"),
              report.get("counts", {}).get("linked")), (0, 5, 3, 3))
        unit = jload(os.path.join(rundir, "units", PF_MOVIE + ".json"))
        movie_dir = os.path.join(root, "movies", PF_MOVIE[:2], PF_MOVIE)
        vid = unit["db"]["versions"][0]["versionId"]
        sid = unit["db"]["sources"][0]["sourceId"]
        vdir = os.path.join(movie_dir, "versions", vid)
        arrived_srt = ".work/incoming/Example Film (2024)/Example Film (2024).de.srt"
        t.eq("a unit plans a link in place of the original's move and of the subtitle file's beside it, to where "
             "a move takes them",
             [(m["kind"], os.path.relpath(m["from"], root), os.path.relpath(m["to"], root)) for m in unit["moves"]
              if m["kind"] in ("link", "original", "sidecar") and "extras" not in m["from"]],
             [("link", "media/Example Film (2024)/Example Film (2024).mkv",
               os.path.relpath(os.path.join(vdir, "original.mkv"), root)),
              ("link", "media/Example Film (2024)/Example Film (2024).de.srt", arrived_srt)])
        t.eq("the rows it names are a move's — the original at its version folder, the subtitle file among the "
             "arrivals — and the version is not verified",
             (sorted((a["id"], a["path"]) for a in unit["db"]["assets"]),
              sorted((x["id"], x["path"]) for x in unit["db"]["subtitles"]),
              (unit["db"]["versions"][0]["verifiedAt"], unit["db"]["versions"][0]["verifiedLevel"])),
             ([("pa1", os.path.join(vdir, "original.mkv")), ("pa2", os.path.join(vdir, "package.json"))],
              [("sa1", os.path.join(vdir, "subs", "0.vtt")), ("sa2", os.path.join(root, arrived_srt))],
              (None, None)))
        staged_version = os.path.join(unit["stagedDir"], "versions", vid)
        package = jload(os.path.join(staged_version, "package.json"))
        t.eq("a package staged pending has no checksums file: its record counts its files and their bytes, names "
             "no hash, and .complete names that record",
             (sorted(os.listdir(staged_version)), sorted(package["checksums"]), package["checksums"]["pending"],
              open(os.path.join(staged_version, ".complete")).read().strip()),
             ([".complete", "package.json", "version.json"], ["algorithm", "bytes", "file", "files", "pending"], True,
              "sha256:" + digest(os.path.join(staged_version, "package.json"))))
        taken = jload(os.path.join(rundir, "units", PF_TAKEN + ".json"))
        taken_dir = os.path.join(root, "movies", PF_TAKEN[:2], PF_TAKEN)
        tvid = taken["db"]["versions"][0]["versionId"]
        t.eq("a title nothing packaged yet is linked in as well",
             [(m["kind"], os.path.relpath(m["to"], root)) for m in taken["moves"]],
             [("publish", os.path.relpath(taken_dir, root)),
              ("link", os.path.relpath(os.path.join(taken_dir, "versions", tvid, "original.mkv"), root)),
              ("link", ".work/incoming/Other Film (2025)/Other Film (2025).en.forced.srt")])

        old_world = {rel: data for rel, data in tree_files(root).items() if rel.split(os.sep)[0] == "media"}
        fresh = os.path.join(tmp, "after.json")
        units, stale = adopt(root, PF_RUN, export, fresh)
        t.ok("the guards hold", stale == [] and len(units) == 5, stale)
        t.ok("the old library holds every file it held, and each original is one file under two names",
             {rel: data for rel, data in tree_files(root).items() if rel.split(os.sep)[0] == "media"} == old_world
             and os.path.samefile(film, os.path.join(vdir, "original.mkv"))
             and os.path.samefile(other, os.path.join(taken_dir, "versions", tvid, "original.mkv"))
             and os.stat(film).st_nlink == 2
             and os.path.samefile(os.path.join(root, arrived_srt), os.path.join(os.path.dirname(film),
                                                                                "Example Film (2024).de.srt")))
        library = {rel: data for rel, data in tree_files(root).items() if rel.split(os.sep)[0] in ("movies", "series")}
        t.eq("nothing in the new one names a file as it arrived", sorted(
            rel for rel, data in library.items() if any(a in data for a in (b"Example Film (2024)", b"Other Film (2025)",
                                                                             b"Example Show - S01E01"))), [])
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-media", "--shared-originals", root)
            t.ok("validate-library-v2.py --check-media --shared-originals finds it valid, and says what is pending "
                 "and what is shared", code == 0 and vtext.strip().endswith("OK")
                 and "3 package(s) with their checksums pending" in vtext and "3 original(s) shared" in vtext, vtext)
            code, vtext = run(VALIDATOR, "--check-media", root)
            t.ok("without --shared-originals a linked original is a problem, as in any library",
                 code != 0 and "hard links shared with another path" in vtext, vtext)
            code, vtext = run(VALIDATOR, "--check-media", "--shared-originals", "--no-pending", root)
            t.ok("and with --no-pending a pending package is", code != 0 and "checksums are pending" in vtext, vtext)
        else:
            t.skip("validate-library-v2.py finds the library beside the old one valid", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--shared-originals", root)
        t.ok("the media check agrees, with the same two notes", code == 0 and mtext.strip().endswith("OK")
             and "3 package(s) with their checksums pending" in mtext and "3 original(s) shared" in mtext, mtext)
        code, mtext = run(MEDIA_CHECK, root)
        t.ok("and without --shared-originals it does not", code != 0 and "hard links shared" in mtext, mtext)
        # shard by shard, as a verify of a large library runs them side by side: together the shards
        # count what the whole tree counts, and a shard of nothing is no problem
        def counts_of(text):
            line = next((l for l in text.splitlines() if l.startswith("checked: ")), "checked: {}")
            return ast.literal_eval(line[len("checked: "):])
        shards = sorted({s for c in ("movies", "series", "people") if os.path.isdir(os.path.join(root, c))
                         for s in os.listdir(os.path.join(root, c))})
        whole = counts_of(run(MEDIA_CHECK, "--shared-originals", root)[1])
        summed, all_ok = collections.Counter(), True
        for s in shards:
            code, stext = run(MEDIA_CHECK, "--shared-originals", "--shard", s, root)
            all_ok = all_ok and code == 0 and stext.strip().endswith("OK")
            summed.update(counts_of(stext))
        t.ok(f"the media check shard by shard ({len(shards)} shards) finds each OK, and their counts are the "
             "whole tree's", all_ok and {k: v for k, v in summed.items() if v} == {k: v for k, v in whole.items() if v}
             and whole["items"] > 0,
             (dict(summed), whole))
        code, stext = run(MEDIA_CHECK, "--shared-originals", "--shard", "ff", root)
        t.ok("a shard that holds nothing is checked and OK, not 'no item folders'",
             code == 0 and stext.strip().endswith("OK") and "no item folders" not in stext, stext)
        code, stext = run(MEDIA_CHECK, "--shard", "xyz", root)
        t.ok("a shard is two hex characters", code != 0 and "a shard is two hex characters" in stext, stext)
        code, stext = run(MEDIA_CHECK, "--shard", PF_TAKEN[:2], root)
        t.ok("a shard's linked original is a problem without --shared-originals, as in the whole tree",
             code != 0 and "hard links shared" in stext, stext)
        if have_jsonschema():
            vwhole = counts_of(run(VALIDATOR, "--shared-originals", root)[1])
            vsummed, vall_ok = collections.Counter(), True
            for s in shards:
                code, stext = run(VALIDATOR, "--shared-originals", "--shard", s, root)
                vall_ok = vall_ok and code == 0 and stext.strip().endswith("OK")
                vsummed.update(counts_of(stext))
            t.ok("the validator shard by shard finds each OK, and their counts are the whole tree's",
                 vall_ok and {k: v for k, v in vsummed.items() if v} == {k: v for k, v in vwhole.items() if v},
                 (dict(vsummed), vwhole))
            os.makedirs(os.path.join(root, "stray"))
            code, stext = run(VALIDATOR, "--shard", "ff", root)
            code0, stext0 = run(VALIDATOR, "--shard", "00", root)
            os.rmdir(os.path.join(root, "stray"))
            t.ok("the root's own entries are checked with the shard 00 alone",
                 "stray" not in stext and code0 != 0 and "stray" in stext0, (stext, stext0))
        else:
            t.skip("the validator shard by shard", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--shared-originals", "--no-pending", root)
        t.ok("nor with --no-pending", code != 0 and "checksums are pending" in mtext, mtext)
        code, ctext = run(REBUILD, root, "--compare", fresh, "--arrivals-root", os.path.join(root, ".work"),
                          "--ignore-fields", "id,path,hash", "--text-language", "und")
        t.ok("the rebuild agrees with the database the adopt left", code == 0
             and "the tree and the database agree" in ctext, ctext)
        # a subtitle row the database lacks: every such difference is written, as the summary shows five
        no_sub = json.loads(json.dumps(jload(fresh)))
        holder = next((r for r in no_sub["items"] if r.get("subtitleAssets")), None)
        if holder:
            dropped = holder["subtitleAssets"].pop(0)
            jwrite(os.path.join(tmp, "after-no-sub.json"), no_sub)
            diffs = os.path.join(tmp, "differences.jsonl")
            code, ctext = run(REBUILD, root, "--compare", os.path.join(tmp, "after-no-sub.json"),
                              "--arrivals-root", os.path.join(root, ".work"), "--ignore-fields", "id,path,hash",
                              "--text-language", "und", "--differences", diffs)
            got = [json.loads(l) for l in open(diffs, encoding="utf-8")] if os.path.isfile(diffs) else []
            t.ok("--differences writes every field difference a line: a subtitle the database lacks is only on "
                 "storage, with the row storage holds",
                 code != 0 and len(got) == 1 and got[0]["field"] == "subtitleAssets" and got[0]["id"] == holder["id"]
                 and got[0]["only"] == "storage" and got[0]["database"] is None
                 and os.path.basename(got[0]["storage"]["path"]) == os.path.basename(dropped["path"])
                 and got[0]["storage"]["language"] == dropped.get("language"), (ctext, got))
            code, ctext = run(REBUILD, root, "--compare", fresh, "--arrivals-root", os.path.join(root, ".work"),
                              "--ignore-fields", "id,path,hash", "--text-language", "und", "--differences", diffs)
            t.ok("and where the two agree it is written empty", code == 0 and os.path.getsize(diffs) == 0, ctext)
        else:
            t.skip("--differences", "the fixture's adopted rows hold no subtitle")
        extra_row = json.loads(json.dumps(jload(fresh)))
        extra_row["items"].append({"id": "0a0a0a0a-0000-4000-8000-000000000001", "type": "track",
                                   "title": "A track the library does not hold", "playbackAssets": [],
                                   "subtitleAssets": [], "artwork": [], "credits": []})
        with_track = os.path.join(tmp, "after-with-track.json")
        jwrite(with_track, extra_row)
        code, ctext = run(REBUILD, root, "--compare", with_track, "--arrivals-root", os.path.join(root, ".work"),
                          "--ignore-fields", "id,path,hash", "--text-language", "und")
        t.ok("a row the database holds and the tree does not is a missing record", code != 0
             and "missing record" in ctext, ctext)
        leave = os.path.join(tmp, "left-out.txt")
        with open(leave, "w") as f:
            f.write("# music: not part of the library record\n0a0a0a0a-0000-4000-8000-000000000001\n")
        code, ctext = run(REBUILD, root, "--compare", with_track, "--arrivals-root", os.path.join(root, ".work"),
                          "--ignore-fields", "id,path,hash", "--text-language", "und", "--leave-out", leave)
        t.ok("--leave-out takes the rows a migration left out away from the compare, and says how many",
             code == 0 and "the tree and the database agree" in ctext and "left out: 1 item(s)" in ctext, ctext)
        # a left-out row that credits a person nothing on storage credits: the person goes with it
        extra_row["items"][-1]["people"] = [{"personId": "0b0b0b0b-0000-4000-8000-000000000002", "name": "Only Theirs",
                                             "role": "cast", "order": 0}]
        if isinstance(extra_row.get("people"), list):
            extra_row["people"].append({"id": "0b0b0b0b-0000-4000-8000-000000000002", "name": "Only Theirs"})
        jwrite(with_track, extra_row)
        code, ctext = run(REBUILD, root, "--compare", with_track, "--arrivals-root", os.path.join(root, ".work"),
                          "--ignore-fields", "id,path,hash", "--text-language", "und", "--leave-out", leave)
        t.ok("and the people only those rows credit go with them", code == 0
             and "the tree and the database agree" in ctext and "left out: 1 item(s)" in ctext
             and ("1 person(s) only they credit" in ctext or not isinstance(extra_row.get("people"), list)), ctext)

        # the chains are closed afterwards
        before = tree_files(root)
        code, text = run(FILL, root)
        t.ok("a dry run of library-v2-fill-checksums.py lists what is pending and writes nothing",
             code == 0 and "3 package(s) with their checksums pending" in text and tree_files(root) == before, text)
        seg = sorted(glob.glob(os.path.join(vdir, "hls", "**", "*.*"), recursive=True))[0]
        with open(seg, "ab") as f:
            f.write(b"x")
        code, text = run(FILL, root, "--apply", "--items", PF_MOVIE)
        t.ok("a folder that no longer holds the bytes its record counted is a conflict, left as it was",
             code != 0 and "conflict" in text and not os.path.isfile(os.path.join(vdir, "checksums.sha256"))
             and jload(os.path.join(vdir, "package.json"))["checksums"].get("pending") is True, text)
        with open(seg, "rb+") as f:
            f.truncate(os.path.getsize(seg) - 1)
        code, text = run(FILL, root, "--apply", "--items", PF_MOVIE)
        filled = jload(os.path.join(vdir, "package.json"))
        t.ok("--items fills that item's package alone: checksums.sha256 written, package.json naming its hash "
             "and nothing else of it changed, .complete naming that package.json",
             code == 0 and "filled 1 of 1" in text and "pending" not in filled["checksums"]
             and filled["checksums"]["sha256"] == "sha256:" + digest(os.path.join(vdir, "checksums.sha256"))
             and {k: v for k, v in filled.items() if k != "checksums"} == {k: v for k, v in package.items() if k != "checksums"}
             and (filled["checksums"]["files"], filled["checksums"]["bytes"])
             == (package["checksums"]["files"], package["checksums"]["bytes"])
             and open(os.path.join(vdir, ".complete")).read().strip() == "sha256:" + digest(os.path.join(vdir, "package.json")),
             text)
        journal = [json.loads(line) for line in open(os.path.join(root, ".work", "migration", "fill-checksums",
                                                                  "checksums.jsonl"), encoding="utf-8")]
        rel = os.path.relpath(vdir, root)
        t.eq("the journal says what it replaced and what is verified in full now, and keeps the records it replaced",
             ([(e["op"], e["dir"]) for e in journal], journal[-1]["itemId"], journal[-1]["versionId"],
              journal[-1]["packageId"], journal[-1]["files"],
              sorted(os.listdir(os.path.join(root, ".work", "migration", "fill-checksums", "before", rel)))),
             ([("fill", rel), ("filled", rel)], PF_MOVIE, vid, filled["packageId"], package["checksums"]["files"],
              [".complete", "package.json"]))
        code, text = run(FILL, root, "--apply", "--max-bytes", "1")
        t.ok("--max-bytes starts no folder once that much was read: one more is filled, one left, and it says so",
             code == 0 and "filled 1 of 2" in text and "stopped" in text, text)
        code, text = run(FILL, root, "--apply", "--jobs", "4")
        t.ok("the next run fills the rest, four files at a time, to the same chain", code == 0 and "filled 1 of 1" in text
             and "4 file(s) at a time" in text, text)
        after = tree_files(root)
        code, text = run(FILL, root, "--apply")
        t.ok("and one after it changes nothing", code == 0 and "filled 0 of 0" in text and tree_files(root) == after, text)
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", "--shared-originals", "--no-pending", root)
            t.ok("validate-library-v2.py --check-checksums --no-pending finds every chain closed and every byte "
                 "the one it lists", code == 0 and vtext.strip().endswith("OK"), vtext)
        code, mtext = run(MEDIA_CHECK, "--checksums", "--shared-originals", "--no-pending", root)
        t.ok("and the media check, every package file hashed", code == 0 and mtext.strip().endswith("OK"), mtext)

        # a run that stopped between a folder's package.json and its .complete
        records = load_tool(RECORDS)
        ep_dir = glob.glob(os.path.join(root, "series", "*", "*", "episodes", PF_EPISODE, "versions", "*"))[0]
        fill_run = os.path.join(root, ".work", "migration", "fill-checksums")
        shutil.copy(os.path.join(fill_run, "before", os.path.relpath(ep_dir, root), ".complete"),
                    os.path.join(ep_dir, ".complete"))
        with open(os.path.join(fill_run, "checksums.jsonl"), encoding="utf-8") as f:
            kept_lines = [line for line in f if not (json.loads(line)["op"] == "filled"
                                                     and json.loads(line)["dir"] == os.path.relpath(ep_dir, root))]
        with open(os.path.join(fill_run, "checksums.jsonl"), "w", encoding="utf-8") as f:
            f.writelines(kept_lines)
        t.ok("a folder whose .complete still names the package.json before is not a closed chain",
             records.chain_problems(ep_dir) != [] and len(kept_lines) == 5)
        code, text = run(FILL, root, "--apply")
        t.ok("the next run finishes it from its journal", code == 0 and "finished 1 folder" in text
             and records.chain_problems(ep_dir) == [], text)

        # once the old library is gone, the originals are the library's own
        for p in (film, other, os.path.join(root, "media", "tv", "Example Show", "Season 01", "Example Show - S01E01.mkv")):
            os.remove(p)
        code, mtext = run(MEDIA_CHECK, "--checksums", "--no-pending", root)
        t.ok("once the old library's names are removed the library passes as any other, nothing shared",
             code == 0 and mtext.strip().endswith("OK") and "shared" not in mtext, mtext)


def test_platform_prelinked(t):
    """--originals prelinked is for a store that is one filesystem with the library only where its disk
    is: no plan holds a link. The run lists the second names to make before the adopt — links.tsv, each
    among the arrivals — and plans each original's move from there into its version folder. Made as the
    list says, the adopt leaves what --originals link leaves: the old library whole, each original one
    file under two names, a library that validates with what it shares named."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "katalog")
        export = legacy_store(root)
        services_to(root, export)
        # as a catalog from before holds it: its originals never probed into their rows, and no tagline
        # said as an empty one
        e = jload(export)
        for r in e["items"]:
            r["tagline"] = ""
            for a in r["playbackAssets"]:
                if a["kind"] == "primary":
                    a.update(codec=None, resolution=None, bitrateKbps=None, durationMs=None)
        jwrite(export, e)
        env = fake_ffprobe(os.path.join(tmp, "bin"))
        before = tree_files(root)
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                              "--originals", "prelinked", "--checksums", "pending", "--dry-run")
        rundir = os.path.join(root, ".work", "migration", PF_RUN)
        report = jload(os.path.join(rundir, "report.json")) if code == 0 else {}
        t.ok("a dry run says how many links the list will hold, and writes report.json alone",
             code == 0 and sorted(os.listdir(rundir)) == ["report.json"] and report["links"]["count"] == 5
             and report["links"]["file"] == "links.tsv" and report["counts"]["linked"] == 3, text)
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                              "--originals", "prelinked", "--checksums", "pending")
        t.ok("the stage touches nothing outside the run's folder",
             code == 0 and {k: v for k, v in tree_files(root).items() if not k.startswith(".work")} == before, text)
        links = [line.split("\t") for line in open(os.path.join(rundir, "links.tsv"), encoding="utf-8").read().splitlines()]
        t.eq("links.tsv lists every original and every subtitle file beside one, relative to the media folder, "
             "and the second name of each among the arrivals, relative to the library's root",
             links, [[rel, ".work/incoming/" + rel] for rel in (
                 "Example Film (2024)/Example Film (2024).de.srt", "Example Film (2024)/Example Film (2024).mkv",
                 "Other Film (2025)/Other Film (2025).en.forced.srt", "Other Film (2025)/Other Film (2025).mkv",
                 "tv/Example Show/Season 01/Example Show - S01E01.mkv")])
        unit = jload(os.path.join(rundir, "units", PF_MOVIE + ".json"))
        vid = unit["db"]["versions"][0]["versionId"]
        vdir = os.path.join(root, "movies", PF_MOVIE[:2], PF_MOVIE, "versions", vid)
        arrived_srt = ".work/incoming/Example Film (2024)/Example Film (2024).de.srt"
        t.eq("a plan holds no link: it moves its original from the arrivals into its version folder, and leaves "
             "the subtitle file's second name where the list puts it",
             [(m["kind"], os.path.relpath(m["from"], root), os.path.relpath(m["to"], root)) for m in unit["moves"]
              if m["kind"] in ("link", "original", "sidecar") and "extras" not in m["from"]],
             [("original", ".work/incoming/Example Film (2024)/Example Film (2024).mkv",
               os.path.relpath(os.path.join(vdir, "original.mkv"), root))])
        t.eq("and its rows are a move's", (sorted((a["id"], a["path"]) for a in unit["db"]["assets"]),
                                           sorted((x["id"], x["path"]) for x in unit["db"]["subtitles"])),
             ([("pa1", os.path.join(vdir, "original.mkv")), ("pa2", os.path.join(vdir, "package.json"))],
              [("sa1", os.path.join(vdir, "subs", "0.vtt")), ("sa2", os.path.join(root, arrived_srt))]))

        # the links made as the list says, where the two are one filesystem
        for rel_from, rel_to in links:
            os.makedirs(os.path.dirname(os.path.join(root, rel_to)), exist_ok=True)
            os.link(os.path.join(root, "media", rel_from), os.path.join(root, rel_to))
        old_world = {rel: data for rel, data in tree_files(root).items() if rel.split(os.sep)[0] == "media"}
        fresh = os.path.join(tmp, "after.json")
        units, stale = adopt(root, PF_RUN, export, fresh)
        film = os.path.join(root, "media", "Example Film (2024)", "Example Film (2024).mkv")
        t.ok("the adopt leaves the old library whole, each original one file under two names, none left among "
             "the arrivals, and the subtitle file's second name there",
             stale == [] and len(units) == 5
             and {rel: data for rel, data in tree_files(root).items() if rel.split(os.sep)[0] == "media"} == old_world
             and os.path.samefile(film, os.path.join(vdir, "original.mkv")) and os.stat(film).st_nlink == 2
             and not glob.glob(os.path.join(root, ".work", "incoming", "**", "*.mkv"), recursive=True)
             and os.path.samefile(os.path.join(root, arrived_srt),
                                  os.path.join(os.path.dirname(film), "Example Film (2024).de.srt")), stale)
        code, mtext = run(MEDIA_CHECK, "--shared-originals", root)
        t.ok("the media check finds the library whole, three originals shared and three packages pending",
             code == 0 and mtext.strip().endswith("OK") and "3 original(s) shared" in mtext
             and "3 package(s) with their checksums pending" in mtext, mtext)
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-media", "--shared-originals", root)
            t.ok("and so does the validator", code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("validate-library-v2.py finds the prelinked library valid", "jsonschema is not importable here")
        code, ctext = run(REBUILD, root, "--compare", fresh, "--arrivals-root", os.path.join(root, ".work"),
                          "--ignore-fields", "id,path,hash", "--text-language", "und")
        t.ok("and the rebuild agrees with the database the adopt left — the adopt wrote each original's row what "
             "its record probed, which the catalog before never knew, and an empty tagline is none",
             code == 0 and "the tree and the database agree" in ctext, ctext)
        after = {a["id"]: a for r in jload(fresh)["items"] for a in r["playbackAssets"]}
        t.eq("the plan says what the record probed of an original, in its row's own fields",
             (unit["db"]["assets"][0].get("probed"), [after["pa1"][k] for k in ("codec", "resolution", "bitrateKbps", "durationMs")]),
             ({"codec": "h264", "resolution": "1920x1080", "bitrateKbps": 4000, "durationMs": 90000},
              ["h264", "1920x1080", 4000, 90000]))


def test_platform_probes(t):
    """--jobs probes several originals at a time before the items are staged, and --probe-cache keeps
    what each probe said: a dry run fills it, and the stage after it stages the same records without
    one probe more — proven with an ffprobe that answers its version and nothing else."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "katalog")
        export = legacy_store(root)
        services_to(root, export)
        env = fake_ffprobe(os.path.join(tmp, "bin"))
        cache = os.path.join(tmp, "probes.jsonl")
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                              "--dry-run", "--jobs", "4", "--probe-cache", cache)
        lines = [json.loads(line) for line in open(cache, encoding="utf-8")] if os.path.isfile(cache) else []
        t.ok("a dry run with --jobs and --probe-cache probes every original once, ahead of the staging, and keeps "
             "each probe by its path, size and modification time",
             code == 0 and "probes: 3 original(s), 0 known from before, 3 probed 4 at a time" in text
             and len(lines) == 3 and all(set(e) == {"path", "size", "mtimeNs", "probe"} for e in lines)
             and sorted(os.listdir(os.path.join(root, ".work", "migration", PF_RUN))) == ["report.json"], text)
        deaf = os.path.join(tmp, "deaf")
        os.makedirs(deaf)
        with open(os.path.join(deaf, "ffprobe"), "w") as f:
            f.write(f"#!{sys.executable}\nimport sys\n"
                    "print('ffprobe version 9.9-test') if '-version' in sys.argv else sys.exit(1)\n")
        os.chmod(os.path.join(deaf, "ffprobe"), 0o755)
        env2 = dict(os.environ, PATH=deaf + os.pathsep + os.environ.get("PATH", ""))
        code, text = run_with(env2, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                              "--jobs", "4", "--probe-cache", cache)
        report = jload(os.path.join(root, ".work", "migration", PF_RUN, "report.json")) if code == 0 else {}
        unit = jload(os.path.join(root, ".work", "migration", PF_RUN, "units", PF_MOVIE + ".json")) if code == 0 else {}
        t.ok("the stage after it takes every probe from the cache — its ffprobe would answer none — and stages the "
             "records a run that probed would",
             code == 0 and "probes: 3 original(s), 3 known from before, 0 probed" in text
             and report.get("loss", {}).get("measured") == 2
             and (unit.get("db", {}).get("assets") or [{}])[0].get("probed", {}).get("codec") == "h264", text)
        os.utime(os.path.join(root, "media", "Example Film (2024)", "Example Film (2024).mkv"), (1, 1))
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN + "x",
                              "--dry-run", "--probe-cache", cache)
        t.ok("an original that changed since is probed again", code == 0
             and "probes: 3 original(s), 2 known from before, 1 probed 1 at a time" in text, text)


def test_platform_not_writable(t):
    """A store another user wrote without group write is read by everyone and moved by no one but its
    writer: the stage, which runs as the user the adopt runs as, reports a package whose folders it
    may not write into — the folder, the one above it, or one that moves — as the problem package
    folder not writable, before an adopt fails on it."""
    if os.geteuid() == 0:
        t.skip("a package folder the user may not write into is a problem", "root may write anywhere")
        return
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "katalog")
        export = legacy_store(root)
        services_to(root, export)
        env = fake_ffprobe(os.path.join(tmp, "bin"))
        folder = os.path.join(root, "packages", "movies", PF_MOVIE[:2], PF_MOVIE)

        def problems():
            code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                                  "--dry-run")
            report = jload(os.path.join(root, ".work", "migration", PF_RUN, "report.json"))
            return {item["itemId"]: [p["class"] for p in item["problems"]] for item in report["items"]}, text

        for what, held in (("the package's folder", folder), ("a folder that moves", os.path.join(folder, "hls"))):
            os.chmod(held, 0o555)
            try:
                found, text = problems()
            finally:
                os.chmod(held, 0o755)
            t.ok(f"{what} the user may not write into is a problem of its item, and of no other",
                 "package folder not writable" in found.get(PF_MOVIE, [])
                 and not any("package folder not writable" in v for k, v in found.items() if k != PF_MOVIE), text)
        found, text = problems()
        t.ok("and none once it may", not any("package folder not writable" in v for v in found.values()), text)


def test_platform_problems(t):
    """What the platform's library cannot hold as the store has it is reported by its class, and the
    rest is staged: an episode under a season is in its series' folder, music is skipped, and a shard
    narrows the run to the items whose folder is in it."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "katalog")
        export = legacy_store(root)
        services_to(root, export)
        e = jload(export)
        season = "c3110000-0000-4000-8000-000000000031"
        e["items"] += [{"id": season, "type": "season", "title": "Season 1", "parentId": PF_SERIES, "seasonNumber": 1},
                       {"id": "d4220000-0000-4000-8000-000000000042", "type": "episode", "title": "Second",
                        "parentId": season, "seasonNumber": 1, "episodeNumber": 2, "createdAt": "2026-07-01T09:00:00Z"},
                       {"id": "d4330000-0000-4000-8000-000000000043", "type": "episode", "title": "Lost",
                        "parentId": "ff000000-0000-4000-8000-0000000000ff", "seasonNumber": 1, "episodeNumber": 3},
                       {"id": "a7000000-0000-4000-8000-000000000007", "type": "album", "title": "A Record"}]
        e["items"][0]["externalIds"].append({"source": "letterboxd", "externalId": "x"})
        jwrite(export, e)
        code, text = run(FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", "p")
        rundir = os.path.join(root, ".work", "migration", "p")
        report = jload(os.path.join(rundir, "report.json"))
        classes = {p["class"] for item in report["items"] for p in item["problems"]}
        t.ok("each problem is reported by its class", {"season parent", "episode without series", "music",
                                                      "dropped external-id source", "missing original",
                                                      "extra not packaged"} <= classes, sorted(classes))
        second = jload(os.path.join(rundir, "units", "d4220000-0000-4000-8000-000000000042.json"))
        t.eq("an episode under a season is in its series' folder",
             second["itemDir"], os.path.join(root, "series", PF_SERIES[:2], PF_SERIES, "episodes",
                                             "d4220000-0000-4000-8000-000000000042"))
        t.eq("and its record names the series, not the season",
             jload(os.path.join(second["stagedDir"], "item.json"))["seriesId"], PF_SERIES)
        t.ok("music and an episode no series holds are not staged",
             not os.path.exists(os.path.join(rundir, "units", "a7000000-0000-4000-8000-000000000007.json"))
             and not os.path.exists(os.path.join(rundir, "units", "d4330000-0000-4000-8000-000000000043.json")))

        code, text = run(FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", "s", "--shard", "c3")
        sharded = jload(os.path.join(root, ".work", "migration", "s", "report-c3.json"))
        t.eq("a shard stages the items whose folder is in it: a series with its episodes, under a season too",
             sorted(x["itemId"] for x in sharded["items"] if x["staged"]),
             sorted([PF_SERIES, PF_EPISODE, "d4220000-0000-4000-8000-000000000042"]))
        code, text = run(FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", "x", "--out", tmp)
        t.ok("and --platform writes only into the run's folder: --out is refused", code == 2 and "--out" in text, text)


# ---------------------------------------------------------------- one file, several episodes; a disc image
CV_SERIES = "c5000000-0000-4000-8000-000000000050"
CV_DISC = "a8000000-0000-4000-8000-000000000008"


def cv_episode(n):
    """The id of the example serial's episode n."""
    return f"d5000000-0000-4000-8000-0000000000{n:02d}"


def covering_store(root):
    """A share before the library whose series has files of several episodes, beside a movie whose original
    is a disc image — and the catalog's export of it, every row saying whom it is covered by. Episode 1's
    file is S01E01-E02, packaged, and nothing else holds episode 2; episode 3's is S01E03, nothing packaged
    it, and the catalog links episode 4 to it, whatever the name says; episode 5's is S01E05-06, and the
    export holds no episode 6; episode 7's is S01E07-E08, and episode 8 has a file of its own; episode 9's
    is S01E09-720p, a resolution and no range; episode 10's is S01E10E11E12, three episodes. Returns the
    export's path."""
    media, svc, show = os.path.join(root, "media"), "/var/lib/katalog", "tv/Example Serial/Season 01"
    names = {1: "Example Serial - S01E01-E02.mkv", 3: "Example Serial - S01E03.mkv", 5: "Example Serial - S01E05-06.mkv",
             7: "Example Serial - S01E07-E08.mkv", 8: "Example Serial - S01E08.mkv", 9: "Example Serial - S01E09-720p.mkv",
             10: "Example Serial - S01E10E11E12.mkv"}
    os.makedirs(os.path.join(media, show))
    for n, name in names.items():
        with open(os.path.join(media, show, name), "wb") as f:
            f.write(f"episode {n} of an example serial\n".encode() * 200)
    with open(os.path.join(media, "Disc Film (2020).iso"), "wb") as f:
        f.write(b"a disc image\n" * 100)
    legacy_package(os.path.join(root, "packages", "shows", cv_episode(1)[:2], cv_episode(1)), 20000)
    package = f"{svc}/packages/shows/{cv_episode(1)[:2]}/{cv_episode(1)}/manifest.json"
    file_of = lambda n: [store_original(f"p{n}", f"{svc}/media/{show}/{names[n]}",
                                        os.path.getsize(os.path.join(media, show, names[n])))]
    episode = lambda n, title, **fields: store_row(cv_episode(n), "episode", title, parentId=CV_SERIES, seasonNumber=1,
                                                   episodeNumber=n, **{"coveredBy": None, **fields})
    items = [store_row(CV_SERIES, "series", "Example Serial", durationMs=None, coveredBy=None),
             episode(1, "Front", playbackAssets=file_of(1) + [store_asset("q1", package, "packaged")]),
             episode(2, "Back"), episode(3, "Ebb", playbackAssets=file_of(3)), episode(4, "Flow", coveredBy=cv_episode(3)),
             episode(5, "Rise", playbackAssets=file_of(5)), episode(7, "Dusk", playbackAssets=file_of(7)),
             episode(8, "Dark", playbackAssets=file_of(8)), episode(9, "Dawn", playbackAssets=file_of(9)),
             episode(10, "Calm", playbackAssets=file_of(10)), episode(11, "Gust"), episode(12, "Squall"),
             store_row(CV_DISC, "movie", "Disc Film", coveredBy=None,
                       playbackAssets=[store_original("pz", f"{svc}/media/Disc Film (2020).iso", 1300)])]
    export = os.path.join(os.path.dirname(root), "catalog.json")
    jwrite(export, {"exportedAt": "2026-10-08T12:00:00Z", "shard": None, "items": items, "deletedItems": [],
                    "people": [], "extras": [], "versions": None, "sources": None})
    return export


def test_platform_covers(t):
    """A file that holds several episodes is staged in its holder's folder, its source covering them, the
    holder first, and every episode it covers as its record and its projection alone, which name the holder
    and the version the holder is staged with; the name's numbering is used only where the catalog says
    nothing, and never for an episode the export does not hold — a problem — or one with a file of its own;
    a disc image is left out of the plan, a problem until it is accepted; and the adopt the plans describe
    leaves a library that validates and rebuilds to the database it left, every covered episode linked."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "katalog")
        export = covering_store(root)
        services_to(root, export)
        env = fake_ffprobe(os.path.join(tmp, "bin"))
        rundir = os.path.join(root, ".work", "migration", PF_RUN)
        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN,
                              "--dry-run")
        report = jload(os.path.join(rundir, "report.json"))
        t.eq("a dry run counts the files of several episodes it stages and the episodes they cover, and says the "
             "problems by class", (code, report["counts"]["covering"], report["counts"]["covered"], report["problems"]),
             (0, 3, 4, {"covered episode missing": 1, "disc image": 1}))
        entry = {e["itemId"]: e for e in report["items"]}
        t.ok("a disc image is listed with its problem, and nothing of it is staged",
             not entry[CV_DISC]["staged"] and [p["class"] for p in entry[CV_DISC]["problems"]] == ["disc image"]
             and "Disc Film (2020).iso is a disc image" in entry[CV_DISC]["problems"][0]["detail"], entry[CV_DISC])
        t.ok("an episode the name numbers and the export does not hold is a problem of its holder's, and no id is made "
             "up for it", [p["class"] for p in entry[cv_episode(5)]["problems"]] == ["covered episode missing"]
             and "no episode S01E06" in entry[cv_episode(5)]["problems"][0]["detail"], entry[cv_episode(5)])

        code, text = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN)
        units = {u["itemId"]: u for u in (jload(p) for p in glob.glob(os.path.join(rundir, "units", "*.json")))}
        t.ok("the disc image is left out of the plan, its original where it was",
             code == 0 and CV_DISC not in units and os.path.isfile(os.path.join(root, "media", "Disc Film (2020).iso")),
             text)
        e1, e2, e3, e4 = (units[cv_episode(n)] for n in (1, 2, 3, 4))
        source = lambda u: jload(glob.glob(os.path.join(u["stagedDir"], "sources", "*", "source.json"))[0])
        decided = lambda u: jload(os.path.join(u["stagedDir"], "metadata.json"))["library"]
        t.eq("a packaged file of two episodes, as its name says: its source and its row in the plan cover both, the "
             "holder first, and the holder's place ends where the other's is",
             (source(e1)["covers"], e1["db"]["sources"][0]["covers"], decided(e1)["numbering"]["aired"]["episodeEnd"]),
             ([cv_episode(1), cv_episode(2)], [cv_episode(1), cv_episode(2)], 2))
        t.eq("the episode it covers is staged as its record and its projection alone — published, nothing else moved, "
             "none of the database's rows changed — which names the holder and the version the holder is staged with, "
             "where katalog-manager's projector puts them",
             ([m["kind"] for m in e2["moves"]], [e2["db"][k] for k in ("sources", "versions", "assets", "subtitles", "extras")],
              sorted(os.listdir(e2["stagedDir"])), decided(e2).get("coveredBy"), decided(e2).get("primaryVersionId"),
              decided(e2)["numbering"]["aired"], list(decided(e2))),
             (["publish"], [[]] * 5, ["checksums.sha256", "item.json", "metadata.json"], cv_episode(1),
              e1["db"]["versions"][0]["versionId"], {"season": 1, "episode": 2, "episodeEnd": None},
              ["match", "primaryVersionId", "coveredBy", "reference", "numbering"]))
        e10 = units[cv_episode(10)]
        t.eq("a file of three episodes, as its name chains them, covers all three, and its holder's place ends at the third",
             (source(e10)["covers"], decided(e10)["numbering"]["aired"]["episodeEnd"],
              [decided(units[cv_episode(n)]).get("coveredBy") for n in (11, 12)]),
             ([cv_episode(10), cv_episode(11), cv_episode(12)], 12, [cv_episode(10)] * 2))
        t.eq("a file the catalog says covers an episode covers it, whatever its name: taken in, its source covers both",
             (source(e3)["covers"], e3["db"]["versions"][0]["takenIn"], decided(e3)["numbering"]["aired"]["episodeEnd"],
              decided(e4).get("coveredBy"), decided(e4).get("primaryVersionId"), e4["db"]["sources"]),
             ([cv_episode(3), cv_episode(4)], True, 4, cv_episode(3), e3["db"]["versions"][0]["versionId"], []))
        t.eq("a name that numbers an episode the export does not hold, or one with a file of its own, or a resolution, "
             "covers nothing, as a file of one episode does",
             [units[cv_episode(n)]["db"]["sources"][0]["covers"] for n in (5, 7, 8, 9)]
             + [decided(units[cv_episode(n)])["numbering"]["aired"]["episodeEnd"] for n in (5, 7, 9)],
             [[], [], [], [], None, None, None])
        t.ok("and the episode with a file of its own keeps it: its own file wins, and the run says so",
             f"episode {cv_episode(8)} (S01E08) has a file of its own, which wins: it is not covered" in text
             and units[cv_episode(8)]["db"]["versions"], text)
        staged = tree_files(os.path.join(rundir, "staged"))
        code, again = run_with(env, FROM_CATALOG, "--platform", "--export", export, "--root", root, "--run", PF_RUN)
        t.ok("a second run stages the same records", code == 0 and tree_files(os.path.join(rundir, "staged")) == staged,
             again)

        fresh = os.path.join(tmp, "after.json")
        _, stale = adopt(root, PF_RUN, export, fresh)
        t.eq("the adopt links every episode a source covers after its holder to the holder",
             (stale, {r["id"]: r["coveredBy"] for r in jload(fresh)["items"] if r.get("coveredBy")}),
             ([], {cv_episode(2): cv_episode(1), cv_episode(4): cv_episode(3), cv_episode(11): cv_episode(10),
                   cv_episode(12): cv_episode(10)}))
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", root)
            t.ok("validate-library-v2.py finds the adopted library valid: each covered episode names its holder, plays "
                 "its version and keeps nothing of its own", code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("validate-library-v2.py finds the adopted library valid", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--checksums", root)
        t.ok("and the media check", code == 0 and mtext.strip().endswith("OK"), mtext)
        rebuilt, _ = rows_of(root, "--text-language", "und")
        t.eq("the rebuild gives each covered episode its holder, from the source that covers it, and nothing of its own "
             "to play", {iid: (r["coveredBy"], r["playbackAssets"]) for iid, r in rebuilt.items() if r["coveredBy"]},
             {cv_episode(2): (cv_episode(1), []), cv_episode(4): (cv_episode(3), []), cv_episode(11): (cv_episode(10), []),
              cv_episode(12): (cv_episode(10), [])})
        compare = lambda *extra: run(REBUILD, root, "--compare", fresh, "--arrivals-root", os.path.join(root, ".work"),
                                     "--ignore-fields", "id,path,hash", "--text-language", "und", *extra)
        code, ctext = compare()
        t.ok("the compare finds the disc image the plan left out the database's alone: a record storage does not hold",
             code == 1 and report_section(ctext, "missing record") == [CV_DISC], ctext)
        code, ctext = compare("--subset")
        t.ok("and otherwise agrees with the database the adopt left, the covered episodes linked",
             code == 0 and "the tree and the database agree" in ctext, ctext)


# ---------------------------------------------------------------- credits
CREDITED_SERIES = "22222222-3333-4444-8555-777777777777"


def cid(n):
    """The id of the nth person the credit cases credit."""
    return f"c1000000-0000-4000-8000-{n:012x}"


def credited(pid, name, role, job=None, character=None, order=None, episodeCount=None):
    """One of an item's people entries as the catalog exports it once credits are general."""
    return {"personId": pid, "name": name, "role": role, "job": job, "character": character, "order": order,
            "episodeCount": episodeCount}


def recorded(entry):
    """The credit metadata.json holds for one such entry: every field of it, and no TMDB person id."""
    return dict(entry, tmdbPerson=None)


def movie_credits():
    """A movie's credits in the order a reader shows them: by role — the ones it knows first, in their
    order, any other after them alphabetically, so casting comes after editor — then by billing order,
    a credit without one last, then by name, and namesakes by their personId."""
    return [
        credited(cid(1), "First Lead", "actor", character="The Hero", order=0),
        credited(cid(2), "Second Lead", "actor", character="The Friend", order=1),
        credited(cid(7), "Sam Same", "actor", character="A Twin", order=2),
        credited(cid(8), "Sam Same", "actor", character="The Other Twin", order=2),
        credited(cid(6), "An Extra", "actor", character="Passer-by"),
        credited(cid(5), "Bea Bystander", "actor", character="Passer-by"),
        credited(DIRECTOR, "A Director", "director", "Director", order=0),
        credited(cid(3), "Ari Author", "writer", "Novel", order=0),
        credited(cid(4), "Wren Writer", "writer", "Screenplay, Story", order=1),
        credited(DIRECTOR, "A Director", "writer", "Screenplay", order=2),
        credited(cid(10), "Pia Producer", "producer", "Executive Producer, Producer", order=0),
        credited(cid(9), "Cam Composer", "composer", "Original Music Composer", order=0),
        credited(cid(11), "Ed Editor", "editor", "Editor", order=0),
        credited(cid(13), "Cas Ting", "casting", "Casting"),
        credited(cid(12), "Pat Designer", "production-designer", "Production Design", order=0),
    ]


def series_credits():
    """A series' credits in that order: a character joined across its episodes, how many episodes credit
    each person, and a count of none."""
    return [
        credited(cid(1), "First Lead", "actor", character="The Hero / The Hero's Double", order=0, episodeCount=10),
        credited(cid(14), "Guest Star", "actor", character="A Visitor", order=5, episodeCount=1),
        credited(cid(15), "Cree Ator", "creator"),
        credited(cid(15), "Cree Ator", "writer", "Story, Teleplay", order=0, episodeCount=4),
        credited(cid(16), "Dee Photography", "cinematographer", "Director of Photography", order=0, episodeCount=0),
    ]


def credits_export(share, shuffle=lambda xs: list(reversed(xs))):
    """fake_export's catalog with the movie's credits general and a series beside it, each item's
    people listed in the order shuffle gives them — the reverse of a reader's, by default."""
    export, media, packages, iid, _ = fake_export(share)
    e = jload(export)
    e["items"][0]["people"] = shuffle(movie_credits())
    e["items"].append({"id": CREDITED_SERIES, "type": "series", "title": "Example Series", "createdAt": "2026-07-01T09:00:00Z",
                       "metadataLocked": False, "people": shuffle(series_credits())})
    jwrite(export, e)
    return export, media, packages, iid


def credits_of(out, iid, kind="movies"):
    return jload(os.path.join(out, kind, iid[:2], iid, "metadata.json"))["credits"]


def test_credits(t):
    """Every field of the export's credits, into metadata.json in the order a reader shows them,
    whatever order the export lists them in; an export from before credits were general still works,
    and what a record cannot hold stays out of it."""
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid = credits_export(os.path.join(tmp, "share"))
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        t.eq("a credit carries every field the export has: the job in the source's own words, the character, "
             "the billing order within the role and a series' episode count",
             (code, credits_of(out, iid), credits_of(out, CREDITED_SERIES, "series")),
             (0, [recorded(c) for c in movie_credits()], [recorded(c) for c in series_credits()]))
        t.eq("listed by role, the ones a reader knows in their order and any other after them alphabetically, then "
             "by billing order, none last, then by name, and namesakes by their personId",
             [(c["role"], c["name"], c["personId"][-2:]) for c in credits_of(out, iid)],
             [(c["role"], c["name"], c["personId"][-2:]) for c in movie_credits()])
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", out)
            t.ok("the tree passes validate-library-v2.py", code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("the tree passes validate-library-v2.py", "jsonschema is not importable here")

        # the order the export lists them in makes no difference
        for how, shuffle in (("in a reader's order", list), ("interleaved", lambda xs: xs[1::2] + xs[::2])):
            again, other = os.path.join(tmp, f"again-{how}"), os.path.join(tmp, f"share-{how}")
            export2, media2, packages2, _ = credits_export(other, shuffle)
            code, text = run(FROM_CATALOG, "--export", export2, "--packages", packages2, "--media", media2, "--out", again)
            t.ok(f"the same credits listed {how} write the same projections, byte for byte",
                 code == 0 and all(open(os.path.join(again, k, i[:2], i, "metadata.json"), "rb").read() ==
                                   open(os.path.join(out, k, i[:2], i, "metadata.json"), "rb").read()
                                   for k, i in (("movies", iid), ("series", CREDITED_SERIES))), text)

    # ---- an export from before credits were general: a person, a name and a role
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"))
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        t.eq("an export whose credits carry only a person, a name and a role still works, every other field null",
             (code, credits_of(out, iid)),
             (0, [{"personId": DIRECTOR, "name": "A Director", "role": "director", "job": None, "character": None,
                   "order": None, "episodeCount": None, "tmdbPerson": None}]))

    # ---- what a record cannot hold is left out, with a note
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"))
        e = jload(export)
        e["items"][0]["people"] = [
            credited(cid(1), "Shouted Role", "Director", "Director", order=0),
            credited(cid(2), "Spaced Role", "production designer", "Production Design", order=0),
            credited(cid(3), "Half Order", "actor", character="", order=1.5),
            credited(cid(4), "Text Order", "actor", character="Someone", order="3"),
            credited(cid(5), "Float Order", "actor", character="Someone Else", order=2.0),
            credited(cid(6), "Fewer Than None", "writer", "Story,\nTeleplay", order=0, episodeCount=-2),
            credited(cid(7), "Some Episodes", "writer", "Screenplay", order=1, episodeCount=2.5)]
        jwrite(export, e)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        got = {c["name"]: c for c in credits_of(out, iid)}
        t.ok("a role that is not a token is no credit at all, and the run says so",
             code == 0 and not {"Shouted Role", "Spaced Role"} & set(got)
             and "'Shouted Role' is credited as 'Director', which is not a role token" in text
             and "'Spaced Role' is credited as 'production designer', which is not a role token" in text, text)
        t.eq("a billing order that is not a whole number is dropped, and one written as 2.0 is 2",
             [(got[n]["order"]) for n in ("Half Order", "Text Order", "Float Order")], [None, None, 2])
        t.ok("and the run says which", "the billing order of 'Half Order' as actor 1.5 is not a whole number, dropped" in text
             and "the billing order of 'Text Order' as actor '3' is not a whole number, dropped" in text, text)
        t.eq("an episode count below nothing, or not a whole number, is dropped, and the run says so",
             ([got[n]["episodeCount"] for n in ("Fewer Than None", "Some Episodes")],
              "the episode count of 'Fewer Than None' as writer -2 is not a whole number of at least 0, dropped" in text,
              "the episode count of 'Some Episodes' as writer 2.5 is not a whole number of at least 0, dropped" in text),
             ([None, None], True, True))
        t.eq("a job and a character are one line, and an empty one is none",
             (got["Fewer Than None"]["job"], got["Half Order"]["character"]), ("Story, Teleplay", None))
        if have_jsonschema():
            code, vtext = run(VALIDATOR, out)
            t.ok("and what is written is a valid record", code == 0, vtext)

    # ---- the rebuild gives every field back, and --compare compares them both ways
    ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid = credits_export(os.path.join(tmp, "share"))
        out = os.path.join(tmp, "library")
        run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        rows, _ = rows_of(out, "--text-language", "und")
        t.eq("the rebuild gives every credit back, each field under the export's name, in the order on storage",
             (rows[iid]["people"], rows[CREDITED_SERIES]["people"]), (movie_credits(), series_credits()))
        code, text = run(REBUILD, out, "--compare", export, "--ignore-fields", ignore)
        t.ok("and the tree agrees with the export it came from, which lists the credits otherwise, two namesakes in "
             "one role among them: a credit is matched by its person and role",
             code == 0 and "the tree and the database agree" in text, text)

        pristine = jload(export)

        def against(change, tree=out):
            """--compare of tree against the export with change made to it."""
            e = json.loads(json.dumps(pristine))
            change(e)
            path = os.path.join(tmp, "changed.json")
            jwrite(path, e)
            return run(REBUILD, tree, "--compare", path, "--ignore-fields", ignore)

        def credit_in(e, name, role):
            return next(c for r in e["items"] for c in r.get("people") or [] if c["name"] == name and c["role"] == role)

        for what, change, phrase in (
                ("a job", lambda e: credit_in(e, "Wren Writer", "writer").update(job="Screenplay"), "people.job: 1 difference"),
                ("a character", lambda e: credit_in(e, "Second Lead", "actor").update(character="The Rival"),
                 "people.character: 1 difference"),
                ("a billing order", lambda e: credit_in(e, "Ari Author", "writer").update(order=3), "people.order: 1 difference"),
                ("an episode count", lambda e: credit_in(e, "Guest Star", "actor").update(episodeCount=2),
                 "people.episodeCount: 1 difference"),
                ("whom it credits", lambda e: e["items"][0]["people"].remove(credit_in(e, "Cas Ting", "casting")),
                 "people: 1 difference")):
            code, text = against(change)
            t.ok(f"--compare catches the database changing {what}", code == 1 and phrase in text, text)
        code, text = against(lambda e: credit_in(e, "Ed Editor", "editor").update(name="Edwin Editor"))
        t.ok("and the name a credit records, as that credit changed — not one credit lost and another gained",
             code == 1 and f"{iid}: storage 'Ed Editor' != database 'Edwin Editor'" in text and "'missing'" not in text, text)

        code, text = against(lambda e: [[c.pop(k) for k in ("job", "character", "order", "episodeCount")]
                                        for r in e["items"] for c in r.get("people") or []])
        t.ok("an export from before credits were general, a person, a name and a role, makes no tree differ that has "
             "every field", code == 0 and "the tree and the database agree" in text, text)

        # a tree from before: the credits the catalog kept then, an actor's and a director's, as they were written
        old = os.path.join(tmp, "before")
        shutil.copytree(out, old)
        for kind, i in (("movies", iid), ("series", CREDITED_SERIES)):
            p = os.path.join(old, kind, i[:2], i, "metadata.json")
            jwrite(p, dict(jload(p), credits=[{"personId": c["personId"], "name": c["name"], "role": c["role"], "character": None,
                                               "order": None, "tmdbPerson": None}
                                              for c in jload(p)["credits"] if c["role"] in ("actor", "director")]))
        code, text = run(REBUILD, old, "--compare", export, "--ignore-fields", ignore)
        lines = [line.strip() for line in text.splitlines() if ": storage " in line]
        t.ok("a tree from before, against an export that has them, reads as the database knowing more: each "
             "difference is a credit or a field of one that storage has nothing of, and it fails the compare",
             code == 1 and lines and all(x.split(": storage ", 1)[1].startswith(("None != database ", "'missing' != database "))
                                         for x in lines), text)
        t.ok("credit by credit, matched by person and role: the credits the catalog did not keep then, and of the ones "
             "it did the job, the character, the billing order and the episode count the database knows",
             all(f"{key}: {n} difference(s)" in text for key, n in (("people", 11), ("people.job", 1), ("people.character", 8),
                                                                     ("people.order", 7), ("people.episodeCount", 2)))
             and "29 difference(s)" in text, text)
        code, text = against(lambda e: [r.update(people=[dict(c, job=None, character=None, order=None, episodeCount=None)
                                                         for c in r["people"] if c["role"] in ("actor", "director")])
                                        for r in e["items"] if r.get("people")], tree=old)
        t.ok("and where the database knows no more than that tree, a field it writes null is no difference",
             code == 0 and "the tree and the database agree" in text, text)
        code, text = run(FROM_CATALOG, "--export", export, "--out", old, "--projections-only")
        code, text = run(REBUILD, old, "--compare", export, "--ignore-fields", ignore)
        t.ok("projected again, the tree knows what the database knows, and agrees with it",
             code == 0 and "the tree and the database agree" in text, text)


# ---------------------------------------------------------------- people
def test_people(t):
    """A catalog without person records knows a personId and a name per credit, and that is what the
    record holds; an export with a people list fills every field it carries."""
    png = (b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR" + (4).to_bytes(4, "big") +
           (5).to_bytes(4, "big") + b"\x08\x06\x00\x00\x00" + b"\x00" * 4)
    director, other = "99999999-8888-4777-8666-555555555555", "77777777-6666-4555-8444-333333333333"

    def person_doc(out, pid):
        p = os.path.join(out, "people", pid[:2], pid, "person.json")
        return jload(p) if os.path.isfile(p) else None

    with tempfile.TemporaryDirectory() as tmp:
        share = os.path.join(tmp, "share")
        export, media, packages, iid, _ = fake_export(share)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        doc = person_doc(out, director)
        t.ok("a credited person gets a record", code == 0 and doc is not None, text)
        t.eq("which holds what the credit knows and nothing else",
             (doc or {}).get("name"), "A Director")
        t.ok("and leaves the rest empty rather than guessed",
             doc and not doc["biography"] and not doc["externalIds"] and not doc["images"] and doc["sortName"] is None)
        rows, built = rows_of(out, "--text-language", "und")
        t.eq("the rebuild restores the person row", [(p["id"], p["name"]) for p in built["people"]],
             [(director, "A Director")])

        # ---- an export that lists its people: every field it carries crosses over
        e = jload(export)
        e["people"] = [{"id": director, "name": "A Director", "sortName": "Director, A", "alsoKnownAs": ["A. D."],
                        "birthDate": "1970-01-02T00:00:00Z", "birthPlace": "Example Town",
                        "biography": "Directs examples.", "metadataLocked": True,
                        "externalIds": [{"source": "tmdb", "externalId": "42"}, {"source": "imdb", "externalId": "tt123"}],
                        "artwork": [{"kind": "profile", "base64": base64.b64encode(png).decode(),
                                     "fetchedAt": "2026-07-01T09:05:00Z"},
                                    {"kind": "poster", "base64": base64.b64encode(png).decode()}]},
                       {"id": other, "name": "Credited Nowhere"}]
        jwrite(export, e)
        items_before = stamps(os.path.join(out, "movies"))
        code, text = run(FROM_CATALOG, "--export", export, "--out", out, "--people-only")
        doc = person_doc(out, director)
        t.ok("--people-only needs neither the package store nor the originals", code == 0, text)
        t.ok("and rewrites no item record: every file under movies/ is the one that was there",
             stamps(os.path.join(out, "movies")) == items_before)
        t.eq("the fields a people list carries become the person's",
             {k: doc[k] for k in ("sortName", "alsoKnownAs", "birthDate", "birthPlace", "biography", "externalIds")},
             {"sortName": "Director, A", "alsoKnownAs": ["A. D."], "birthDate": "1970-01-02",
              "birthPlace": "Example Town", "biography": {"und": "Directs examples."},
              "externalIds": {"tmdbPerson": "42"}})
        t.ok("and a lock on the person is projected with them", doc["curation"]["metadataLocked"] is True)
        t.ok("a title id is not a person's imdb id, and is dropped with a note",
             "'tt123' is not a valid imdb id" in text and "imdb" not in doc["externalIds"], text)
        portrait = os.path.join(out, "people", director[:2], director, doc["images"][0]["file"]) \
            if doc["images"] else ""
        t.ok("the portrait is written beside the record, named by its own content",
             len(doc["images"]) == 1 and os.path.isfile(portrait)
             and doc["images"][0]["sha256"] == "sha256:" + hashlib.sha256(png).hexdigest(), doc["images"])
        t.ok("and an item's kind of image is not a person's", "kind 'poster' is not one a person record holds" in text, text)
        t.ok("a person the list holds is written even when nothing credits them",
             (person_doc(out, other) or {}).get("name") == "Credited Nowhere")
        if have_jsonschema():
            code, vtext = run(VALIDATOR, out)
            t.ok("a tree with its people passes validate-library-v2.py", code == 0, vtext)

        # ---- a projection is replaced whole: an image it stops naming goes with it
        e["people"][0]["artwork"] = []
        jwrite(export, e)
        run(FROM_CATALOG, "--export", export, "--out", out, "--people-only")
        t.ok("a portrait the new projection drops is removed by the writer that dropped it",
             not os.path.exists(portrait) and person_doc(out, director)["images"] == [])

        # ---- one person, credited under two names: the record says which, and the run says so
        e = jload(export)
        e.pop("people")
        e["items"][0]["people"].append({"personId": director, "name": "A. Director", "role": "writer"})
        jwrite(export, e)
        code, text = run(FROM_CATALOG, "--export", export, "--out", out, "--people-only")
        t.ok("a person credited under two names is recorded once, with a note",
             code == 0 and "credited under 2 names" in text and person_doc(out, director)["name"] == "A Director", text)

    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"))
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--out", out, "--people-only", "--dry-run")
        t.ok("a dry run of --people-only writes nothing", code == 0 and not os.path.exists(out), text)
        code, text = run(FROM_CATALOG, "--export", export, "--out", out)
        t.ok("without --people-only the package store and the originals are required",
             code != 0 and "--packages and --media are needed" in text, text)


# ---------------------------------------------------------------- the people list in full
def png(width, height):
    """The header of a PNG of this size: enough for every reader of the format to know it by."""
    return (b"\x89PNG\r\n\x1a\n" + (13).to_bytes(4, "big") + b"IHDR" + width.to_bytes(4, "big") +
            height.to_bytes(4, "big") + b"\x08\x06\x00\x00\x00" + b"\x00" * 4)


OLD_PORTRAIT, NEW_PORTRAIT = png(4, 5), png(6, 7)
DIRECTOR = "99999999-8888-4777-8666-555555555555"


def full_person(**changes):
    """A person as the catalog's people list carries one, every field filled: the shape
    library-v2-from-catalog.py maps into person.json and --compare compares. TMDB reported a change
    the day after the person died, the database fetched it the day after that, and the row was
    modified with what it fetched: a new portrait, now the primary one, beside the old."""
    entry = {"id": DIRECTOR, "name": "A Director", "sortName": "Director, A", "alsoKnownAs": ["A. D.", "Ann Director"],
             "birthDate": "1970-01-02", "deathDate": "2026-09-28", "birthPlace": "Example Town",
             "biography": {"en": "Directs examples.", "de": "Führt Beispiele vor."},
             "externalIds": {"tmdbPerson": "42", "imdb": "nm0000042"}, "knownForDepartment": "Directing",
             "metadataLocked": False, "lockedFields": ["biography"],
             "fieldOrigins": {"name": "tmdb", "birthDate": "tmdb", "deathDate": "tmdb", "biography": "manual"},
             "tmdbFetchedAt": "2026-09-30T08:00:00Z", "tmdbChangedAt": "2026-09-29", "modifiedAt": "2026-09-30T08:00:05Z",
             "artwork": [{"kind": "profile", "contentType": "image/png", "base64": base64.b64encode(OLD_PORTRAIT).decode(),
                          "sha256": hashlib.sha256(OLD_PORTRAIT).hexdigest(), "width": 4, "height": 5,
                          "isPrimary": False, "sourcePath": "/old-portrait.png", "fetchedAt": "2026-07-01T09:05:00Z"},
                         {"kind": "profile", "contentType": "image/png", "base64": base64.b64encode(NEW_PORTRAIT).decode(),
                          "sha256": "sha256:" + hashlib.sha256(NEW_PORTRAIT).hexdigest(), "width": 6, "height": 7,
                          "isPrimary": True, "sourcePath": "/new-portrait.png", "fetchedAt": "2026-09-30T08:00:01Z"}]}
    entry.update(changes)
    return entry


def full_export(share, trailer=False, **changes):
    """fake_export's catalog with its people list in full, the item's own freshness with it, and an
    export taken after all of it; with trailer, the downloaded trailer too."""
    export, media, packages, iid, _ = fake_export(share, trailer=trailer)
    e = jload(export)
    e["exportedAt"] = "2026-10-01T12:00:00Z"
    e["items"][0].update(tmdbFetchedAt="2026-08-01T08:59:00Z", tmdbChangedAt="2026-07-30")
    e["people"] = [full_person(**changes), {"id": "77777777-6666-4555-8444-333333333333", "name": "Credited Nowhere"}]
    jwrite(export, e)
    return export, media, packages, iid


def portrait(data, fetched, ref, primary=False):
    """The image entry person.json holds for one of full_person's portraits."""
    digest = hashlib.sha256(data).hexdigest()
    return {"kind": "profile", **({"primary": True} if primary else {}), "file": digest + ".png",
            "sha256": "sha256:" + digest, "contentType": "image/png", "sizeBytes": len(data),
            "width": int.from_bytes(data[16:20], "big"), "height": int.from_bytes(data[20:24], "big"),
            "language": None, "sourceUrl": None, "fetchedAt": fetched,
            "origin": {"source": "tmdb", "ref": ref, "fetchedAt": fetched}}


def test_people_in_full(t):
    """The people list the catalog exports, every field of it, into person.json — and what is not
    there, or not right, stays out of the record rather than being guessed."""
    other = "77777777-6666-4555-8444-333333333333"

    def person_doc(out, pid):
        p = os.path.join(out, "people", pid[:2], pid, "person.json")
        return jload(p) if os.path.isfile(p) else {}

    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid = full_export(os.path.join(tmp, "share"))
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        t.ok("an export with its people list in full becomes a tree", code == 0, text)
        t.eq("every field the people list carries becomes the person's, under the name person.json gives it",
             person_doc(out, DIRECTOR),
             {"schema": "zaentrum.library.person/2", "personId": DIRECTOR, "asOf": "2026-10-01T12:00:00Z",
              "projectedBy": "library-v2-from-catalog", "databaseUpdatedAt": "2026-09-30T08:00:05Z",
              "sources": {"tmdb": {"fetchedAt": "2026-09-30T08:00:00Z", "changedAt": "2026-09-29"}},
              "name": "A Director", "sortName": "Director, A", "alsoKnownAs": ["A. D.", "Ann Director"],
              "birthDate": "1970-01-02", "deathDate": "2026-09-28", "birthPlace": "Example Town",
              "knownForDepartment": "Directing",
              "biography": {"en": "Directs examples.", "de": "Führt Beispiele vor."},
              "externalIds": {"tmdbPerson": "42", "imdb": "nm0000042"},
              "images": [portrait(OLD_PORTRAIT, "2026-07-01T09:05:00Z", "/old-portrait.png"),
                         portrait(NEW_PORTRAIT, "2026-09-30T08:00:01Z", "/new-portrait.png", primary=True)],
              "curation": {"metadataLocked": False, "lockedFields": ["biography"], "notes": None},
              "fieldOrigins": {"name": "tmdb", "birthDate": "tmdb", "deathDate": "tmdb", "biography": "manual"}})
        folder = os.path.join(out, "people", DIRECTOR[:2], DIRECTOR)
        t.ok("each portrait is beside it, named by its own content",
             all(os.path.isfile(os.path.join(folder, i["file"])) for i in person_doc(out, DIRECTOR)["images"]))
        meta = jload(os.path.join(out, "movies", iid[:2], iid, "metadata.json"))
        t.eq("the item's projection says which state of its row it reflects, and when TMDB was last asked",
             (meta.get("databaseUpdatedAt"), meta.get("sources")),
             ("2026-08-01T09:00:00Z", {"tmdb": {"fetchedAt": "2026-08-01T08:59:00Z", "changedAt": "2026-07-30"}}))
        t.eq("its image, which the row says nothing more of, came from the catalog and is not marked primary",
             [({k: v for k, v in i["origin"].items()}, "primary" in i) for i in meta["images"]],
             [({"source": "legacy-catalog", "fetchedAt": "2026-07-01T09:05:00Z"}, False)])
        t.eq("a person the list holds by id and name alone is a record with nothing else in it",
             {k: v for k, v in person_doc(out, other).items() if k not in ("schema", "personId", "asOf", "projectedBy")},
             {"name": "Credited Nowhere", "sortName": None, "alsoKnownAs": [], "birthDate": None, "deathDate": None,
              "birthPlace": None, "knownForDepartment": None, "biography": {}, "externalIds": {}, "images": [],
              "curation": {"metadataLocked": False, "lockedFields": [], "notes": None},
              "fieldOrigins": {"name": "legacy-catalog"}})
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", out)
            t.ok("the tree passes validate-library-v2.py, the full person and the bare one alike",
                 code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("the tree passes validate-library-v2.py", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--checksums", out)
        t.ok("and the media check", code == 0 and "'people': 2" in mtext, mtext)

        # ---- the rebuild gives all of it back, and --compare compares all of it
        _, built = rows_of(out, "--text-language", "und")
        row = next((p for p in built["people"] if p["id"] == DIRECTOR), {})
        t.eq("the rebuild restores every field the people list carried into the person's row",
             {k: v for k, v in row.items() if k != "artwork"},
             {"id": DIRECTOR, "name": "A Director", "sortName": "Director, A", "alsoKnownAs": ["A. D.", "Ann Director"],
              "birthDate": "1970-01-02", "deathDate": "2026-09-28", "birthPlace": "Example Town",
              "knownForDepartment": "Directing", "biography": {"en": "Directs examples.", "de": "Führt Beispiele vor."},
              "externalIds": {"tmdbPerson": "42", "imdb": "nm0000042"}, "metadataLocked": False,
              "lockedFields": ["biography"],
              "fieldOrigins": {"name": "tmdb", "birthDate": "tmdb", "deathDate": "tmdb", "biography": "manual"},
              "tmdbFetchedAt": "2026-09-30T08:00:00Z", "tmdbChangedAt": "2026-09-29", "modifiedAt": "2026-09-30T08:00:05Z"})
        t.eq("and each portrait: its bytes by their hash, size and dimensions, whether it is primary, TMDB's path, "
             "when it was fetched",
             [{k: a.get(k) for k in ("kind", "contentType", "sha256", "sizeBytes", "width", "height", "isPrimary",
                                     "sourcePath", "fetchedAt")} for a in row.get("artwork") or []],
             [{"kind": "profile", "contentType": "image/png", "sha256": "sha256:" + hashlib.sha256(data).hexdigest(),
               "sizeBytes": len(data), "width": w, "height": h, "isPrimary": primary, "sourcePath": ref,
               "fetchedAt": fetched}
              for data, w, h, primary, ref, fetched in ((OLD_PORTRAIT, 4, 5, False, "/old-portrait.png", "2026-07-01T09:05:00Z"),
                                                        (NEW_PORTRAIT, 6, 7, True, "/new-portrait.png", "2026-09-30T08:00:01Z"))])
        item_row = rows_of(out, "--text-language", "und")[0][iid]
        t.eq("and the item's row the state it reflects and its TMDB freshness",
             (item_row["modifiedAt"], item_row["tmdbFetchedAt"], item_row["tmdbChangedAt"]),
             ("2026-08-01T09:00:00Z", "2026-08-01T08:59:00Z", "2026-07-30"))
        ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
        code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("the tree agrees with the export it came from, every field and every projection's freshness compared",
             code == 0 and "the tree and the database agree" in ctext and "freshness unknown" not in ctext, ctext)

        pristine = jload(export)

        def changed(change):
            """--compare of the tree against the export with the person's row changed, and nothing
            projected again."""
            e = json.loads(json.dumps(pristine))
            change(e["people"][0])
            path = os.path.join(tmp, "changed.json")
            jwrite(path, e)
            return run(REBUILD, out, "--compare", path, "--text-language", "und", "--ignore-fields", ignore)

        def portrait_row(i, **fields):
            return lambda p: p["artwork"][i].update(fields)

        for what, change, phrase in (
                ("the name", lambda p: p.update(name="Ann Director"), "people.name: 1 difference"),
                ("the name it sorts under", lambda p: p.update(sortName="Director, Ann"), "people.sortName: 1 difference"),
                ("another name", lambda p: p.update(alsoKnownAs=["A. D."]), "people.alsoKnownAs: 1 difference"),
                ("the birth date", lambda p: p.update(birthDate="1970-01-03"), "people.birthDate: 1 difference"),
                ("the death date", lambda p: p.update(deathDate=None), "people.deathDate: 1 difference"),
                ("the birthplace", lambda p: p.update(birthPlace="Another Town"), "people.birthPlace: 1 difference"),
                ("the department", lambda p: p.update(knownForDepartment="Writing"), "people.knownForDepartment: 1 difference"),
                ("the biography", lambda p: p.update(biography={"en": "Directs examples."}), "people.biography: 1 difference"),
                ("a reference id", lambda p: p["externalIds"].update(tmdbPerson="43"), "people.externalIds: 1 difference"),
                ("the lock", lambda p: p.update(metadataLocked=True), "people.metadataLocked: 1 difference"),
                ("the locked fields", lambda p: p.update(lockedFields=["biography", "name"]), "people.lockedFields: 1 difference"),
                ("where a field came from", lambda p: p["fieldOrigins"].update(name="manual"), "people.fieldOrigins: 1 difference"),
                ("which portrait is primary", lambda p: (portrait_row(0, isPrimary=True)(p), portrait_row(1, isPrimary=False)(p)),
                 "people.artwork.isPrimary: 2 difference"),
                ("the path TMDB lists a portrait under", portrait_row(1, sourcePath="/newer.png"), "people.artwork.sourcePath: 1 difference"),
                ("a portrait's width", portrait_row(1, width=60), "people.artwork.width: 1 difference"),
                ("a portrait's height", portrait_row(1, height=70), "people.artwork.height: 1 difference"),
                ("when a portrait was fetched", portrait_row(1, fetchedAt="2026-09-30T08:30:00Z"), "people.artwork.fetchedAt: 1 difference"),
                ("a portrait's type", portrait_row(1, contentType="image/jpeg"), "people.artwork.contentType: 1 difference"),
                # an image is one kind of its bytes: of another kind, it is another image
                ("a portrait's kind", portrait_row(1, kind="poster"), "people.artwork: 2 difference"),
                ("a portrait's bytes", portrait_row(1, base64=base64.b64encode(png(8, 9)).decode(), sha256=None),
                 "people.artwork: 2 difference"),
                ("the row, modified since", lambda p: p.update(modifiedAt="2026-09-30T09:00:00Z"),
                 "people: stale projection — the database changed after it was projected")):
            code, ctext = changed(change)
            t.ok(f"--compare catches the database changing {what}", code == 1 and phrase in ctext, ctext)
        # asking again moves when the catalog last asked and what it last saw change, and nothing of the
        # person: the row is not modified, its projection not written again, and that is no difference
        code, ctext = changed(lambda p: p.update(tmdbFetchedAt="2026-09-30T09:00:00Z", tmdbChangedAt="2026-09-30"))
        t.ok("--compare does not hold a person's projection to when the catalog last asked about them",
             code == 0 and "the tree and the database agree" in ctext, ctext)

        # ---- what the export says that a record cannot hold, or that its bytes contradict
        e = jload(export)
        e["items"][0].update(tmdbFetchedAt=None)
        e["people"][0] = full_person(
            modifiedAt="last tuesday", tmdbFetchedAt=None, fieldOrigins={"name": "tmdb", "biography": "wikipedia"},
            artwork=[dict(a, isPrimary=True, contentType="image/jpeg", width=99) if i == 0 else a
                     for i, a in enumerate(full_person()["artwork"])] +
                    [dict(full_person()["artwork"][0], sha256="0" * 64, isPrimary=False)])
        jwrite(export, e)
        code, text = run(FROM_CATALOG, "--export", export, "--out", out, "--people-only")
        doc = person_doc(out, DIRECTOR)
        t.ok("a modifiedAt that is not a moment is dropped with a note, and the record does not say which state it is",
             code == 0 and "modifiedAt 'last tuesday' is not a moment, dropped" in text and "databaseUpdatedAt" not in doc, text)
        t.ok("a TMDB change date without the fetch it belongs to is not recorded, and the run says so",
             "sources" not in doc and "tmdbChangedAt 2026-09-29 without a tmdbFetchedAt is not recorded" in text, text)
        t.ok("an origin of a field a record cannot name is dropped with a note, the rest kept as the database has them",
             doc["fieldOrigins"] == {"name": "tmdb"} and "'wikipedia', which a record cannot name" in text, text)
        t.eq("two primary portraits: the first the export lists stays primary, and the second is not",
             [i.get("primary", False) for i in doc["images"]], [True, False])
        t.ok("and the run says which", "a second primary profile" in text, text)
        t.ok("the bytes decide what an image is, whatever the row says, and the run says where they disagree",
             doc["images"][0]["contentType"] == "image/png" and doc["images"][0]["width"] == 4
             and "says contentType 'image/jpeg', width 99 where its bytes say 'image/png', 4" in text, text)
        t.ok("an entry whose bytes are another's of its kind is that image, listed once, and the run says so",
             len(doc["images"]) == 2 and "profile artwork is byte-identical to another profile, listed once" in text, text)
        if have_jsonschema():
            code, vtext = run(VALIDATOR, out)
            t.ok("and what is written is still a valid record", code == 0, vtext)

        e["people"][0] = full_person(artwork=[dict(full_person()["artwork"][1], sha256="1" * 64)])
        jwrite(export, e)
        code, text = run(FROM_CATALOG, "--export", export, "--out", out, "--people-only")
        t.ok("a hash the row records that its bytes do not have is said, and the record names the bytes",
             code == 0 and "is not the hash of its bytes" in text
             and person_doc(out, DIRECTOR)["images"][0]["file"] == hashlib.sha256(NEW_PORTRAIT).hexdigest() + ".png", text)
        t.ok("and the portrait the new projection no longer names is removed with it",
             not os.path.exists(os.path.join(folder, hashlib.sha256(OLD_PORTRAIT).hexdigest() + ".png")))

    # ---- a person record goes stale — a death, a new photo — and projecting again makes it current
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid = full_export(os.path.join(tmp, "share"))
        e = jload(export)
        e["people"][0] = full_person(deathDate=None, tmdbChangedAt="2026-06-30", tmdbFetchedAt="2026-07-01T09:05:00Z",
                                     modifiedAt="2026-07-01T09:05:30Z",
                                     artwork=[dict(full_person()["artwork"][0], isPrimary=True)])
        jwrite(export, e)
        out = os.path.join(tmp, "library")
        run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
        code, text = run(REBUILD, out, "--compare", export, "--ignore-fields", ignore)
        t.ok("a person projected while alive agrees with the database of then", code == 0, text)
        e["people"][0] = full_person()
        jwrite(export, e)
        code, text = run(REBUILD, out, "--compare", export, "--ignore-fields", ignore)
        t.ok("once the database records the death and takes a new portrait, the record is a stale projection",
             code == 1 and report_section(text, "people: stale projection") == [DIRECTOR]
             and "the row was modified 2026-09-30T08:00:05Z, after the 2026-07-01T09:05:30Z this projection reflects" in text
             and "people.deathDate: 1 difference(s)" in text, text)
        items_before = stamps(os.path.join(out, "movies"))
        code, text = run(FROM_CATALOG, "--export", export, "--out", out, "--people-only")
        code, text = run(REBUILD, out, "--compare", export, "--ignore-fields", ignore)
        t.ok("projected again, it is current: the compare agrees, and no item record was written",
             code == 0 and "the tree and the database agree" in text and stamps(os.path.join(out, "movies")) == items_before,
             text)


# ---------------------------------------------------------------- projecting again, and nothing else
def is_projection(rel):
    """Whether a path under a library root is a projection or an image one lists — a metadata.json, a
    file in an item's metadata/, anything under people/ — rather than a record written once or the
    bytes one describes."""
    parts = rel.split(os.sep)
    return parts[0] == "people" or parts[-1] == "metadata.json" or (len(parts) > 1 and parts[-2] == "metadata")


def records_of(root):
    """Every file under root that is not a projection — every record written once, every checksums
    file, every byte a record describes — by its hash, size and modification time: a file written
    again, even with the same bytes, has a new time."""
    out = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(base, f)
            if not is_projection(os.path.relpath(p, root)):
                st = os.stat(p)
                out[os.path.relpath(p, root)] = (digest(p), st.st_size, st.st_mtime_ns)
    return out


def projections_of(root):
    """Every projection and every image one lists under root, by its bytes and modification time."""
    out = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(base, f)
            if is_projection(os.path.relpath(p, root)):
                out[os.path.relpath(p, root)] = (open(p, "rb").read(), os.stat(p).st_mtime_ns)
    return out


def export_of(tree):
    """The export of a database whose rows are the ones a tree rebuilds to, as the catalog prints it:
    every image with its bytes."""
    _, doc = rows_of(tree)
    folders = {jload(p)["itemId"]: os.path.dirname(p) for p in glob.glob(os.path.join(tree, "**", "item.json"), recursive=True)}
    for row in doc["items"]:
        for a in row["artwork"]:
            a["base64"] = base64.b64encode(open(os.path.join(folders[row["id"]], a["file"]), "rb").read()).decode()
    for p in doc["people"]:
        for a in p["artwork"]:
            a["base64"] = base64.b64encode(open(os.path.join(tree, "people", p["id"][:2], p["id"], a["file"]), "rb")
                                           .read()).decode()
    return {"exportedAt": "2026-10-02T08:00:00Z", "items": doc["items"], "people": doc["people"], "deletedItems": []}


def test_projections_only(t):
    """--projections-only writes the projections of what a tree holds from the export, and touches no
    record: a stale projection --compare reports is gone after one run, and every record keeps the
    bytes and the time it had."""
    ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid = full_export(os.path.join(tmp, "share"), trailer=True)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        records, built = records_of(out), projections_of(out)
        t.ok("a tree built in full holds records of every kind beside its projections",
             code == 0 and all(any(k in r for r in records) for k in ("item.json", "/sources/", "/versions/", "/extras/",
                                                                       "checksums.sha256", ".complete"))
             and any(r.endswith("metadata.json") for r in built) and any(r.endswith("person.json") for r in built), text)
        code, text = run(FROM_CATALOG, "--export", export, "--out", out, "--projections-only")
        t.ok("--projections-only needs neither the package store nor the originals", code == 0, text)
        t.eq("and changes no byte of any record, nor touches one: each has the hash, size and time it had",
             records_of(out), records)
        t.eq("from the export the tree was built from, it writes the projections the build wrote, byte for byte",
             {k: v[0] for k, v in projections_of(out).items()}, {k: v[0] for k, v in built.items()})
        t.ok("and leaves every image already there as it is: an image is written once",
             all(projections_of(out)[k][1] == v[1] for k, v in built.items() if not k.endswith(".json")))
        t.ok("each projection goes through a temporary file and a rename, and none is left behind",
             not glob.glob(os.path.join(out, "**", "*.tmp"), recursive=True))

        # ---- the database changes, the projections go stale, and one run makes them current
        e = jload(export)
        e["exportedAt"] = "2026-10-02T08:00:00Z"
        e["items"][0].update(modifiedAt="2026-10-01T09:00:00Z", title="Example Film (Restored)", tagline="Restored.",
                             artwork=[{"kind": "poster", "contentType": "image/png", "fetchedAt": "2026-10-01T08:59:00Z",
                                       "base64": base64.b64encode(png(5, 5)).decode()}],
                             # matched again: the reference ids are others now
                             externalIds=[{"source": "tmdb", "externalId": "1234"},
                                          {"source": "imdb", "externalId": "tt8888888"}])
        e["people"][0] = full_person(modifiedAt="2026-10-01T09:00:00Z", biography={"en": "Directed examples."},
                                     artwork=[full_person()["artwork"][1]])
        changed = os.path.join(tmp, "changed.json")
        jwrite(changed, e)
        code, text = run(REBUILD, out, "--compare", changed, "--ignore-fields", ignore)
        t.ok("after the database changed, --compare reports the item's projection and the person's stale",
             code == 1 and report_section(text, "stale projection") == [iid]
             and report_section(text, "people: stale projection") == [DIRECTOR], text)
        dropped = os.path.join(out, "people", DIRECTOR[:2], DIRECTOR, hashlib.sha256(OLD_PORTRAIT).hexdigest() + ".png")
        poster = os.path.join(out, "movies", iid[:2], iid, "metadata", hashlib.sha256(png(2, 3)).hexdigest() + ".png")
        t.ok("(the item's poster before the change is in its metadata/)", os.path.isfile(poster))
        code, text = run_piped(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only")
        t.ok("--projections-only runs piped into a pod's Python", code == 0, text)
        code, ctext = run(REBUILD, out, "--compare", changed, "--ignore-fields", ignore)
        t.ok("one run later no projection is stale, and the tree agrees with the database",
             code == 0 and "the tree and the database agree" in ctext and "stale projection" not in ctext, ctext)
        t.eq("and still no record has changed", records_of(out), records)
        item_dir = os.path.join(out, "movies", iid[:2], iid)
        rebuilt, _ = rows_of(out, "--text-language", "und")
        t.eq("the projection holds the reference ids the item has now, and item.json the ones it was created with",
             (jload(os.path.join(item_dir, "metadata.json"))["externalIds"],
              jload(os.path.join(item_dir, "item.json"))["externalIds"],
              [x["externalId"] for x in rebuilt[iid]["externalIds"] if x["source"] == "imdb"]),
             ({"tmdbMovie": "1234", "imdb": "tt8888888"}, {"tmdbMovie": "1234", "imdb": "tt9999999"}, ["tt8888888"]))
        t.ok("a portrait the new projection no longer lists is left where it was, for the sweep, and so is a poster",
             os.path.isfile(dropped) and os.path.isfile(poster))
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", out)
            t.ok("the tree it leaves is a valid record, the image and the portrait it dropped notes",
                 code == 0 and "person.json no longer lists" in vtext and "metadata.json no longer lists" in vtext, vtext)
        else:
            t.skip("the tree it leaves is a valid record", "jsonschema is not importable here")
        code, stext = run(SWEEP, out, "--export", changed, "--grace", "0")
        t.ok("and the sweep is what collects them", dropped in swept(stext, out) and poster in swept(stext, out), stext)

        # ---- a projection is replaced whole, a second run writes the same, a dry run writes nothing
        meta = os.path.join(out, "movies", iid[:2], iid, "metadata.json")
        jwrite(meta, dict(jload(meta), junk="a key no export holds"))
        run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only")
        t.ok("a projection is replaced whole, never merged: what the export does not hold is gone", "junk" not in jload(meta))
        before = projections_of(out)
        run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only")
        t.eq("a second run writes the same projections", {k: v[0] for k, v in projections_of(out).items()},
             {k: v[0] for k, v in before.items()})
        e["items"][0].update(title="Example Film (Dry)")
        jwrite(changed, e)
        snapshot = stamps(out)
        code, text = run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only", "--dry-run")
        t.ok("a dry run writes nothing", code == 0 and stamps(out) == snapshot, text)

        # ---- what the tree does not hold is not created
        e["items"].append({"id": "22222222-3333-4444-8555-666666666666", "type": "movie", "title": "Not On Storage",
                           "createdAt": "2026-10-01T09:00:00Z"})
        e["people"].append({"id": "33333333-4444-4555-8666-777777777777", "name": "Not On Storage Either"})
        jwrite(changed, e)
        code, text = run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only")
        t.ok("an item the tree does not hold is skipped with a note, and no folder is made for it",
             code == 0 and "22222222-3333-4444-8555-666666666666: has no folder on storage" in text
             and not os.path.exists(os.path.join(out, "movies", "22")), text)
        t.ok("and so is a person", "33333333-4444-4555-8666-777777777777: has no folder on storage" in text
             and not os.path.exists(os.path.join(out, "people", "33")), text)

        # ---- the version that plays by default: the projection's, while it is there; else the build's
        primary = jload(meta)["library"]["primaryVersionId"]
        undecided = lambda: jwrite(meta, dict(jload(meta), library={k: v for k, v in jload(meta)["library"].items()
                                                                     if k != "primaryVersionId"}))
        for given in ((), ("--packages", packages)):
            undecided()
            run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only", *given)
            t.eq("a projection that names no default version gets the one the build derived from the export's packages"
                 + (", the store given" if given else ", the store not given"),
                 jload(meta)["library"].get("primaryVersionId"), primary)
        e["items"][0]["playbackAssets"][1]["path"] = "/elsewhere/stores/manifest.json"
        jwrite(changed, e)
        run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only")
        t.eq("and one whose packages the export now names otherwise keeps the one the projection named",
             jload(meta)["library"].get("primaryVersionId"), primary)
        write_event(os.path.dirname(meta), {"schema": "zaentrum.library.event/2", "eventId": str(uuid.uuid4()),
                                           "at": "2026-10-01T10:00:00Z", "by": "test", "kind": "version-removed",
                                           "versionId": primary})
        records = records_of(out)
        run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only")
        t.ok("a version an event removed is not one a projection names", "primaryVersionId" not in jload(meta)["library"])
        t.eq("and the event, a record like any other, is left as it is", records_of(out), records)
        if have_jsonschema():
            code, vtext = run(VALIDATOR, out)
            t.ok("so the projection is valid", code == 0, vtext)

        code, text = run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only", "--people-only")
        t.ok("--projections-only and --people-only exclude each other", code != 0 and "exclude each other" in text, text)

    # ---- the example tree: every kind of record there is, and none of them touched
    with tempfile.TemporaryDirectory() as tmp:
        tree = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, tree)
        export = os.path.join(tmp, "catalog.json")
        jwrite(export, export_of(tree))
        records = records_of(tree)
        code, text = run(FROM_CATALOG, "--export", export, "--out", tree, "--projections-only", "--text-language", "en")
        t.ok("on the example tree — removed versions, a deleted original, a superseded package, extras, a retired "
             "extra, episodes — it projects every item and person",
             code == 0 and f"'items': {len(glob.glob(os.path.join(tree, '**', 'item.json'), recursive=True))}" in text
             and "'people': 3" in text, text)
        t.eq("and changes no byte of any of its records, nor touches one", records_of(tree), records)
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", tree)
            t.ok("and leaves a valid record", code == 0, vtext)

    # ---- the catalog corrects a mismatched title: a person credited wrongly is deleted, and swept once the
    # title is projected again
    with tempfile.TemporaryDirectory() as tmp:
        wrong = "44444444-5555-4666-8777-888888888888"
        export, media, packages, iid = full_export(os.path.join(tmp, "share"))
        e = jload(export)
        e["items"][0]["people"].append({"personId": wrong, "name": "Wrongly Credited", "role": "actor"})
        e["people"].append({"id": wrong, "name": "Wrongly Credited", "modifiedAt": "2026-09-01T10:00:00Z"})
        jwrite(export, e)
        out = os.path.join(tmp, "library")
        run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        folder = os.path.join(out, "people", wrong[:2], wrong)
        e["exportedAt"] = "2026-10-02T08:00:00Z"
        e["items"][0]["people"] = [c for c in e["items"][0]["people"] if c["personId"] != wrong]
        e["items"][0]["modifiedAt"] = "2026-10-02T05:00:00Z"
        e["people"] = [p for p in e["people"] if p["id"] != wrong]
        e["deletedItems"] = [{"id": wrong, "type": "person", "deletedAt": "2026-10-02T06:00:00Z", "deletedBy": "catalog"}]
        fixed = os.path.join(tmp, "fixed.json")
        jwrite(fixed, e)
        aged(out)
        code, text = run(SWEEP, out, "--export", fixed, "--grace", "0")
        t.ok("a deleted person the title's stale projection still credits is kept by the sweep",
             folder not in swept(text, out) and "still credits them" in text, text)
        code, text = run(REBUILD, out, "--compare", fixed, "--ignore-fields", ignore)
        t.ok("and --compare says why: they are an orphan, the title's projection stale",
             report_section(text, "people: orphan") == [wrong] and report_section(text, "stale projection") == [iid]
             and "still credits them" in text, text)
        run(FROM_CATALOG, "--export", fixed, "--out", out, "--projections-only")
        code, text = run(SWEEP, out, "--export", fixed, "--grace", "0", "--apply")
        t.ok("once the title is projected again, the sweep takes them", code == 0 and not os.path.exists(folder), text)
        code, text = run(REBUILD, out, "--compare", fixed, "--ignore-fields", ignore)
        t.ok("and the tree agrees with the database", code == 0 and "the tree and the database agree" in text, text)


# ---------------------------------------------------------------- upgrading a tree in place
def test_marks(t):
    """metadata.json holds a movie's or an episode's marks as the database holds them — its chapters with
    their ordinals, its detected ranges as a version keeps them — and the rebuild takes them from there,
    so a change of them after the version was written follows the database at the next projection: the
    version's version.json, written once, keeps the marks it was made with. A projection from before it
    held marks leaves the rebuild the version's."""
    ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"))
        e = jload(export)
        # chapters out of order, with a gap in their ordinals and one without; ranges out of order
        e["items"][0]["chapters"] = [{"startMs": 300000, "endMs": 600000, "title": "Two", "ordinal": 3},
                                     {"startMs": 100000, "endMs": 300000, "title": "One", "ordinal": 1},
                                     {"startMs": 0, "endMs": 100000, "title": None, "ordinal": None}]
        e["items"][0]["segments"] = [{"kind": "credits", "startMs": 580000, "endMs": 600000, "source": "blackframe",
                                      "confidence": 0.8, "label": "black 20.0s"},
                                     {"kind": "intro", "startMs": 0, "endMs": 30000, "source": "chromaprint",
                                      "confidence": 0.99, "label": "chromaprint x4"}]
        jwrite(export, e)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        d = os.path.join(out, "movies", iid[:2], iid)
        meta = jload(os.path.join(d, "metadata.json"))
        t.eq("metadata.json holds the film's marks as the database holds them, in the order of the timeline: the "
             "chapters each with its ordinal, a gap in them and none kept as they are; the ranges as a version keeps them",
             meta.get("marks"),
             {"chapters": [{"startMs": 0, "endMs": 100000, "title": None, "ordinal": None},
                           {"startMs": 100000, "endMs": 300000, "title": "One", "ordinal": 1},
                           {"startMs": 300000, "endMs": 600000, "title": "Two", "ordinal": 3}],
              "segments": [{"kind": "intro", "startMs": 0, "endMs": 30000, "detector": "chromaprint", "confidence": 0.99,
                            "label": "chromaprint x4"},
                           {"kind": "credits", "startMs": 580000, "endMs": 600000, "detector": "blackframe",
                            "confidence": 0.8, "label": "black 20.0s"}]})
        t.eq("it follows the videos, before the curation", list(meta)[list(meta).index("videos") + 1], "marks")
        version = glob.glob(os.path.join(d, "versions", "*", "version.json"))[0]
        written = open(version, "rb").read()
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", out)
            t.ok("the validator accepts it", code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("the validator accepts it", "jsonschema is not importable here")
        rows, _ = rows_of(out, "--text-language", "und")
        t.eq("the rebuild gives the chapters back with the ordinals the database gave them",
             [(c["startMs"], c["ordinal"]) for c in rows[iid]["chapters"]], [(0, None), (100000, 1), (300000, 3)])
        code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("and --compare of the film is clean", code == 0 and "the tree and the database agree" in ctext, ctext)

        # ---- a detector runs again after the version was written: the database's ranges are others,
        # and the row's modifiedAt does not say so
        e["items"][0]["segments"] = [{"kind": "intro", "startMs": 3996, "endMs": 19063, "source": "silence",
                                      "confidence": 0.4, "label": "silence 15.1s"},
                                     {"kind": "credits", "startMs": 575258, "endMs": 600000, "source": "tidb",
                                      "confidence": 0.99, "label": "black 24.7s"}]
        changed = os.path.join(tmp, "changed.json")
        jwrite(changed, e)
        code, ctext = run(REBUILD, out, "--compare", changed, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("--compare reports the ranges the tree does not carry yet", code == 1 and "segments: 4 difference(s)" in ctext,
             ctext)
        code, text = run(FROM_CATALOG, "--export", changed, "--out", out, "--projections-only")
        code, ctext = run(REBUILD, out, "--compare", changed, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("projected again, the tree carries them and agrees with the database",
             code == 0 and "the tree and the database agree" in ctext, ctext)
        t.eq("and the version's record keeps the marks it was made with, byte for byte", open(version, "rb").read(),
             written)

        # ---- a projection from before it held marks: the version's are the rebuild's
        mp = os.path.join(d, "metadata.json")
        jwrite(mp, {k: v for k, v in jload(mp).items() if k != "marks"})
        code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("a projection without marks leaves the rebuild the marks of the version that plays: the ones it was made "
             "with, against which the export it was made from agrees but for the ordinal the version does not keep",
             code == 1 and "chapters.ordinal: 2 difference(s)" in ctext and "segments:" not in ctext, ctext)
        code, ctext = run(REBUILD, out, "--compare", changed, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("and against the changed export it reports the ranges again", code == 1 and "segments: 4 difference(s)" in ctext,
             ctext)


def test_text_form(t):
    """--compare compares a text as a record keeps it: a writer of records takes the whitespace around a
    text and a line break out of one that is a line, and keeps no empty one, so a database that holds a
    description followed by a tab, a chapter title after a space, a range's label, a subtitle's label or a
    credited name with a space after it, or a trailer's empty title, agrees with the tree made from it;
    a text that is another still differs."""
    ignore = "id,path,hash,codec,resolution,bitrateKbps,durationMs,sizeBytes"
    with tempfile.TemporaryDirectory() as tmp:
        export, media, packages, iid, _ = fake_export(os.path.join(tmp, "share"))
        e = jload(export)
        row = e["items"][0]
        row["description"] += "\t"
        row["tagline"] = " " + row["tagline"] + "\n\n"
        row["title"] += " "
        row["chapters"][0]["title"] = " One"
        row["segments"][0]["label"] = "black 20.0s "
        row["subtitleAssets"][0]["label"] = "German "
        row["trailers"][0]["title"] = ""
        row["people"][0]["name"] = "A Director "
        jwrite(export, e)
        # the subtitle's label is its package's, which the catalog's row took over
        mp = os.path.join(packages, "movies", iid[:2], iid, "manifest.json")
        m = jload(mp)
        m["subtitles"][0]["title"] = "German "
        jwrite(mp, m)
        out = os.path.join(tmp, "library")
        code, text = run(FROM_CATALOG, "--export", export, "--packages", packages, "--media", media, "--out", out)
        meta = jload(os.path.join(out, "movies", iid[:2], iid, "metadata.json"))
        t.ok("(the tree keeps the texts as a record keeps them)",
             code == 0 and meta["titles"]["localized"]["und"]["overview"] == "A film that stands in for a real one."
             and meta["videos"][0]["name"] is None and meta["credits"][0]["name"] == "A Director", text)
        code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("a database holding them with the whitespace around them agrees with the tree made from it",
             code == 0 and "the tree and the database agree" in ctext, ctext)
        row["description"] = "Another film."
        row["chapters"][0]["title"] = "Uno"
        jwrite(export, e)
        code, ctext = run(REBUILD, out, "--compare", export, "--text-language", "und", "--ignore-fields", ignore)
        t.ok("a text that is another still differs",
             code == 1 and "description: 1 difference(s)" in ctext and "chapters.title: 1 difference(s)" in ctext, ctext)


def downgrade(root):
    """Turn a tree in today's layout into the one before 2026-10-02 (b), as the live trees are:
    no item checksums, sources/<id>.json beside sources/<id>/ffprobe.json, events/<stamp>-<kind>.json,
    each version's checksums over the package and its marker, a marker that holds anything, and no
    people/."""
    shutil.rmtree(os.path.join(root, "people"), ignore_errors=True)
    for d in glob.glob(os.path.join(root, "movies", "*", "*")) + glob.glob(os.path.join(root, "series", "*", "*")) + \
            glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*")):
        os.unlink(os.path.join(d, "checksums.sha256"))
        for sp in glob.glob(os.path.join(d, "sources", "*", "source.json")):
            folder = os.path.dirname(sp)
            shutil.move(sp, folder + ".json")
            os.unlink(os.path.join(folder, "checksums.sha256"))
            if not os.listdir(folder):
                os.rmdir(folder)
        for ep in glob.glob(os.path.join(d, "events", "*", "event.json")):
            folder = os.path.dirname(ep)
            stamp, _, kind = os.path.basename(folder).split("-", 2)
            shutil.move(ep, os.path.join(d, "events", f"{stamp}-{kind}.json"))
            shutil.rmtree(folder)
        for vp in glob.glob(os.path.join(d, "versions", "*")):
            if not os.path.isfile(os.path.join(vp, ".complete")):
                continue
            with open(os.path.join(vp, ".complete"), "w") as f:
                f.write("packager example 2026-09-18\n")
            relisted = [n for n in listing(vp) if n != "version.json"] + [".complete"]
            write_sums(vp, relisted)
            p = os.path.join(vp, "package.json")
            jwrite(p, dict(jload(p), checksums=dict(jload(p)["checksums"],
                                                    sha256="sha256:" + digest(os.path.join(vp, "checksums.sha256")),
                                                    files=len(relisted),
                                                    bytes=sum(os.path.getsize(os.path.join(vp, n)) for n in relisted))))


def test_upgrade(t):
    def records(root):
        """Every JSON record by where it belongs, whichever layout keeps it there, with its content:
        sources/<id>.json and sources/<id>/source.json are one place, and so are
        events/<stamp>-<kind>.json and events/<stamp>-<eventId8>-<kind>/event.json."""
        out = {}
        for p in glob.glob(os.path.join(root, "**", "*.json"), recursive=True):
            parts = os.path.relpath(p, root).split(os.sep)
            if parts[-1] == "source.json":
                parts = parts[:-1]
            elif parts[-1] == "event.json":
                stamp, _, kind = parts[-2].split("-", 2)
                parts = parts[:-2] + [f"{stamp}-{kind}"]
            elif len(parts) > 1 and parts[-2] in ("sources", "events"):
                parts = parts[:-1] + [parts[-1][:-5]]
            out["/".join(parts)] = jload(p)
        return out

    def fresh(tmp, name="library"):
        root = os.path.join(tmp, name)
        shutil.rmtree(root, ignore_errors=True)
        shutil.copytree(EXAMPLES, root)
        downgrade(root)
        return root

    with tempfile.TemporaryDirectory() as tmp:
        root = fresh(tmp)
        code, text = run(MEDIA_CHECK, root)
        t.ok("a tree in the layout before fails the media check, which names the upgrade",
             code == 1 and "library-v2-upgrade.py" in text, text)
        before, files_before = records(root), stamps(root)
        code, dry = run(UPGRADE, root, "--dry-run")
        t.ok("a dry run says what it would do and changes nothing",
             code == 0 and "would upgrade" in dry and stamps(root) == files_before, dry)
        code, text = run_piped(UPGRADE, root)
        t.ok("the upgrade runs piped into a pod's Python, as the pod runs it", code == 0 and "upgraded" in text, text)
        t.eq("and does what its dry run said it would", [l for l in text.splitlines()[1:] if not l.startswith("  note")],
             [l for l in dry.splitlines()[1:] if not l.startswith("  note")])
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", root)
            t.ok("the upgraded tree passes validate-library-v2.py --check-checksums", code == 0, vtext)
        else:
            t.skip("the upgraded tree passes validate-library-v2.py", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--checksums", root)
        t.ok("and the media check", code == 0, mtext)
        after, files_after = records(root), stamps(root)
        t.eq("every record is where it belongs and is the record it was: item, source, event, version, metadata",
             sorted(k for k, v in before.items() if after.get(k) != v and not k.endswith("package.json")), [])
        t.ok("and package.json differs only in what it records of its checksums",
             all({**v, "checksums": None} == {**after[k], "checksums": None}
                 for k, v in before.items() if k.endswith("package.json")))
        t.ok("no package file and no original was written again",
             all(files_before[k] == files_after[k] for k in files_before
                 if "/hls/" in k or "/subs/" in k or "/trickplay/" in k or k.endswith(".mkv")))
        t.ok("and every extra is exactly as it was: an extra has no earlier layout to upgrade from",
             any("/extras/" in k for k in files_before)
             and {k: v for k, v in files_after.items() if "/extras/" in k} == {k: v for k, v in files_before.items()
                                                                              if "/extras/" in k})
        code, text = run(UPGRADE, root)
        t.ok("a second run changes nothing", code == 0 and "nothing to do" in text and stamps(root) == files_after, text)

        # ---- an interrupted run is finished by the next one, from wherever it stopped
        done = root
        for stopped, written in (("after package.json", ("package.json",)),
                                 ("after the checksums", ("package.json", "checksums.sha256"))):
            half = fresh(tmp, "half")
            vp = sorted(glob.glob(os.path.join(half, "movies", "*", "*", "versions", "*")))[0]
            ref = os.path.join(done, os.path.relpath(vp, half))
            for name in written:
                shutil.copy2(os.path.join(ref, name), os.path.join(vp, name))
            code, text = run(UPGRADE, half)
            t.ok(f"a run stopped {stopped} is finished by the next, to the same bytes",
                 code == 0 and tree_files(vp) == tree_files(ref), text)
        half = fresh(tmp, "half")
        src = sorted(glob.glob(os.path.join(half, "movies", "*", "*", "sources", "*.json")))[0]
        os.makedirs(src[:-5], exist_ok=True)
        shutil.move(src, os.path.join(src[:-5], "source.json"))
        ev = sorted(glob.glob(os.path.join(half, "movies", "*", "*", "events", "*.json")))[0]
        doc = jload(ev)
        folder = os.path.join(os.path.dirname(ev), f"{os.path.basename(ev)[:16]}-{doc['eventId'][:8]}-{doc['kind']}")
        os.makedirs(folder)
        shutil.move(ev, os.path.join(folder, "event.json"))
        code, text = run(UPGRADE, half)
        t.ok("a source and an event a stopped run moved, but did not cover, are covered by the next",
             code == 0 and os.path.isfile(os.path.join(src[:-5], "checksums.sha256"))
             and os.path.isfile(os.path.join(folder, "checksums.sha256")), text)

    # ---- what contradicts the records is reported, and left exactly as it was
    def movie_dir(r):
        return glob.glob(os.path.join(r, "movies", "*", "*"))[0]

    def first_version(r):
        return sorted(glob.glob(os.path.join(movie_dir(r), "versions", "*")))[0]

    def snapshot(paths):
        return {p: (stamps(p) if os.path.isdir(p) else os.stat(p).st_mtime_ns) for p in paths}

    def refused(name, change, phrase):
        with tempfile.TemporaryDirectory() as tmp:
            root = fresh(tmp)
            paths = change(root)
            before = snapshot(paths)
            code, text = run(UPGRADE, root)
            t.ok(f"the upgrade refuses {name}, and leaves it as it was",
                 code == 1 and phrase in text and snapshot(paths) == before, text)

    def unlisted(r):
        vp = first_version(r)
        open(os.path.join(vp, "hls", "v0", "seg-9999.m4s"), "wb").write(b"x")
        return [vp]

    def recorded_otherwise(r):
        vp = first_version(r)
        open(os.path.join(vp, "checksums.sha256"), "a").write(f"{'0' * 64}  hls/extra\n")
        return [vp]

    def version_changed(r):
        vp = first_version(r)
        jwrite(os.path.join(vp, "version.json"), dict(jload(os.path.join(vp, "version.json")), runtimeMs=1))
        relist(vp, [n for n in listing(vp) if n != ".complete"] + ["version.json"])  # the new form, with a stale digest
        jwrite(os.path.join(vp, "version.json"), dict(jload(os.path.join(vp, "version.json")), runtimeMs=2))
        return [vp]

    def probe_contradicted(r):
        probe = sorted(glob.glob(os.path.join(movie_dir(r), "sources", "*", "ffprobe.json")))[0]
        open(probe, "a").write(" ")
        return [os.path.dirname(probe), os.path.dirname(probe) + ".json"]

    def not_its_folder(r):
        jwrite(os.path.join(movie_dir(r), "item.json"), dict(jload(os.path.join(movie_dir(r), "item.json")),
                                                            itemId="00000000-0000-4000-8000-000000000000"))
        return [movie_dir(r)]

    def misnamed_event(r):
        ev = sorted(glob.glob(os.path.join(movie_dir(r), "events", "*-original-deleted.json")))[0]
        shutil.move(ev, ev.replace("20260920T081500Z", "20261231T235959Z"))
        return [ev.replace("20260920T081500Z", "20261231T235959Z")]

    def taken_folder(r):
        src = sorted(glob.glob(os.path.join(movie_dir(r), "sources", "*.json")))[0]
        os.makedirs(src[:-5], exist_ok=True)
        jwrite(os.path.join(src[:-5], "source.json"), dict(jload(src), takenBy="someone else"))
        return [src, src[:-5]]

    def v1_folder(r):
        jwrite(os.path.join(movie_dir(r), "manifest.json"), {"version": 3})
        return [movie_dir(r)]

    refused("a package file its checksums do not list", unlisted, "does not list exactly the package's files")
    refused("checksums that do not match what package.json recorded", recorded_otherwise,
            "matches neither the hash package.json records")
    refused("a version.json changed after its checksums were written", version_changed,
            "does not match the checksum checksums.sha256 recorded for it")
    refused("a probe that contradicts its source record", probe_contradicted, "not the probe its source record hashed")
    refused("an item.json that does not name its folder", not_its_folder, "does not name its folder")
    refused("an event whose name contradicts its moment", misnamed_event, "its name contradicts its moment")
    refused("a source whose folder already holds another record", taken_folder, "already holds another record")
    refused("a v1 item folder", v1_folder, "library-v2-from-v1.py converts it")

    with tempfile.TemporaryDirectory() as tmp:
        root = fresh(tmp)
        rotted = os.path.join(first_version(root), "trickplay", "thumbnails.vtt")
        data = open(rotted, "rb").read()
        with open(rotted, "wb") as f:
            f.write(data[:-1] + (b"X" if data[-1:] != b"X" else b"Y"))
        code, text = run(UPGRADE, root)
        code, mtext = run(MEDIA_CHECK, "--checksums", root)
        t.ok("a package file that changed after it was packaged keeps the digest it was packaged with, "
             "so the media check still catches it", code == 1 and "thumbnails.vtt: does not match its checksum" in mtext,
             mtext)

    with tempfile.TemporaryDirectory() as tmp:
        root = fresh(tmp)
        removed = jload(sorted(glob.glob(os.path.join(movie_dir(root), "events", "*-version-removed.json")))[0])
        vp = os.path.join(movie_dir(root), "versions", removed["versionId"])
        shutil.copytree(first_version(root), vp)
        before = stamps(vp)
        code, text = run(UPGRADE, root)
        t.ok("a version an event removed is not upgraded: its folder is ignored, and the run says so",
             code == 0 and stamps(vp) == before and "removed by an event" in text, text)


# ---------------------------------------------------------------- a tree from before, given neutral names
NAMED_FEATURETTE = "Example Film (2024) - Featurette.mkv"
NAMED_EXTRA = "27aa63f3-5555-4666-8777-999999999999"


def named_tree(root, rec):
    """The golden tree twice over: as the record logic writes it now — an extra keeping its original
    added — and, in place, as it wrote it before 2026-10-08: the source naming its original as it
    arrived and where it came from, the container's title tag kept, its probe verbatim, a copy of the
    subtitle file and of the .nfo under the names they came with, the version keeping the original under
    its own name, the subtitle made from the copy naming it so, and the extras naming their originals
    as they arrived — every chain closed over them as a writer then closed it. Returns (the library, the
    tree as it is written now: {path: bytes}, its sourceId)."""
    item, sid, vid, _ = golden_tree(root, rec)
    library = os.path.join(root, "library")
    xp2 = os.path.join(item, "extras", NAMED_EXTRA)
    os.makedirs(xp2)
    body = b"a featurette that is only an example\n" * 50
    with open(os.path.join(xp2, "original.mkv"), "wb") as f:
        f.write(body)
    fixity = {"qh1": rec.qh1(os.path.join(xp2, "original.mkv"))}
    extra2 = lambda name: rec.json_bytes(rec.extra_record(
        NAMED_EXTRA, created_at=GOLDEN_AT, created_by="test", kind="featurette", title="On Set", original_files=[name],
        originals=[{"name": name, "sizeBytes": len(body), "fixity": fixity}]))
    with open(os.path.join(xp2, "extra.json"), "wb") as f:
        f.write(extra2("original.mkv"))
    write_sums(xp2, ["extra.json", "original.mkv"])
    now = tree_files(library)

    def put(path, data):
        with open(path, "wb") as f:
            f.write(data)

    def chain(folder, record):
        """The chain closed again over a record, from the bottom up, as a writer closes it."""
        names = sorted({n for n in listing(folder)})
        write_sums(folder, names)
        pp = os.path.join(folder, "package.json")
        doc = jload(pp)
        doc["checksums"].update(sha256="sha256:" + digest(os.path.join(folder, "checksums.sha256")), files=len(names),
                                bytes=sum(os.path.getsize(os.path.join(folder, n)) for n in names))
        put(pp, rec.json_bytes(doc))
        close(folder)

    sp = os.path.join(item, "sources", sid)
    doc = jload(os.path.join(sp, "source.json"))
    probe = rec.json_bytes(jload(os.path.join(GOLDEN, "probe.json")))
    old = {}
    for key, value in doc.items():
        old[key] = value
        if key == "file":
            old["origin"] = {"libraryPath": f"Example Film (2024)/{GOLDEN_ORIGINAL}", "takenBy": "import",
                             "folder": "Example Film (2024)"}
    title = jload(os.path.join(GOLDEN, "probe.json"))["format"]["tags"]["title"]
    old["file"] = dict(doc["file"], name=GOLDEN_ORIGINAL)
    old["container"] = dict(doc["container"], title=title, tags={"title": title, **doc["container"]["tags"]})
    nfo = b"<movie><title>Example Film</title></movie>\n"
    old["sidecars"] = [{"file": f"sources/{sid}/{GOLDEN_SIDECAR}", "originalName": GOLDEN_SIDECAR,
                        **{k: v for k, v in doc["sidecars"][0].items() if k != "file"}},
                       {"file": f"sources/{sid}/{GOLDEN_COMPANION}", "originalName": GOLDEN_COMPANION, "kind": "nfo",
                        "format": "nfo", "sizeBytes": len(nfo), "sha256": "sha256:" + hashlib.sha256(nfo).hexdigest()}]
    old["probe"] = dict(doc["probe"], sha256=rec.sha_bytes(probe))
    os.rename(os.path.join(sp, "subtitle-1.de.srt"), os.path.join(sp, GOLDEN_SIDECAR))
    put(os.path.join(sp, GOLDEN_COMPANION), nfo)
    put(os.path.join(sp, "ffprobe.json"), probe)
    put(os.path.join(sp, "source.json"), rec.json_bytes(old))
    write_sums(sp, ["source.json", "ffprobe.json", GOLDEN_SIDECAR, GOLDEN_COMPANION])

    vp = os.path.join(item, "versions", vid)
    os.rename(os.path.join(vp, "original.mkv"), os.path.join(vp, GOLDEN_ORIGINAL))
    put(os.path.join(vp, "version.json"), rec.json_bytes(dict(jload(os.path.join(vp, "version.json")),
                                                              originalFiles=[GOLDEN_ORIGINAL])))
    package = jload(os.path.join(vp, "package.json"))
    for s in package["subtitles"]:
        if s.get("fromSidecar"):
            s["fromSidecar"] = f"sources/{sid}/{GOLDEN_SIDECAR}"
    put(os.path.join(vp, "package.json"), rec.json_bytes(package))
    chain(vp, "version.json")

    xp = os.path.join(item, "extras", GOLDEN_EXTRA)
    x = jload(os.path.join(xp, "extra.json"))
    put(os.path.join(xp, "extra.json"), rec.json_bytes(dict(x, packagedFrom=[dict(x["packagedFrom"][0], name="trailer.mov")])))
    chain(xp, "extra.json")
    os.rename(os.path.join(xp2, "original.mkv"), os.path.join(xp2, NAMED_FEATURETTE))
    put(os.path.join(xp2, "extra.json"), extra2(NAMED_FEATURETTE))
    write_sums(xp2, ["extra.json", NAMED_FEATURETTE])
    return library, now, sid


def test_neutral_names(t):
    """A tree written before 2026-10-08 is given the names the library gives its files: every rename and
    rewrite listed by a dry run that changes nothing, made by --apply — piped into a pod's Python — with
    the journal under the run's folder, to exactly the tree the record logic writes now; a copy that is
    no subtitle leaves the record for the run's folder; a second run does nothing, an interrupted one is
    finished by the next, two runs never act at once, and a folder whose records contradict it is left
    as it was."""
    rec = load_tool(RECORDS)
    with tempfile.TemporaryDirectory() as tmp:
        library, now, sid = named_tree(tmp, rec)
        named = tree_files(library)
        before = stamps(library)
        code, text = run(NEUTRAL, library)
        t.ok("a dry run says what it would rename, rewrite and take out of the record, and changes nothing",
             code == 0 and stamps(library) == before and not os.path.exists(os.path.join(library, ".work"))
             and f"would rename  movies/{GOLDEN_ITEM[:2]}/{GOLDEN_ITEM}/sources/{sid}/{GOLDEN_SIDECAR} -> subtitle-1.de.srt"
             in text and f"{GOLDEN_ORIGINAL} -> original.mkv" in text and f"{NAMED_FEATURETTE} -> original.mkv" in text
             and f"would remove  movies/{GOLDEN_ITEM[:2]}/{GOLDEN_ITEM}/sources/{sid}/{GOLDEN_COMPANION}" in text
             and "run again with --apply" in text, text)
        code, text = run_piped(NEUTRAL, library, "--apply")
        rundir = os.path.join(library, ".work", "migration", "neutral-names")
        after = {k: v for k, v in tree_files(library).items() if not k.startswith(".work")}
        t.ok("--apply, piped into a pod's Python behind the record module, gives the tree its names",
             code == 0 and "gave" in text and "files renamed: 3" in text, text)
        t.eq("and leaves exactly the tree the record logic writes now", sorted(k for k in after if after[k] != now.get(k))
             + sorted(set(now) - set(after)), [])
        t.ok("the .nfo leaves the record, kept in the run's folder",
             open(os.path.join(rundir, "removed", "movies", GOLDEN_ITEM[:2], GOLDEN_ITEM, "sources", sid, GOLDEN_COMPANION),
                  "rb").read() == named[f"movies/{GOLDEN_ITEM[:2]}/{GOLDEN_ITEM}/sources/{sid}/{GOLDEN_COMPANION}"])
        journal = [json.loads(line) for line in open(os.path.join(rundir, "journal.jsonl"))]
        plan = next(e for e in journal if e["op"] == "plan")
        t.ok("the journal holds the item's plan, each step as it was done, then done — and every file it rewrote, as "
             "it was and as it is",
             [e["op"] for e in journal] == ["plan"] + [s["op"] for s in plan["steps"]] + ["done"]
             and all(open(os.path.join(rundir, "before", *s["path"].split("/")), "rb").read()
                     == named[s["path"].replace("/", os.sep)] for s in plan["steps"] if s["op"] == "rewrite")
             and all(rec.sha_file(os.path.join(rundir, "after", *s["path"].split("/"))) == s["after"]
                     for s in plan["steps"] if s["op"] == "rewrite")
             and {(s["from"].rsplit("/", 1)[-1], s["to"].rsplit("/", 1)[-1]) for s in plan["steps"] if s["op"] == "rename"}
             == {(GOLDEN_SIDECAR, "subtitle-1.de.srt"), (GOLDEN_ORIGINAL, "original.mkv"),
                 (NAMED_FEATURETTE, "original.mkv")}, journal[:2])
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", library)
            t.ok("the tree it leaves is valid", code == 0 and vtext.strip().endswith("OK"), vtext)
        else:
            t.skip("the tree it leaves is valid", "jsonschema is not importable here")
        code, mtext = run(MEDIA_CHECK, "--checksums", library)
        t.ok("and passes the media check", code == 0 and mtext.strip().endswith("OK"), mtext)
        stamped = stamps(library)
        code, text = run(NEUTRAL, library, "--apply")
        t.ok("a second run does nothing", code == 0 and "nothing to do" in text and stamps(library) == stamped, text)

    # ---- stopped after its third step, the run is finished by the next, to the same tree
    with tempfile.TemporaryDirectory() as tmp:
        library, now, sid = named_tree(tmp, rec)
        tool = load_tool(NEUTRAL)
        n = tool.Neutral(library, "neutral-names", True, False)
        logged, write = [], n.log

        def stop(item, entry):
            write(item, entry)
            logged.append(entry["op"])
            if logged.count("rename") + logged.count("remove") + logged.count("rewrite") == 3:
                raise SystemExit("stopped")
        n.log = stop
        try:
            n.run()
        except SystemExit:
            pass
        n.journal.close()
        half = tree_files(library)
        code, text = run(NEUTRAL, library, "--apply")
        after = {k: v for k, v in tree_files(library).items() if not k.startswith(".work")}
        t.ok("a run stopped after three steps is finished by the next, to the same tree",
             logged[:1] == ["plan"] and half != now and code == 0 and "an interrupted run of neutral-names is finished"
             in text and after == now, text)

    # ---- what contradicts its records is refused, and its item left exactly as it was
    def refused(name, change, phrase):
        with tempfile.TemporaryDirectory() as tmp:
            library, _, sid = named_tree(tmp, rec)
            change(os.path.join(library, "movies", GOLDEN_ITEM[:2], GOLDEN_ITEM), sid)
            snapshot = stamps(library)
            code, text = run(NEUTRAL, library, "--apply")
            t.ok(f"it refuses {name}, and leaves the item as it was",
                 code == 1 and phrase in text and {k: v for k, v in stamps(library).items() if not k.startswith(".work")}
                 == snapshot, text)

    def append(path):
        with open(path, "ab") as f:
            f.write(b"x")
    refused("a copy that changed after its checksums were written",
            lambda d, sid: append(os.path.join(d, "sources", sid, GOLDEN_SIDECAR)), "does not match its checksum")
    refused("a package whose .complete does not name its package.json",
            lambda d, sid: append(glob.glob(os.path.join(d, "versions", "*", ".complete"))[0]),
            ".complete does not name its package.json")
    refused("an original that is not the size its record says",
            lambda d, sid: append(glob.glob(os.path.join(d, "versions", "*", GOLDEN_ORIGINAL))[0]),
            "is not the size its source record says")
    refused("a source in the layout before 2026-10-02 (b)",
            lambda d, sid: shutil.move(os.path.join(d, "sources", sid, "source.json"), os.path.join(d, "sources", sid + ".json")),
            "library-v2-upgrade.py upgrades the tree first")

    with tempfile.TemporaryDirectory() as tmp:
        library, _, _ = named_tree(tmp, rec)
        rundir = os.path.join(library, ".work", "migration", "neutral-names")
        os.makedirs(rundir)
        import fcntl
        with open(os.path.join(rundir, "journal.jsonl"), "a") as held:
            fcntl.lockf(held, fcntl.LOCK_EX)
            code, text = run(NEUTRAL, library, "--apply")
        t.ok("and two runs never act on one tree at once", code == 1 and "is locked" in text
             and os.path.isfile(glob.glob(os.path.join(library, "movies", "*", "*", "versions", "*", GOLDEN_ORIGINAL))[0]),
             text)
        code, text = run(NEUTRAL, library, "--run", "../elsewhere")
        t.ok("a run is named as a folder is", code == 2 and "is not a folder name" in text, text)



# ---------------------------------------------------------------- sweeping provable garbage
GONE = "0d0d0d0d-0000-4000-8000-000000000001"           # an item the database deleted
GONE_PERSON = "0d0d0d0d-0000-4000-8000-0000000000aa"    # a person it deleted, because no title credits them
NOTHING_WROTE = "11111111-0000-4000-8000-00000000000b"  # a version folder with part of a package, no record
RECORDED = "22222222-0000-4000-8000-00000000000b"       # a version that wrote its record, kept no original
BESIDE = "33333333-0000-4000-8000-00000000000b"         # an unfinished package beside a kept original
TAKEN_IN = "88888888-0000-4000-8000-00000000000b"       # a version holding its original and no package: no garbage


def aged(root, days=3):
    """Every file and folder under root made days old: garbage counts only once it is older than
    the grace, and a fresh copy of the examples is as new as the moment it was made."""
    then = time.time() - days * 86400
    for base, dirs, files in os.walk(root):
        for n in dirs + files:
            os.utime(os.path.join(base, n), (then, then), follow_symlinks=False)
    os.utime(root, (then, then))


def garbage(tmp, age=True):
    """The examples with one of each kind of garbage in them, and the export of a database that holds
    every item they hold and remembers deleting one more. Returns the tree, the export's path and
    where each piece of garbage is."""
    root = os.path.join(tmp, "library")
    shutil.copytree(EXAMPLES, root)
    movie = glob.glob(os.path.join(root, "movies", "*", "*"))[0]
    kept = next(vp for vp in sorted(glob.glob(os.path.join(movie, "versions", "*")))
                if jload(os.path.join(vp, "version.json"))["originalFiles"]
                and all(os.path.isfile(os.path.join(vp, n)) for n in jload(os.path.join(vp, "version.json"))["originalFiles"]))
    where = {"gone": outlive(root, GONE), "series": glob.glob(os.path.join(root, "series", "*", "*"))[0]}
    where["nothing wrote"] = os.path.join(movie, "versions", NOTHING_WROTE)
    os.makedirs(os.path.join(where["nothing wrote"], "hls", "v0"))
    open(os.path.join(where["nothing wrote"], "hls", "v0", "seg-0001.m4s"), "wb").write(b"a segment")
    where["recorded"] = os.path.join(movie, "versions", RECORDED)
    os.makedirs(os.path.join(where["recorded"], "hls", "v0"))
    jwrite(os.path.join(where["recorded"], "version.json"),
           dict(jload(os.path.join(kept, "version.json")), versionId=RECORDED, originalFiles=[]))
    where["beside"] = os.path.join(movie, "versions", BESIDE)
    shutil.copytree(kept, where["beside"])
    for name in (".complete", "package.json", "checksums.sha256"):
        os.unlink(os.path.join(where["beside"], name))
    jwrite(os.path.join(where["beside"], "version.json"),
           dict(jload(os.path.join(where["beside"], "version.json")), versionId=BESIDE))
    # no garbage: a version taken in before anything packaged it, its record and its originals alone
    where["taken in"] = os.path.join(movie, "versions", TAKEN_IN)
    os.makedirs(where["taken in"])
    for name in jload(os.path.join(kept, "version.json"))["originalFiles"]:
        shutil.copyfile(os.path.join(kept, name), os.path.join(where["taken in"], name))
    jwrite(os.path.join(where["taken in"], "version.json"),
           dict(jload(os.path.join(kept, "version.json")), versionId=TAKEN_IN))
    image = b"\xff\xd8\xff\xfe\x00\x0bdropped\xff\xd9"
    where["dropped image"] = os.path.join(movie, "metadata", hashlib.sha256(image).hexdigest() + ".jpg")
    open(where["dropped image"], "wb").write(image)
    portrait = b"\xff\xd8\xff\xfe\x00\x0dportrait\xff\xd9"
    lead = next(p for p in glob.glob(os.path.join(root, "people", "*", "*"))
                if jload(os.path.join(p, "person.json"))["name"] == "Mara Example")
    where["dropped portrait"] = os.path.join(lead, hashlib.sha256(portrait).hexdigest() + ".jpg")
    open(where["dropped portrait"], "wb").write(portrait)
    director = next(p for p in glob.glob(os.path.join(root, "people", "*", "*"))
                    if jload(os.path.join(p, "person.json"))["name"] == "Ian Hubert")
    where["gone person"] = os.path.join(root, "people", GONE_PERSON[:2], GONE_PERSON)
    shutil.copytree(director, where["gone person"])
    jwrite(os.path.join(where["gone person"], "person.json"),
           dict(jload(os.path.join(director, "person.json")), personId=GONE_PERSON, name="Credited No More"))
    rows, _ = rows_of(EXAMPLES)
    export = os.path.join(tmp, "catalog.json")
    jwrite(export, {"exportedAt": "2026-10-01T12:00:00Z", "items": list(rows.values()),
                    "deletedItems": [{"id": GONE, "deletedAt": "2026-09-30T10:00:00Z", "deletedBy": "librarian"},
                                     {"id": GONE_PERSON, "type": "person", "deletedAt": "2026-09-30T10:00:00Z",
                                      "deletedBy": "catalog"}]})
    if age:
        aged(root)
    return root, export, where


def no_quarantine(root):
    """Nothing is left in a quarantine: the work tree's holds no run, and there is none at the root,
    where a sweep from before the work tree kept it."""
    q = os.path.join(root, ".work", "quarantine")
    return not (os.path.isdir(q) and os.listdir(q)) and not os.path.exists(os.path.join(root, "_swept"))


def credit(item_dir, pid, name="Credited No More"):
    """item_dir's metadata.json crediting pid as well, as a projection written before the database
    dropped the credit still does."""
    p = os.path.join(item_dir, "metadata.json")
    doc = jload(p)
    doc["credits"] = list(doc.get("credits") or []) + [{"personId": pid, "name": name, "role": "actor", "character": None,
                                                        "order": None, "tmdbPerson": None}]
    jwrite(p, doc)


def swept(text, root):
    """The targets a sweep lists, as absolute paths."""
    return sorted(os.path.join(root, line.split()[2 if line.startswith("  would") else 1])
                  for line in text.splitlines() if line.startswith(("  would remove  ", "  remove  ")))


def left_alone(text):
    return [line.strip() for line in text.splitlines() if line.startswith("    ")]


def test_sweep(t):
    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        for name in os.listdir(where["taken in"]):  # written just now: were it garbage, it would be within the grace
            os.utime(os.path.join(where["taken in"], name), None)
        expected = sorted([where["gone"], where["nothing wrote"], where["recorded"],
                           os.path.join(where["beside"], "hls"), os.path.join(where["beside"], "trickplay"),
                           where["dropped image"], where["dropped portrait"], where["gone person"]])
        before = stamps(root)
        code, text = run(SWEEP, root, "--export", export)
        t.eq("a dry run finds every kind of garbage, and nothing else", swept(text, root), expected)
        t.ok("and says nothing of a version taken in before anything packaged it, which is finished as it is",
             TAKEN_IN not in text and os.path.isdir(where["taken in"]), text)
        t.ok("and says why each one is garbage",
             "deleted item: deleted 2026-09-30T10:00:00Z by librarian, and nothing in it is newer" in text
             and "deleted person: deleted 2026-09-30T10:00:00Z by catalog: nothing in the folder is newer, and no item "
                 "record credits them" in text
             and "no .complete and no version.json: nothing can have known it" in text
             and "no .complete, no original, and nothing names it" in text
             and "beside the original" in text and "metadata.json no longer lists it" in text
             and "person.json no longer lists it" in text, text)
        t.ok("and changes nothing", code == 0 and stamps(root) == before and "run again with --apply" in text, text)

        code, text = run_piped(SWEEP, root, "--export", export, "--apply")
        rest = {k: v for k, v in stamps(root).items()}
        gone = [k for k in before if not any(os.path.join(root, k) == e or os.path.join(root, k).startswith(e + os.sep)
                                             for e in expected)]
        t.ok("--apply, piped into a pod's Python, removes exactly those", code == 0
             and not any(os.path.lexists(e) for e in expected) and "removed 8 target(s)" in text, text)
        t.ok("and leaves every other file as it was", all(rest.get(k) == before[k] for k in gone))
        t.ok("and no quarantine behind it", no_quarantine(root))
        t.ok("the original beside the unfinished package stays, with its record",
             os.path.isfile(os.path.join(where["beside"], "version.json"))
             and all(os.path.isfile(os.path.join(where["beside"], n))
                     for n in jload(os.path.join(where["beside"], "version.json"))["originalFiles"]))
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-media", root)
            t.ok("what is left is a valid record", code == 0 and "FAILED" not in vtext, vtext)
        code, text = run(SWEEP, root, "--export", export)
        t.ok("and a second sweep finds nothing", code == 0 and swept(text, root) == [], text)

    # ---- what is not provably garbage is left alone, and the sweep says why
    def refused(name, change, phrase, what="gone", extra=(), export_too=True, age_after=False):
        with tempfile.TemporaryDirectory() as tmp:
            root, export, where = garbage(tmp)
            change(root, export, where)
            if age_after:
                aged(root)
            code, text = run(SWEEP, root, *(("--export", export) if export_too else ()), *extra)
            t.ok(f"the sweep leaves alone {name}", code == 0 and where[what] not in swept(text, root)
                 and any(phrase in line for line in left_alone(text) + text.splitlines()), text)

    def export_edit(export, change):
        doc = jload(export)
        change(doc)
        jwrite(export, doc)

    def touch(p):
        os.utime(p, None)

    def movie_of(where):
        return os.path.dirname(os.path.dirname(where["recorded"]))

    refused("a deleted item the database holds again",
            lambda r, e, w: export_edit(e, lambda d: d["items"].append({"id": GONE, "type": "movie", "title": "Back"})),
            "the database holds it again")
    refused("a deletion that is younger than the grace",
            lambda r, e, w: export_edit(e, lambda d: d["deletedItems"][0].update(
                deletedAt=(datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"))),
            "within the grace period")
    refused("a deleted item's folder written to within the grace",
            lambda r, e, w: touch(os.path.join(w["gone"], "metadata.json")), "written to within the grace period")
    refused("a deleted item's folder that holds a record newer than the deletion",
            lambda r, e, w: export_edit(e, lambda d: d["deletedItems"][0].update(deletedAt="2026-09-19T00:00:00Z")),
            "created again since")
    refused("a deleted item's folder whose projection reflects a row modified after the deletion",
            lambda r, e, w: jwrite(os.path.join(w["gone"], "metadata.json"),
                                   dict(jload(os.path.join(w["gone"], "metadata.json")), databaseUpdatedAt="2026-10-01T08:00:00Z")),
            "holds a record of 2026-10-01T08:00:00Z", age_after=True)
    refused("a deleted item's folder that holds an extra taken in after the deletion",
            lambda r, e, w: [jwrite(x, dict(jload(x), createdAt="2026-10-01T08:00:00Z"))
                             for x in glob.glob(os.path.join(w["gone"], "extras", "*", "extra.json"))],
            "holds a record of 2026-10-01T08:00:00Z", age_after=True)
    refused("a deleted series one of whose episodes the database still holds",
            lambda r, e, w: export_edit(e, lambda d: (
                d["deletedItems"].append({"id": next(x["id"] for x in d["items"] if x["type"] == "series"),
                                          "deletedAt": "2026-09-30T10:00:00Z", "deletedBy": "librarian"}),
                d.update(items=[x for x in d["items"] if x["type"] != "series"]))),
            "still holds its episode", what="series")
    refused("a deleted item when the export carries no deletion log",
            lambda r, e, w: export_edit(e, lambda d: d.update(deletedItems=None)), "deletedItems is null")
    refused("a deleted item without an export", lambda r, e, w: None, "no --export", export_too=False)
    refused("a version that wrote its record, without an export to say the database does not know it",
            lambda r, e, w: None, "without --export the sweep cannot tell", what="recorded", export_too=False)
    refused("an unfinished version metadata.json names",
            lambda r, e, w: jwrite(os.path.join(movie_of(w), "metadata.json"), dict(
                jload(os.path.join(movie_of(w), "metadata.json")),
                library=dict(jload(os.path.join(movie_of(w), "metadata.json"))["library"], primaryVersionId=RECORDED))),
            "metadata.json names it", what="recorded", age_after=True)
    refused("an unfinished version an event names",
            lambda r, e, w: write_event(movie_of(w), {"schema": "zaentrum.library.event/2", "eventId": str(uuid.uuid4()),
                                                      "at": "2026-09-21T10:00:00Z", "by": "test", "kind": "note",
                                                      "versionId": RECORDED, "reason": "a person looked at it"}),
            "names it", what="recorded", age_after=True)
    refused("an unfinished version the database names",
            lambda r, e, w: export_edit(e, lambda d: d["items"][0]["playbackAssets"].append(
                {"id": "x", "kind": "packaged", "path": f"/library/versions/{RECORDED}/package.json"})),
            "the export names it", what="recorded")
    refused("an unfinished version holding a file the sweep cannot classify",
            lambda r, e, w: open(os.path.join(w["recorded"], "notes.txt"), "w").write("x"),
            "cannot classify", what="recorded", age_after=True)
    refused("an unfinished version written to within the grace",
            lambda r, e, w: touch(os.path.join(w["recorded"], "version.json")), "written to within the grace period",
            what="recorded")
    # a subtitle attached to a title after its package completed is never garbage: no record holds it
    refused("a deleted item's folder that holds a subtitle attached to its title",
            lambda r, e, w: attach_subtitle(sorted(glob.glob(os.path.join(w["gone"], "versions", "*")))[0]),
            "but it holds a subtitle attached to its title, versions/", age_after=True)
    refused("an unfinished version holding a subtitle attached to its title",
            lambda r, e, w: attach_subtitle(w["recorded"]), "holding a subtitle attached to its title, subs/attached-",
            what="recorded", age_after=True)
    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp, age=False)
        kept_sub = attach_subtitle(where["beside"])
        aged(root)
        code, text = run(SWEEP, root, "--export", export)
        t.ok("the sweep leaves alone an unfinished package beside an original whose subs/ holds a subtitle attached "
             "to its title: none of the package's folders is swept",
             code == 0 and not [p for p in swept(text, root) if p.startswith(where["beside"] + os.sep)]
             and "holding a subtitle attached to its title" in text, text)
        code, text = run(SWEEP, root, "--export", export, "--apply")
        t.ok("and --apply removes the other garbage and none of it", code == 0 and "removed 6 target(s)" in text
             and os.path.isfile(kept_sub) and os.path.isdir(os.path.join(where["beside"], "hls"))
             and not os.path.exists(where["nothing wrote"]), text)
    refused("an image not named by the hash of its own bytes",
            lambda r, e, w: open(w["dropped image"], "ab").write(b"x"), "not named by the hash of its own bytes",
            what="dropped image", age_after=True)
    refused("a file beside a projection that is not an image it can classify",
            lambda r, e, w: shutil.move(w["dropped image"], os.path.join(os.path.dirname(w["dropped image"]), "poster.jpg")),
            "not an image the sweep can classify", what="dropped image", age_after=True)
    refused("an image dropped by a projection written within the grace",
            lambda r, e, w: touch(os.path.join(movie_of(w), "metadata.json")),
            "dropped by a metadata.json written within the grace period", what="dropped image")
    refused("an image younger than the grace", lambda r, e, w: touch(w["dropped image"]), "written within the grace period",
            what="dropped image")

    # ---- a person the catalog deleted: swept only when nothing keeps them
    def person_entry(change):
        return lambda d: [change(x) for x in d["deletedItems"] if x["id"] == GONE_PERSON]

    def gone_record(w, **fields):
        p = os.path.join(w["gone person"], "person.json")
        jwrite(p, dict(jload(p), **fields))

    refused("a deleted person the database's people list holds again",
            lambda r, e, w: export_edit(e, lambda d: d.update(people=[{"id": GONE_PERSON, "name": "Back"}])),
            "the database holds them again", what="gone person")
    refused("a deleted person an item of the database credits again",
            lambda r, e, w: export_edit(e, lambda d: d["items"][0].setdefault("people", []).append(
                {"personId": GONE_PERSON, "name": "Back", "role": "actor"})), "the database holds them again", what="gone person")
    refused("a deleted person an item record on storage still credits",
            lambda r, e, w: credit(movie_of(w), GONE_PERSON), "still credits them", what="gone person", age_after=True)
    refused("a deleted person an episode's record on storage still credits",
            lambda r, e, w: credit(glob.glob(os.path.join(w["series"], "episodes", "*"))[0], GONE_PERSON),
            "still credits them", what="gone person", age_after=True)
    refused("a deleted person while a projection on storage cannot be read, which may credit them",
            lambda r, e, w: open(os.path.join(glob.glob(os.path.join(w["series"], "episodes", "*"))[0], "metadata.json"),
                                 "w").write("not JSON"), "cannot be read, so it may credit them", what="gone person",
            age_after=True)
    refused("a deleted person whose deletion is younger than the grace",
            lambda r, e, w: export_edit(e, person_entry(lambda x: x.update(deletedAt=(
                datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")))),
            "within the grace period", what="gone person")
    refused("a deleted person's folder written to within the grace",
            lambda r, e, w: touch(os.path.join(w["gone person"], "person.json")), "written to within the grace period",
            what="gone person")
    refused("a deleted person whose folder holds a record newer than the deletion",
            lambda r, e, w: gone_record(w, databaseUpdatedAt="2026-10-01T08:00:00Z"),
            "holds a record of 2026-10-01T08:00:00Z: created again since", what="gone person", age_after=True)
    refused("a deleted person whose portrait was fetched after the deletion",
            lambda r, e, w: gone_record(w, images=[dict(jload(os.path.join(w["gone person"], "person.json"))["images"][0],
                                                       fetchedAt="2026-10-01T08:00:00Z", origin={"source": "manual"})]),
            "holds a record of 2026-10-01T08:00:00Z", what="gone person", age_after=True)

    def written_after(w):
        """A file beside person.json that it says nothing of, written after the deletion and before the grace."""
        p = os.path.join(w["gone person"], hashlib.sha256(b"\xff\xd8 later").hexdigest() + ".jpg")
        with open(p, "wb") as f:
            f.write(b"\xff\xd8 later")
        at = datetime.datetime(2026, 10, 1, 8, tzinfo=datetime.timezone.utc).timestamp()
        os.utime(p, (at, at))

    refused("a deleted person whose folder holds a file written after the deletion",
            lambda r, e, w: written_after(w), "holds a record of 2026-10-01T08:00:00Z", what="gone person")
    refused("a deleted person whose person.json names someone else",
            lambda r, e, w: gone_record(w, personId=NOTHING_WROTE), "names another person", what="gone person", age_after=True)
    refused("a person an entry without a type names, as before people were logged",
            lambda r, e, w: export_edit(e, person_entry(lambda x: x.pop("type"))),
            "an entry without a type is an item's, so the person is not proved deleted", what="gone person")
    refused("a person an entry of an item's type names",
            lambda r, e, w: export_edit(e, person_entry(lambda x: x.update(type="movie"))),
            "names this id as an item's, not a person's", what="gone person")
    refused("a deleted person without an export", lambda r, e, w: None, "no --export", what="gone person", export_too=False)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        export_edit(export, lambda d: [x.pop("type") for x in d["deletedItems"] if x["id"] == GONE_PERSON])
        code, text = run(SWEEP, root, "--export", export)
        t.ok("a log none of whose entries says what it deleted names no person, and the sweep says so",
             code == 0 and where["gone person"] not in swept(text, root) and "carry no type" in text, text)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        lead = os.path.dirname(where["dropped portrait"])
        nobody = os.path.join(root, "people", "4e", "4e4e4e4e-0000-4000-8000-000000000001")
        shutil.copytree(lead, nobody)
        os.unlink(os.path.join(nobody, os.path.basename(where["dropped portrait"])))
        jwrite(os.path.join(nobody, "person.json"), dict(jload(os.path.join(lead, "person.json")),
                                                        personId=os.path.basename(nobody), name="Credited By Nothing"))
        aged(root)
        code, text = run(SWEEP, root, "--export", export)
        t.ok("a person's folder the deletion log does not name is never swept, not even when nothing credits the person",
             not any(p.startswith(nobody) for p in swept(text, root)) and os.path.isdir(nobody), text)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp, age=False)
        code, text = run(SWEEP, root, "--export", export)
        t.ok("garbage written moments ago is left for the grace period", swept(text, root) == [], text)
        code, text = run(SWEEP, root, "--export", export, "--grace", "0")
        t.ok("and --grace 0 sweeps it", where["dropped image"] in swept(text, root) and where["nothing wrote"] in swept(text, root), text)
        code, text = run(SWEEP, root, "--grace", "a while")
        t.ok("a grace that is not a duration is refused", code != 0 and "is not a grace period" in text, text)

    # ---- the quarantine: checked again before anything is deleted, and finished if it was interrupted
    sw = load_tool(SWEEP)
    now = datetime.datetime.now(datetime.timezone.utc)
    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        s = sw.Sweep(root, sw.References(root, export), 86400, now)
        s.run()
        a = sw.Apply(s)
        check = a.finish

        def listed_again(q):
            meta = os.path.join(movie_of(where), "metadata.json")
            doc = jload(meta)
            doc["images"].append({"kind": "poster", "file": os.path.basename(where["dropped image"])})
            jwrite(meta, doc)
            check(q)
        a.finish = listed_again
        a.run(now)
        t.ok("a target a projection lists again by the time it is checked is put back, not deleted",
             os.path.isfile(where["dropped image"]) and any("lists it again" in n for n in a.put_back)
             and not os.path.exists(where["nothing wrote"]) and no_quarantine(root), a.put_back)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        s = sw.Sweep(root, sw.References(root, export), 86400, now)
        s.run()
        a = sw.Apply(s)
        check = a.finish

        def held_again(q):
            doc = jload(export)
            doc["items"].append({"id": GONE, "type": "movie", "title": "Restored"})
            jwrite(export, doc)
            check(q)
        a.finish = held_again
        a.run(now)
        t.ok("an item the database holds again by the time it is checked is put back: the export is read again",
             os.path.isdir(where["gone"]) and any("the database holds it again" in n for n in a.put_back), a.put_back)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        s = sw.Sweep(root, sw.References(root, export), 86400, now)
        s.run()
        a = sw.Apply(s)
        check = a.finish

        def credited_late(q):
            credit(movie_of(where), GONE_PERSON)
            check(q)
        a.finish = credited_late
        a.run(now)
        t.ok("a deleted person an item record credits by the time they are checked is put back",
             os.path.isdir(where["gone person"]) and any("metadata.json credits them" in n for n in a.put_back)
             and no_quarantine(root), a.put_back)

    # ---- a deleted item that credits a deleted person: one sweep takes both, and putting one back keeps both
    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp, age=False)
        credit(where["gone"], GONE_PERSON)
        aged(root)
        code, text = run(SWEEP, root, "--export", export)
        t.ok("a credit in an item folder the same sweep removes as a deleted item keeps nobody",
             where["gone person"] in swept(text, root) and where["gone"] in swept(text, root), text)
        code, text = run(SWEEP, root, "--export", export, "--apply")
        t.ok("and --apply takes both, so a second sweep finds neither",
             code == 0 and not os.path.exists(where["gone"]) and not os.path.exists(where["gone person"])
             and not {where["gone"], where["gone person"]} & set(swept(run(SWEEP, root, "--export", export)[1], root)), text)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp, age=False)
        credit(where["gone"], GONE_PERSON)
        aged(root)
        s = sw.Sweep(root, sw.References(root, export), 86400, now)
        s.run()
        a = sw.Apply(s)
        check = a.finish

        def item_back(q):
            doc = jload(export)
            doc["items"].append({"id": GONE, "type": "movie", "title": "Restored"})
            jwrite(export, doc)
            check(q)
        a.finish = item_back
        a.run(now)
        t.ok("a deleted item put back brings back the credits in it: the person it credits is checked after it, and "
             "put back too", os.path.isdir(where["gone"]) and os.path.isdir(where["gone person"])
             and any(n.startswith("put back people/") and "credits them" in n for n in a.put_back), a.put_back)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        s = sw.Sweep(root, sw.References(root, export), 86400, now)
        s.run()
        a = sw.Apply(s)
        q = a.quarantine_dir(now)
        a.write_plan(q, s.targets, now)
        for target in s.targets:
            os.makedirs(os.path.dirname(os.path.join(q, target["path"])), exist_ok=True)
            os.rename(os.path.join(root, target["path"]), os.path.join(q, target["path"]))
        code, text = run(SWEEP, root, "--export", export)
        t.ok("a dry run says an earlier --apply did not finish", "did not finish" in text, text)
        code, text = run(SWEEP, root, "--export", export, "--apply")
        t.ok("the quarantine is a folder of the work tree, .work/quarantine/<stamp>/",
             os.path.dirname(q) == os.path.join(root, ".work", "quarantine"))
        t.ok("and the next --apply checks and finishes it", code == 0 and no_quarantine(root)
             and "removed 8 target(s)" in text, text)

    # a quarantine a sweep from before the work tree left at the library root is finished the same way
    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        s = sw.Sweep(root, sw.References(root, export), 86400, now)
        s.run()
        q = os.path.join(root, "_swept", "20261002T120000Z")
        os.makedirs(q)
        sw.Apply(s).write_plan(q, s.targets, now)
        for target in s.targets:
            os.makedirs(os.path.dirname(os.path.join(q, target["path"])), exist_ok=True)
            os.rename(os.path.join(root, target["path"]), os.path.join(q, target["path"]))
        code, text = run(SWEEP, root, "--export", export, "--apply")
        t.ok("a quarantine a sweep from before the work tree left in _swept/ is finished by the next --apply, and "
             "_swept/ goes with it", code == 0 and "removed 8 target(s)" in text and no_quarantine(root), text)

    # --quarantine names another folder of the share
    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        elsewhere = os.path.join(tmp, "quarantine-of-this-run")
        code, text = run(SWEEP, root, "--export", export, "--apply", "--quarantine", elsewhere)
        t.ok("--quarantine names the folder a run quarantines in instead, and it is emptied as the work tree's is",
             code == 0 and "removed 8 target(s)" in text and os.listdir(elsewhere) == []
             and not os.path.exists(os.path.join(root, ".work")), text)

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = garbage(tmp)
        stray = os.path.join(root, "_swept", "unknown", "something")
        os.makedirs(os.path.dirname(stray))
        open(stray, "w").write("x")
        code, text = run(SWEEP, root, "--export", export, "--apply")
        t.ok("a quarantine without its sweep.json is left for a person, and the run says it failed",
             code == 1 and "without its sweep.json" in text and os.path.isfile(stray), text)

    if os.geteuid() != 0:
        with tempfile.TemporaryDirectory() as tmp:
            root, export, where = garbage(tmp)
            folder = os.path.dirname(where["dropped image"])
            os.chmod(folder, 0o555)
            try:
                code, text = run(SWEEP, root, "--export", export, "--apply")
            finally:
                os.chmod(folder, 0o755)
            t.ok("a target that cannot be renamed into the quarantine is left where it is, and the run fails",
                 code == 1 and "could not be renamed into the quarantine" in text and os.path.isfile(where["dropped image"]), text)
    else:
        t.skip("a target that cannot be renamed is left where it is", "permissions do not bind root")


# ---------------------------------------------------------------- sweeping a version an event removed
def removed_version(tmp, at=None, change=None):
    """The examples with the folder of the version the movie's version-removed event retired still on
    storage, as a finished package left it, and the export of a database that holds every item. Returns
    the tree, the export and the folder."""
    root = os.path.join(tmp, "library")
    shutil.copytree(EXAMPLES, root)
    movie = glob.glob(os.path.join(root, "movies", "*", "*"))[0]
    removal = glob.glob(os.path.join(movie, "events", "*-version-removed", "event.json"))[0]
    vid = jload(removal)["versionId"]
    if at:
        shutil.rmtree(os.path.dirname(removal))
        write_event(movie, dict(jload(os.path.join(EXAMPLES, os.path.relpath(removal, root))), at=at))
    # what the folder holds does not matter — a removed version's folder is ignored, whatever is in it — but an
    # original: the version whose original was deleted, as a version is removed once its original is retired
    vp = os.path.join(movie, "versions", vid)
    shutil.copytree(next(p for p in sorted(glob.glob(os.path.join(movie, "versions", "*")))
                         if not any(os.path.isfile(os.path.join(p, n))
                                    for n in jload(os.path.join(p, "version.json"))["originalFiles"])), vp)
    jwrite(os.path.join(vp, "version.json"), dict(jload(os.path.join(vp, "version.json")), versionId=vid))
    rows, _ = rows_of(EXAMPLES)
    export = os.path.join(tmp, "catalog.json")
    jwrite(export, {"exportedAt": "2026-10-01T12:00:00Z", "items": list(rows.values()), "deletedItems": []})
    if change:
        change(root, export, vp)
    aged(root)
    return root, export, vp


def test_sweep_removed_versions(t):
    """The catalog deletes the folder of a version it removed, after the grace a superseded version
    keeps; a folder that delete missed is the sweep's — whatever it holds — once the removal is older than
    the grace and nothing names the version but its history."""
    with tempfile.TemporaryDirectory() as tmp:
        root, export, vp = removed_version(tmp)
        code, text = run(SWEEP, root, "--export", export)
        t.eq("a dry run finds the folder of a version an event removed, and nothing else", swept(text, root), [vp])
        t.ok("and says why", "removed version: a version-removed event of 2026-09-20T09:30:00Z says it is no longer "
                             "part of the item" in text, text)
        code, text = run_piped(SWEEP, root, "--export", export, "--apply")
        t.ok("--apply removes it through the quarantine, and leaves none behind",
             code == 0 and not os.path.lexists(vp) and "removed 1 target(s)" in text and no_quarantine(root), text)
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", root)
            t.ok("what is left is a valid record", code == 0 and vtext.strip().endswith("OK"), vtext)

    with tempfile.TemporaryDirectory() as tmp:
        def superseded(root, export, vp):
            # its history names it: superseded first, then removed
            movie = os.path.dirname(os.path.dirname(vp))
            current = next(p for p in sorted(glob.glob(os.path.join(movie, "versions", "*"))) if p != vp)
            write_event(movie, {"schema": "zaentrum.library.event/2", "eventId": "5e000000-0000-4000-8000-000000000001",
                                "at": "2026-09-20T09:00:00Z", "by": "test", "kind": "package-superseded",
                                "versionId": os.path.basename(vp), "packageId": jload(os.path.join(vp, "package.json"))["packageId"],
                                "supersededBy": {"versionId": os.path.basename(current),
                                                 "packageId": jload(os.path.join(current, "package.json"))["packageId"]}})
        root, export, vp = removed_version(tmp, change=superseded)
        code, text = run(SWEEP, root, "--export", export)
        t.eq("the event of its supersession is its history, and keeps nothing", swept(text, root), [vp])

    def kept(name, phrase, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            root, export, vp = removed_version(tmp, **kw)
            code, text = run(SWEEP, root, "--export", export)
            t.ok(f"the sweep leaves alone the folder of a removed version {name}", code == 0 and swept(text, root) == []
                 and phrase in text and os.path.isdir(vp), text)
    recent = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    kept("whose removal is within the grace", "within the grace period", at=recent)
    kept("the projection still names", "a removed version, but metadata.json names it",
         change=lambda root, export, vp: jwrite(os.path.join(os.path.dirname(os.path.dirname(vp)), "metadata.json"), dict(
             jload(os.path.join(os.path.dirname(os.path.dirname(vp)), "metadata.json")),
             library=dict(jload(os.path.join(os.path.dirname(os.path.dirname(vp)), "metadata.json"))["library"],
                          primaryVersionId=os.path.basename(vp)))))
    kept("the database still holds", "a removed version, but the export names it",
         change=lambda root, export, vp: jwrite(export, dict(jload(export), versions=[
             {"id": os.path.basename(vp), "itemId": os.path.basename(os.path.dirname(os.path.dirname(vp))),
              "state": "superseded"}])))
    kept("that still holds the original its version names", "but its folder still holds its original",
         change=lambda root, export, vp: open(os.path.join(vp, jload(os.path.join(vp, "version.json"))["originalFiles"][0]),
                                              "wb").write(b"the only copy left"))
    kept("that still holds a file named as the library names an original", "still holds its original original-2.mkv",
         change=lambda root, export, vp: open(os.path.join(vp, "original-2.mkv"), "wb").write(b"an original"))
    kept("that holds a subtitle attached to its title — the copy a new version of the same file got too",
         "a removed version, but its folder holds a subtitle attached to its title, subs/attached-",
         change=lambda root, export, vp: attach_subtitle(vp, language="zh-hans", forced=True))

    # a subtitle attached while its folder sat in the quarantine: put back, never deleted
    with tempfile.TemporaryDirectory() as tmp:
        root, export, vp = removed_version(tmp)
        sw = load_tool(SWEEP)
        s = sw.Sweep(root, sw.References(root, export), 86400, datetime.datetime.now(datetime.timezone.utc))
        s.run()
        a = sw.Apply(s)
        check = a.finish

        def attached_meanwhile(q):
            attach_subtitle(os.path.join(q, os.path.relpath(vp, root)))
            check(q)
        a.finish = attached_meanwhile
        a.run(datetime.datetime.now(datetime.timezone.utc))
        t.ok("a removed version's folder a subtitle was attached to while it was quarantined is put back, with it",
             [x["path"] for x in s.targets] == [os.path.relpath(vp, root)] and os.path.isdir(vp)
             and glob.glob(os.path.join(vp, "subs", "attached-*.de.vtt")) and a.removed == 0
             and any("holds a subtitle attached to its title" in n for n in a.put_back) and no_quarantine(root),
             (a.put_back, a.failed))

    # an episode another's file covers plays its holder's versions: its projection keeps one it names
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        retire_superseded_original(root)  # a folder that holds an original is never swept
        covered = next(os.path.dirname(p) for p in sorted(glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*",
                                                                                  "metadata.json")))
                       if jload(p)["library"].get("coveredBy"))
        played = jload(os.path.join(covered, "metadata.json"))
        holder = os.path.join(os.path.dirname(covered), played["library"]["coveredBy"])
        old = jload(glob.glob(os.path.join(holder, "events", "*-package-superseded", "event.json"))[0])["versionId"]
        write_event(holder, {"schema": "zaentrum.library.event/2", "eventId": "5e000000-0000-4000-8000-000000000002",
                             "at": "2026-09-21T10:00:00Z", "by": "test", "kind": "version-removed", "versionId": old})
        rows, _ = rows_of(root)
        export = os.path.join(tmp, "catalog.json")
        jwrite(export, {"exportedAt": "2026-10-01T12:00:00Z", "items": list(rows.values()), "deletedItems": []})
        jwrite(os.path.join(covered, "metadata.json"), dict(played, library=dict(played["library"], primaryVersionId=old)))
        aged(root)
        code, text = run(SWEEP, root, "--export", export)
        t.ok("the sweep leaves alone the folder of a holder's removed version that the projection of an episode its "
             "file covers still names",
             code == 0 and swept(text, root) == [] and f"the projection of episode {os.path.basename(covered)} names it"
             in text and os.path.isdir(os.path.join(holder, "versions", old)), text)
        jwrite(os.path.join(covered, "metadata.json"), played)
        aged(root)
        code, text = run(SWEEP, root, "--export", export)
        t.eq("and finds it once that projection names the version the holder plays now",
             swept(text, root), [os.path.join(holder, "versions", old)])


# ---------------------------------------------------------------- subtitles attached after the package completed
def subtitled(root):
    """The version folder of the example episode whose package plays and has subtitles of its own: the
    one a subtitle is attached to."""
    for vp in sorted(glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*", "versions", "*"))):
        d = os.path.dirname(os.path.dirname(vp))
        plays = jload(os.path.join(d, "metadata.json"))["library"].get("primaryVersionId") == os.path.basename(vp)
        if plays and os.path.isfile(os.path.join(vp, "package.json")) and jload(os.path.join(vp, "package.json")).get("subtitles"):
            return vp
    raise AssertionError("no episode plays a package with subtitles")


def retire_superseded_original(root):
    """The example episode whose first package was superseded keeps its original, which shows closed
    captions: the deletion gate keeps it. A tree where it was deleted all the same, before the rule of
    2026-11-16, as the platform deleted an original once its package was recorded: the file gone from
    the first folder, and an event that names the version and the source. Returns that folder."""
    ev = glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*", "events", "*-package-superseded", "event.json"))
    assert len(ev) == 1, ev
    edir = os.path.dirname(os.path.dirname(os.path.dirname(ev[0])))
    vdir = os.path.join(edir, "versions", jload(ev[0])["versionId"])
    v = jload(os.path.join(vdir, "version.json"))
    os.remove(os.path.join(vdir, v["originalFiles"][0]))
    write_event(edir, {"schema": "zaentrum.library.event/2", "eventId": "5e000000-0000-4000-8000-0000000000d1",
                       "at": "2026-09-19T13:20:00Z", "by": "test", "kind": "original-deleted",
                       "versionId": os.path.basename(vdir), "sourceId": v["sourceIds"][0],
                       "reason": "deleted before the rule of 2026-11-16", "accepted": []})
    return vdir


def chain_bytes(root):
    """The links of every version's chain under root, by the version folder: what a fill writes."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, "**", "versions", "*", ".complete"), recursive=True)):
        vp = os.path.dirname(p)
        out[os.path.relpath(vp, root)] = {n: open(os.path.join(vp, n), "rb").read() if os.path.isfile(os.path.join(vp, n))
                                          else None for n in ("checksums.sha256", "package.json", ".complete")}
    return out


def run_fill_piped(module, *args):
    """library-v2-fill-checksums.py piped behind the record module given (its bytes), from a folder that
    holds no copy of the module: the module it runs with is that one."""
    body = module + open(os.path.join(TOOLS, "library-v2-fill-checksums.py"), "rb").read()
    with tempfile.TemporaryDirectory() as nowhere:
        r = subprocess.run([sys.executable, "-", *[str(a) for a in args]], input=body, capture_output=True, cwd=nowhere)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def test_attached_subtitles(t):
    """A subtitle attached to a title after its package completed lies in the subs/ of its version, named
    by the hash of its bytes, and no record lists it. The record module leaves it out of the chain, and a
    full check holds its bytes to its name; library-v2-fill-checksums.py fills a pending folder with one
    byte for byte as it would without it, and one without as the packager wrote it."""
    rec = load_tool(RECORDS)
    s = hashlib.sha256(b"x").hexdigest()

    # ---- the name, read as katalog-manager writes it
    t.eq("the record module tells an attached subtitle by its name and its place, and gives back the hash it names",
         [rec.attached_subtitle(p) for p in (f"subs/attached-{s}.de.vtt", f"subs/attached-{s}.zh-hans.forced.vtt",
                                             f"subs/attached-{s}.en.forced.sdh.vtt", f"subs/attached-{s}.pt-br.sdh.vtt")],
         [s] * 4)
    t.eq("and nothing else is one: no hash or a short one, no language, another format, a language in capitals, "
         "another name, deeper in subs/, another folder, the version folder itself",
         [rec.attached_subtitle(p) for p in ("subs/0.vtt", "subs/attached-abc.de.vtt", f"subs/attached-{s}.vtt",
                                             f"subs/attached-{s}.de.srt", f"subs/attached-{s}.DE.vtt",
                                             f"subs/x-attached-{s}.de.vtt", f"subs/more/attached-{s}.de.vtt",
                                             f"hls/attached-{s}.de.vtt", f"attached-{s}.de.vtt")],
         [None] * 9)

    # ---- the chain: it holds with one beside the package, and a full check holds its bytes to its name
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        vp = subtitled(root)
        sub = attach_subtitle(vp)
        t.eq("a closed chain holds with an attached subtitle beside the package, in full too",
             (rec.chain_problems(vp), rec.chain_problems(vp, full=True)), ([], []))
        with open(sub, "ab") as f:
            f.write(b"Guten Abend\n")
        rel = os.path.relpath(sub, vp)
        t.ok("bytes that are not its name's: the chain holds, and the full check says so, as a problem of its own",
             rec.chain_problems(vp) == []
             and rec.chain_problems(vp, full=True) == [f"{rel} is an attached subtitle whose bytes hash to "
                                                       f"sha256:{digest(sub)}, not to the one its name says"],
             rec.chain_problems(vp, full=True))
        os.unlink(sub)
        stray = os.path.join(vp, "subs", "attached-abc.de.vtt")
        with open(stray, "w") as f:
            f.write(SUBTITLE_TEXT)
        t.ok("a file in subs/ named as none is a file the checksums do not list, as before",
             rec.chain_problems(vp) == ["subs/attached-abc.de.vtt is not listed in checksums.sha256"], rec.chain_problems(vp))
        os.unlink(stray)
        relist(vp, sorted(listing(vp) + [os.path.relpath(attach_subtitle(vp), vp)]))
        t.eq("one the checksums list, as a fill before the module knew them could have hashed one in, is a file of the "
             "chain", rec.chain_problems(vp, full=True), [])
        xp = extra_of(root, "featurette")
        attach_subtitle(xp)
        t.ok("an extra holds none: a file so named in an extra's package is one its checksums do not list",
             any("subs/attached-" in p and "is not listed in checksums.sha256" in p for p in
                 rec.chain_problems(xp, "extra.json", rec.EXTRA_DIRS, kept=jload(os.path.join(xp, "extra.json"))["originalFiles"])))
        pending = next(p for p in sorted(glob.glob(os.path.join(root, "movies", "*", "*", "versions", "*"))))
        as_pending(pending)
        sub = attach_subtitle(pending)
        t.eq("a pending chain holds with one beside the package: what its record counted is the package's files",
             (rec.chain_problems(pending), rec.chain_problems(pending, full=True)), ([], []))
        with open(sub, "ab") as f:
            f.write(b"x")
        t.ok("and in full its bytes are held to its name there too",
             rec.chain_problems(pending) == [] and len(rec.chain_problems(pending, full=True)) == 1
             and "is an attached subtitle whose bytes hash to" in rec.chain_problems(pending, full=True)[0])

    # ---- the fill: a folder with attached subtitles is filled as it would be without them, and one without
    # as the packager wrote it
    with tempfile.TemporaryDirectory() as tmp:
        plain, with_subs = os.path.join(tmp, "plain"), os.path.join(tmp, "attached")
        for root in (plain, with_subs):
            shutil.copytree(EXAMPLES, root)
        written = chain_bytes(plain)
        versions = sorted(written)
        for root in (plain, with_subs):
            for rel in versions:
                as_pending(os.path.join(root, rel))
        attached = []
        for i, rel in enumerate(versions):
            attached.append(attach_subtitle(os.path.join(with_subs, rel)))
            if i % 2:
                attached += [attach_subtitle(os.path.join(with_subs, rel), "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n[Music]\n",
                                             "zh-hans", forced=True, sdh=True),
                             attach_subtitle(os.path.join(with_subs, rel), language="pt-br", sdh=True)]
        kept_subs = {p: (open(p, "rb").read(), os.stat(p).st_mtime_ns) for p in attached}
        dry_plain, dry_with = run(os.path.join(TOOLS, "library-v2-fill-checksums.py"), plain), \
            run(os.path.join(TOOLS, "library-v2-fill-checksums.py"), with_subs)
        t.ok("a dry run lists the same packages pending with the same files and bytes to read, attached subtitles or not",
             dry_plain[0] == dry_with[0] == 0 and dry_plain[1] == dry_with[1].replace(with_subs, plain)
             and f"{len(versions)} package(s) with their checksums pending" in dry_with[1], (dry_plain, dry_with))
        code, text = run(os.path.join(TOOLS, "library-v2-fill-checksums.py"), plain, "--apply")
        t.ok("a fill of pending folders without attached subtitles closes every chain as the packager wrote it, byte "
             "for byte: checksums.sha256, package.json and .complete",
             code == 0 and f"filled {len(versions)} of {len(versions)}" in text and "0 conflict(s)" in text
             and chain_bytes(plain) == written, text)
        code, text = run(os.path.join(TOOLS, "library-v2-fill-checksums.py"), with_subs, "--apply", "--jobs", "4")
        t.ok("and of folders with them, four files at a time, the same bytes: none is read, listed or a conflict",
             code == 0 and f"filled {len(versions)} of {len(versions)}" in text and "0 conflict(s)" in text
             and chain_bytes(with_subs) == written, text)
        t.ok("every attached subtitle is where it was, as it was",
             all(os.path.isfile(p) and (open(p, "rb").read(), os.stat(p).st_mtime_ns) == kept_subs[p] for p in attached))
        journal = lambda root: [(e["op"], e["dir"], e.get("files"), e.get("bytes")) for e in
                                (json.loads(l) for l in open(os.path.join(root, ".work", "migration", "fill-checksums",
                                                                          "checksums.jsonl"), encoding="utf-8"))]
        t.eq("and the journal says the same of both: what is verified in full now counts no attached subtitle",
             journal(with_subs), journal(plain))
        t.ok("the chains hold, the attached subtitles' bytes their names'",
             all(rec.chain_problems(os.path.join(with_subs, rel), full=True) == [] for rel in versions))
        code, mtext = run(MEDIA_CHECK, "--checksums", "--no-pending", with_subs)
        t.ok("the media check finds every chain closed, and counts the attached subtitles apart",
             code == 0 and mtext.strip().endswith("OK") and f"'attached': {len(attached)}" in mtext, mtext)
        if have_jsonschema():
            code, vtext = run(VALIDATOR, "--check-checksums", "--no-pending", with_subs)
            t.ok("and the validator, every byte the one it lists or its name says",
                 code == 0 and vtext.strip().endswith("OK") and f"'attached': {len(attached)}" in vtext, vtext)
        else:
            t.skip("and the validator, every byte the one it lists or its name says", "jsonschema is not importable here")
        after = tree_files(with_subs)
        code, text = run(os.path.join(TOOLS, "library-v2-fill-checksums.py"), with_subs, "--apply")
        t.ok("a fill after it changes nothing", code == 0 and "filled 0 of 0" in text and tree_files(with_subs) == after, text)
        older = re.sub(rb"\nLIBV2_RECORDS = [0-9]+\n", b"\nLIBV2_RECORDS = 5\n", open(RECORDS, "rb").read())
        code, text = run_fill_piped(older, plain)
        t.ok("the fill refuses a record module before 6, which would hold an attached subtitle against the record",
             older != open(RECORDS, "rb").read() and code != 0 and "needs libv2_records.py 6 or later, found 5" in text, text)


def test_attached_rows(t):
    """The rebuild gives a subtitle attached after the package completed a subtitle row of its own, from
    its name and its folder, and leaves empty what no record holds; --compare holds that row apart from
    the package's, so it is never a difference of subtitleAssets, and never compares what no record holds."""
    s = hashlib.sha256(b"x").hexdigest()
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        retire_superseded_original(root)  # a subtitle made from a sidecar is a row once its original is gone
        vp = subtitled(root)
        iid, vid = os.path.basename(os.path.dirname(os.path.dirname(vp))), os.path.basename(vp)
        hans = attach_subtitle(vp, "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n你好\n", "zh-hans", forced=True)
        brazil = attach_subtitle(vp, "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n[Música]\n", "pt-br", sdh=True)
        # the copy a version gets of the subtitles attached to the one before it of the same file: the one before
        # is superseded, and its copy is no row
        replaced = jload(glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*", "events", "*-package-superseded",
                                                "event.json"))[0])["versionId"]
        copy = attach_subtitle(glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*", "versions", replaced))[0])
        rows, _ = rows_of(root)
        mine = sorted((x for x in rows[iid]["subtitleAssets"] if x["sha256"]), key=lambda x: x["language"])
        t.eq("each attached subtitle is a subtitle row of its own, from its name and its folder: its language cased as "
             "the catalog spells it, WebVTT, SDH or not, the version it follows and its hash — never the default, and "
             "nothing of what no record holds",
             [{k: v for k, v in x.items() if k != "id"} for x in mine],
             [{"path": brazil, "format": "webvtt", "language": "pt-BR", "label": None, "isDefault": False, "isSdh": True,
               "origin": None, "versionId": vid, "sha256": "sha256:" + digest(brazil), "attachedBy": None,
               "attachedAt": None, "styledPath": None, "styledFormat": None},
              {"path": hans, "format": "webvtt", "language": "zh-Hans", "label": None, "isDefault": False, "isSdh": False,
               "origin": None, "versionId": vid, "sha256": "sha256:" + digest(hans), "attachedBy": None,
               "attachedAt": None, "styledPath": None, "styledFormat": None}])
        own = [x for x in rows[iid]["subtitleAssets"] if not x["sha256"]]
        t.ok("every other subtitle row is the title's own, as the catalog says of one: not SDH, and none of the rest",
             own and all({k: x[k] for k in ("isSdh", "origin", "versionId", "sha256", "attachedBy", "attachedAt")}
                         == {"isSdh": False, "origin": None, "versionId": None, "sha256": None, "attachedBy": None,
                             "attachedAt": None} for x in own), own)
        t.ok("and the copy a superseded version keeps is no row",
             len(mine) == 2 and not any(x["path"] == copy for r in rows.values() for x in r["subtitleAssets"]))
        t.eq("the casing is the catalog's whatever the tag",
             [load_tool(REBUILD).bcp47_cased(c) for c in ("de", "zh-hans", "pt-br", "es-419", "sr-latn-rs", "de-ch-1996", "zh-hant-tw")],
             ["de", "zh-Hans", "pt-BR", "es-419", "sr-Latn-RS", "de-CH-1996", "zh-Hant-TW"])

        def compare(change, *extra):
            export = {"exportedAt": "2026-10-20T12:00:00Z", "items": json.loads(json.dumps(list(rows.values()))),
                      "deletedItems": []}
            row = next(r for r in export["items"] if r["id"] == iid)
            change(row)
            path = os.path.join(tmp, "catalog.json")
            jwrite(path, export)
            return run(REBUILD, root, "--compare", path, "--text-language", "en", *extra)

        def as_the_catalog_holds(row):
            """The rows as the catalog keeps them: how each was made, its label, who attached it and when —
            which no record holds — its hash as the column has it, and the library mounted elsewhere."""
            for x in row["subtitleAssets"]:
                x["path"] = "/var/lib/library/" + os.path.relpath(x["path"], root).replace(os.sep, "/")
                if x["sha256"]:
                    x.update(origin="transcribed", label="AI", attachedBy="sample-addon", attachedAt="2026-10-20T10:15:00.123+02:00",
                             sha256=x["sha256"].split(":", 1)[1], id=str(uuid.uuid4()))

        def todays_export(row):
            """An export of a catalog whose export does not carry the fields of attached subtitles yet."""
            for x in row["subtitleAssets"]:
                for k in ("isSdh", "origin", "versionId", "sha256", "attachedBy", "attachedAt"):
                    x.pop(k)

        def without(name):
            return lambda row: row.update(subtitleAssets=[x for x in row["subtitleAssets"] if os.path.basename(x["path"]) != name])

        code, text = compare(lambda row: None)
        t.ok("a tree and the rows it rebuilds to agree, attached subtitles and all", code == 0
             and "the tree and the database agree" in text, text)
        code, text = compare(as_the_catalog_holds)
        t.ok("and agree with the catalog's rows of them: what no record holds is never compared, whatever it is",
             code == 0 and "the tree and the database agree" in text, text)
        code, text = compare(lambda row: (as_the_catalog_holds(row), todays_export(row)))
        t.ok("and with an export that does not carry the fields of attached subtitles yet",
             code == 0 and "the tree and the database agree" in text, text)
        diffs = os.path.join(tmp, "differences.jsonl")
        code, text = compare(without(os.path.basename(hans)), "--differences", diffs)
        got = [json.loads(l) for l in open(diffs, encoding="utf-8")] if os.path.isfile(diffs) else []
        t.ok("an attached subtitle the database has no row of is a difference of its own kind, never one of the "
             "package's subtitles", code == 1 and "attachedSubtitles: 1 difference(s)" in text and "subtitleAssets" not in text
             and [(d["field"], d["id"], d["only"], os.path.basename(d["storage"]["path"])) for d in got]
             == [("attachedSubtitles", iid, "storage", os.path.basename(hans))], (text, got))
        code, text = compare(lambda row: row["subtitleAssets"].append(
            dict(next(x for x in row["subtitleAssets"] if x["sha256"]), path=os.path.join(vp, "subs", f"attached-{s}.fr.vtt"),
                 language="fr", sha256="sha256:" + s)))
        t.ok("and so is the database's row of an attached subtitle storage does not hold",
             code == 1 and "attachedSubtitles: 1 difference(s)" in text and "subtitleAssets" not in text
             and "storage 'missing'" in text, text)
        code, text = compare(lambda row: next(x for x in row["subtitleAssets"] if x["sha256"]).update(sha256="sha256:" + s))
        t.ok("a hash the database holds that is not the one the file's name gives is a difference of that field",
             code == 1 and "attachedSubtitles.sha256: 1 difference(s)" in text, text)
        code, text = compare(lambda row: next(x for x in row["subtitleAssets"] if x["language"] == "zh-Hans").update(language="zh-Hant"))
        t.ok("and so is a language", code == 1 and "attachedSubtitles.language: 1 difference(s)" in text, text)
        code, text = compare(lambda row: next(x for x in row["subtitleAssets"] if x["sha256"]).update(isSdh=None))
        t.ok("and whether it is SDH, where the export carries it", code == 1 and "attachedSubtitles.isSdh: 1 difference(s)" in text, text)
        code, text = compare(lambda row: next(x for x in row["subtitleAssets"] if not x["sha256"]).update(origin="provider"))
        t.ok("a row of the title's own the database says was attached is no subtitle of the package's: the two are "
             "compared apart, and differ", code == 1 and "attachedSubtitles: 1 difference(s)" in text
             and "subtitleAssets: 1 difference(s)" in text, text)


def test_styled_rows(t):
    """The rebuild gives a package's styled subtitle the script it keeps beside its file (styledPath,
    styledFormat) and the title the fonts of the package that plays, each at its place by a name-based id,
    as katalog-manager keeps them (its migration 053); a script or a font whose path leaves the package is
    none of it. --compare compares them where the export carries them, the script's path only where paths
    are compared, and a font by its place."""
    rebuild = load_tool(REBUILD)
    t.eq("a font's id is the one katalog-manager gives it (library.FontID)",
         rebuild.did("a1a1a1a1-0000-4000-8000-0000000000a1", "font", "b2b2b2b2-0000-4000-8000-0000000000b2", 0),
         "62df731b-f6d8-5eab-af65-87a2ad1779e1")
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        retire_superseded_original(root)  # a subtitle made from a sidecar is a row once its original is gone
        vp = subtitled(root)
        iid, vid = os.path.basename(os.path.dirname(os.path.dirname(vp))), os.path.basename(vp)
        pkg = jload(os.path.join(vp, "package.json"))
        sub = pkg["subtitles"][0]
        sub["styled"] = {"path": os.path.splitext(sub["path"])[0] + ".ass", "format": "ass"}
        pkg["subtitles"].append({"id": "sub9", "path": "subs/9.vtt", "language": "eng", "format": "webvtt",
                                 "styled": {"path": "../../9.ass", "format": "ass"}})
        pkg["fonts"] = [{"path": "subs/fonts/0.ttf", "format": "ttf", "names": ["Example Sans", " ", "ExampleSans-Regular"],
                         "sourceStreamIndex": 4},
                        {"path": "../../../evil.ttf", "format": "ttf", "names": ["Example Evil"]},
                        {"path": "subs/fonts/2.bin", "format": None, "names": []}]
        jwrite(os.path.join(vp, "package.json"), pkg)
        rows, _ = rows_of(root)
        styled = {os.path.basename(x["path"]): (x["styledPath"], x["styledFormat"]) for x in rows[iid]["subtitleAssets"]}
        t.eq("a package's subtitle row says the script beside its file, and one whose script leaves the package none",
             (styled.get(os.path.basename(sub["path"])), styled.get("9.vtt")),
             ((os.path.join(vp, sub["styled"]["path"]), "ass"), (None, None)))
        t.eq("the title's fonts are the package's, each at its place by the id katalog-manager gives it, with its "
             "file, format, names and attachment; one outside the package keeps its place empty",
             rows[iid]["fontAssets"],
             [{"id": rebuild.did(iid, "font", vid, 0), "versionId": vid, "path": os.path.join(vp, "subs", "fonts", "0.ttf"),
               "format": "ttf", "names": ["Example Sans", "ExampleSans-Regular"], "ordinal": 0, "sourceStreamIndex": 4},
              {"id": rebuild.did(iid, "font", vid, 2), "versionId": vid, "path": os.path.join(vp, "subs", "fonts", "2.bin"),
               "format": None, "names": [], "ordinal": 2, "sourceStreamIndex": None}])
        t.ok("every other title has no fonts, and every other subtitle no script",
             all(r["fontAssets"] == [] for k, r in rows.items() if k != iid)
             and all(x["styledPath"] is None and x["styledFormat"] is None for k, r in rows.items()
                     for x in r["subtitleAssets"] if k != iid))

        def compare(change, *extra):
            export = {"exportedAt": "2026-11-02T12:00:00Z", "items": json.loads(json.dumps(list(rows.values()))),
                      "deletedItems": []}
            change(next(r for r in export["items"] if r["id"] == iid))
            path = os.path.join(tmp, "catalog.json")
            jwrite(path, export)
            return run(REBUILD, root, "--compare", path, "--text-language", "en", *extra)

        def elsewhere(row):
            """The rows as the catalog keeps them: the library mounted elsewhere, the fonts by ids of its own."""
            for x in row["subtitleAssets"] + row["fontAssets"]:
                for k in ("path", "styledPath"):
                    if x.get(k):
                        x[k] = "/var/lib/library/" + os.path.relpath(x[k], root).replace(os.sep, "/")
            for x in row["fontAssets"]:
                x["id"] = str(uuid.uuid4())

        def before_053(row):
            """An export of a catalog from before it kept styled subtitles: neither field, and no fonts."""
            for x in row["subtitleAssets"]:
                x.pop("styledPath"), x.pop("styledFormat")
            row.pop("fontAssets")

        def styled_of(name, **values):
            return lambda row: next(x for x in row["subtitleAssets"] if os.path.basename(x["path"]) == name).update(values)

        def font(ordinal, **values):
            return lambda row: next(x for x in row["fontAssets"] if x["ordinal"] == ordinal).update(values)

        code, text = compare(lambda row: None)
        t.ok("a tree and the rows it rebuilds to agree, scripts and fonts and all",
             code == 0 and "the tree and the database agree" in text, text)
        code, text = compare(elsewhere)
        t.ok("and agree with the catalog's rows, the library mounted elsewhere: a script's path moves with its "
             "subtitle's", code == 0 and "the tree and the database agree" in text, text)
        code, text = compare(before_053)
        t.ok("and with an export from before the catalog kept them", code == 0 and "the tree and the database agree" in text,
             text)
        name = os.path.basename(sub["path"])
        code, text = compare(styled_of(name, styledPath=None, styledFormat=None))
        t.ok("a catalog that does not know a subtitle's script differs in its format",
             code == 1 and "subtitleAssets.styledFormat: 1 difference(s)" in text and "styledPath" not in text, text)
        code, text = compare(styled_of(name, styledPath=os.path.join(vp, "subs", "7.ass")), "--ignore-fields", "id,hash")
        t.ok("and where paths are compared, a script's path is", code == 1 and "subtitleAssets.styledPath: 1 difference(s)"
             in text, text)
        code, text = compare(lambda row: row["fontAssets"].pop())
        t.ok("a font the catalog has no row of is a difference", code == 1 and "fontAssets: 1 difference(s)" in text, text)
        code, text = compare(lambda row: (font(0, names=["Example Sans"])(row), font(2, format="otf")(row)))
        t.ok("and so are a font's names and its format", code == 1 and "fontAssets.names: 1 difference(s)" in text
             and "fontAssets.format: 1 difference(s)" in text, text)
        code, text = compare(lambda row: [x.update(versionId="c3c3c3c3-0000-4000-8000-0000000000c3") for x in row["fontAssets"]])
        t.ok("and fonts of another version's package", code == 1 and "fontAssets.versionId: 2 difference(s)" in text, text)


def taken_in_version(root):
    """The example episode whose version is taken in before anything packaged it — its record and its
    original alone, nothing else of the episode's to play — and that version's folder."""
    for vp in sorted(glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*", "versions", "*"))):
        if not os.path.exists(os.path.join(vp, "package.json")) and jload(os.path.join(vp, "version.json"))["originalFiles"]:
            return os.path.basename(os.path.dirname(os.path.dirname(vp))), vp
    raise AssertionError("no episode's version is taken in")


def test_attached_taken_in(t):
    """A subtitle attached to a version taken in before anything packaged it, whose original the title
    plays from, lies in the version's subs/ as one beside a package does: the media check and the
    validator count it and hold its bytes to its name, and find nothing unfinished there; the rebuild
    gives it the row it gives one beside a package, while no package of the title plays, and --compare
    finds the catalog's rows of them as the tree holds them. Beside a package that plays, what a version
    taken in holds in its subs/ is no row: the catalog's attached subtitles are that package's version's."""
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        iid, vp = taken_in_version(root)
        vid = os.path.basename(vp)
        german = attach_subtitle(vp)
        hans = attach_subtitle(vp, "WEBVTT\n\n00:00:03.000 --> 00:00:04.000\n[Music]\n", "zh-hans", forced=True, sdh=True)
        code, text = run(MEDIA_CHECK, "--checksums", root)
        t.ok("the media check counts the subtitles attached to a version taken in, their bytes their names'",
             code == 0 and text.strip().endswith("OK") and "'attached': 2" in text, text)
        if have_jsonschema():
            code, text = run(VALIDATOR, "--check-checksums", root)
            t.ok("and so does the validator, which finds no package that never finished in the version taken in",
                 code == 0 and text.strip().endswith("OK") and "'attached': 2" in text
                 and "a package that never finished" not in text, text)
        else:
            t.skip("and so does the validator, which finds no package that never finished in the version taken in",
                   "jsonschema is not importable here")
        rows, _ = rows_of(root)
        mine = sorted((x for x in rows[iid]["subtitleAssets"] if x["sha256"]), key=lambda x: x["language"])
        t.eq("the rebuild gives each the row it gives one beside a package, the version it follows the one taken in",
             [{k: v for k, v in x.items() if k != "id"} for x in mine],
             [{"path": german, "format": "webvtt", "language": "de", "label": None, "isDefault": False, "isSdh": False,
               "origin": None, "versionId": vid, "sha256": "sha256:" + digest(german), "attachedBy": None,
               "attachedAt": None, "styledPath": None, "styledFormat": None},
              {"path": hans, "format": "webvtt", "language": "zh-Hans", "label": None, "isDefault": False, "isSdh": True,
               "origin": None, "versionId": vid, "sha256": "sha256:" + digest(hans), "attachedBy": None,
               "attachedAt": None, "styledPath": None, "styledFormat": None}])

        def compare(change):
            export = {"exportedAt": "2026-10-22T12:00:00Z", "items": json.loads(json.dumps(list(rows.values()))),
                      "deletedItems": []}
            change(next(r for r in export["items"] if r["id"] == iid))
            path = os.path.join(tmp, "catalog.json")
            jwrite(path, export)
            return run(REBUILD, root, "--compare", path, "--text-language", "en")

        def as_the_catalog_holds(*files):
            """The title's rows as the catalog keeps them: its own, and a row of each of files as
            katalog-manager writes one when it attaches it — how it was made, its label, who attached it
            and when, which no record holds, and its hash as the column has it — the library mounted
            elsewhere. The rows of the tree's own rebuild are no part of it."""
            def change(row):
                own = [x for x in row["subtitleAssets"] if not x["sha256"]]
                for f, language, sdh in files:
                    own.append({"id": str(uuid.uuid4()), "path": f, "format": "webvtt", "language": language,
                                "label": "AI", "isDefault": False, "isSdh": sdh, "origin": "translated",
                                "versionId": vid, "sha256": digest(f), "attachedBy": "sample-addon",
                                "attachedAt": "2026-10-22T10:15:00.123+02:00"})
                for x in own:
                    x["path"] = "/var/lib/library/" + os.path.relpath(x["path"], root).replace(os.sep, "/")
                row["subtitleAssets"] = own
            return change

        code, text = compare(as_the_catalog_holds((german, "de", False), (hans, "zh-Hans", True)))
        t.ok("and --compare finds the catalog's rows of them as the tree holds them",
             code == 0 and "the tree and the database agree" in text, text)
        code, text = compare(as_the_catalog_holds((german, "de", False)))
        t.ok("one of them the catalog has no row of is a difference of attached subtitles, as beside a package",
             code == 1 and "attachedSubtitles: 1 difference(s)" in text and "subtitleAssets" not in text, text)
        with open(german, "ab") as f:
            f.write(b"Guten Abend\n")
        code, text = run(MEDIA_CHECK, "--checksums", root)
        t.ok("an attached subtitle of a version taken in whose bytes are not its name's is a problem of its own",
             code != 0 and "an attached subtitle whose bytes hash to" in text, text)
        if have_jsonschema():
            code, text = run(VALIDATOR, "--check-checksums", root)
            t.ok("to the validator too", code != 0 and "an attached subtitle whose bytes hash to" in text, text)
        else:
            t.skip("to the validator too", "jsonschema is not importable here")

    # beside a package that plays, a version taken in: the movie's version that keeps its originals, its
    # package gone, beside the one whose package is the only copy
    with tempfile.TemporaryDirectory() as tmp:
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        movie = glob.glob(os.path.join(root, "movies", "*", "*"))[0]
        vp = next(v for v in sorted(glob.glob(os.path.join(movie, "versions", "*")))
                  if jload(os.path.join(v, "version.json"))["originalFiles"]
                  and all(os.path.isfile(os.path.join(v, n)) for n in jload(os.path.join(v, "version.json"))["originalFiles"]))
        for name in ("hls", "subs", "trickplay", "package.json", "checksums.sha256", ".complete"):
            p = os.path.join(vp, name)
            if os.path.isdir(p):
                shutil.rmtree(p)
            elif os.path.exists(p):
                os.unlink(p)
        before, _ = rows_of(root)
        attach_subtitle(vp)
        rows, _ = rows_of(root)
        iid = os.path.basename(movie)
        t.ok("beside a package that plays, the subtitle a version taken in holds is no row of the title's",
             not any(x["sha256"] for x in rows[iid]["subtitleAssets"]) and rows[iid] == before[iid],
             rows[iid]["subtitleAssets"])


# ---------------------------------------------------------------- sweeping an extra that never finished
X_BESIDE = "44444444-0000-4000-8000-00000000000e"         # an extra's package that never finished beside its original
X_RECORDED = "55555555-0000-4000-8000-00000000000e"       # a packaged extra that wrote its record and kept no original
X_NOTHING_WROTE = "66666666-0000-4000-8000-00000000000e"  # part of an extra's package, and no record
X_UNPACKAGED = "77777777-0000-4000-8000-00000000000e"     # an extra with no package whose writer never finished


def extra_garbage(tmp, age=True):
    """The examples with every kind of extra that never finished beside the movie's featurette, and
    the export of a database that holds every item they hold. Returns the tree, the export's path and
    where each extra is."""
    root = os.path.join(tmp, "library")
    shutil.copytree(EXAMPLES, root)
    movie = glob.glob(os.path.join(root, "movies", "*", "*"))[0]
    featurette = extra_of(root, "featurette")
    record = jload(os.path.join(featurette, "extra.json"))
    original = record["originalFiles"][0]

    def copy(xid, drop, **fields):
        xp = os.path.join(movie, "extras", xid)
        shutil.copytree(featurette, xp)
        for name in drop:
            p = os.path.join(xp, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.unlink(p)
        if os.path.isfile(os.path.join(xp, "extra.json")):
            jwrite(os.path.join(xp, "extra.json"), dict(record, extraId=xid, **fields))
        return xp

    where = {"featurette": featurette, "bts": glob.glob(os.path.join(root, "series", "*", "*", "extras", "*"))[0],
             "movie": movie, "original": original,
             "beside": copy(X_BESIDE, (".complete", "package.json")),
             "recorded": copy(X_RECORDED, (".complete", "package.json", "checksums.sha256", original), originalFiles=[],
                              originals=[]),
             "nothing wrote": copy(X_NOTHING_WROTE, (".complete", "package.json", "checksums.sha256", original,
                                                     "extra.json", "subs", "trickplay")),
             "unpackaged": copy(X_UNPACKAGED, (".complete", "package.json", "checksums.sha256", "hls", "subs", "trickplay"))}
    rows, _ = rows_of(EXAMPLES)
    export = os.path.join(tmp, "catalog.json")
    jwrite(export, {"exportedAt": "2026-10-01T12:00:00Z", "items": list(rows.values()), "deletedItems": []})
    if age:
        aged(root)
    return root, export, where


def test_sweep_extras(t):
    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = extra_garbage(tmp)
        expected = sorted([os.path.join(where["beside"], n) for n in ("checksums.sha256", "hls", "subs", "trickplay")]
                          + [where["recorded"], where["nothing wrote"]])
        before = stamps(root)
        code, text = run(SWEEP, root, "--export", export)
        t.eq("a dry run finds the package of every extra that never finished, and nothing else in an extra",
             swept(text, root), expected)
        t.ok("and says why each one is garbage",
             "no .complete and no extra.json: nothing can have known it" in text
             and "no .complete, no original, and nothing names it" in text
             and "the extra's package never finished beside the original" in text, text)
        t.ok("an extra that holds no package is left alone, finished or not, and the one that never finished is said",
             any(line.startswith(os.path.relpath(where["unpackaged"], root)) and "holds no package" in line
                 for line in left_alone(text)) and not any(where["featurette"] in p or where["bts"] in p
                                                          for p in swept(text, root)), text)
        t.ok("and the dry run changes nothing", code == 0 and stamps(root) == before, text)

        code, text = run_piped(SWEEP, root, "--export", export, "--apply")
        t.ok("--apply, piped into a pod's Python, removes exactly those", code == 0
             and not any(os.path.lexists(e) for e in expected) and "removed 6 target(s)" in text
             and no_quarantine(root), text)
        t.ok("the record and the original beside the unfinished package stay",
             os.path.isfile(os.path.join(where["beside"], "extra.json"))
             and os.path.isfile(os.path.join(where["beside"], where["original"])))
        after = stamps(root)
        t.ok("and every finished extra is exactly as it was",
             all(after.get(k) == v for k, v in before.items()
                 if os.path.join(root, k).startswith((where["featurette"] + os.sep, where["bts"] + os.sep))))
        code, text = run(SWEEP, root, "--export", export)
        t.ok("and a second sweep finds nothing", code == 0 and swept(text, root) == [], text)

    def refused(name, change, phrase, what="recorded", export_too=True, age_after=False):
        with tempfile.TemporaryDirectory() as tmp:
            root, export, where = extra_garbage(tmp)
            change(root, export, where)
            if age_after:
                aged(root)
            code, text = run(SWEEP, root, *(("--export", export) if export_too else ()))
            t.ok(f"the sweep leaves alone {name}", code == 0 and where[what] not in swept(text, root)
                 and any(phrase in line for line in left_alone(text)), text)

    def decide(w, decision):
        meta = os.path.join(w["movie"], "metadata.json")
        doc = jload(meta)
        doc["library"]["extras"][X_RECORDED] = decision
        jwrite(meta, doc)

    def mention(export):
        doc = jload(export)
        doc["items"][0]["playbackAssets"].append({"id": "x", "kind": "packaged", "path": f"/library/extras/{X_RECORDED}/package.json"})
        jwrite(export, doc)

    refused("an unfinished extra the projection names", lambda r, e, w: decide(w, {"hidden": True}),
            "metadata.json names it", age_after=True)
    refused("an unfinished extra the database names", lambda r, e, w: mention(e), "the export names it")
    refused("an unfinished extra written to within the grace",
            lambda r, e, w: os.utime(os.path.join(w["recorded"], "extra.json"), None), "written to within the grace period")
    refused("an unfinished extra holding a file the sweep cannot classify",
            lambda r, e, w: open(os.path.join(w["recorded"], "notes.txt"), "w").write("x"), "cannot classify", age_after=True)
    refused("an unfinished extra whose record cannot be read",
            lambda r, e, w: open(os.path.join(w["recorded"], "extra.json"), "w").write("not JSON"), "cannot be read",
            age_after=True)
    refused("an unfinished extra that wrote its record, without an export to say the database does not know it",
            lambda r, e, w: None, "without --export the sweep cannot tell", export_too=False)
    def under_episode(r, e, w):
        w["episode's"] = os.path.join(glob.glob(os.path.join(r, "series", "*", "*", "episodes", "*"))[0], "extras",
                                      X_NOTHING_WROTE)
        shutil.copytree(w["nothing wrote"], w["episode's"])

    refused("an extras/ folder under an episode", under_episode, "an extras/ folder under an episode",
            what="episode's", age_after=True)

    # ---- checked again in the quarantine, against what is true by then
    sw = load_tool(SWEEP)
    now = datetime.datetime.now(datetime.timezone.utc)
    for name, late, why in (
            ("an unfinished extra the projection names by the time it is checked is put back",
             lambda w: decide(w, {"order": 3}), "metadata.json names it"),
            ("an extra whose package finished by the time it is checked gets its package back",
             lambda w: open(os.path.join(w["beside"], ".complete"), "w").write("sha256:" + "0" * 64 + "\n"),
             "its extra has finished since")):
        with tempfile.TemporaryDirectory() as tmp:
            root, export, where = extra_garbage(tmp)
            s = sw.Sweep(root, sw.References(root, export), 86400, now)
            s.run()
            a = sw.Apply(s)
            check = a.finish

            def checked_late(q, late=late, where=where, check=check):
                late(where)
                check(q)
            a.finish = checked_late
            a.run(now)
            back = where["recorded"] if "projection" in name else os.path.join(where["beside"], "hls")
            t.ok(name, os.path.exists(back) and any(why in n for n in a.put_back)
                 and no_quarantine(root), a.put_back)

    # ---- the folder of an extra an extra-removed event retired, still on storage
    def retired_garbage(tmp):
        """The examples with the folder of the trailer's old extra still there: the extra-removed event
        retired it, and the writer that packaged the trailer into a new folder left the old one."""
        root = os.path.join(tmp, "library")
        shutil.copytree(EXAMPLES, root)
        movie = glob.glob(os.path.join(root, "movies", "*", "*"))[0]
        event = glob.glob(os.path.join(movie, "events", "*-extra-removed", "event.json"))[0]
        xid = jload(event)["extraId"]
        old = os.path.join(movie, "extras", xid)
        shutil.copytree(extra_of(root, "trailer"), old)
        for name in (".complete", "package.json", "hls", "trickplay"):
            p = os.path.join(old, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.unlink(p)
        jwrite(os.path.join(old, "extra.json"), dict(jload(os.path.join(old, "extra.json")), extraId=xid))
        rows, _ = rows_of(EXAMPLES)
        export = os.path.join(tmp, "catalog.json")
        jwrite(export, {"exportedAt": "2026-10-01T12:00:00Z", "items": list(rows.values()), "deletedItems": []})
        aged(root)
        return root, export, {"old": old, "movie": movie, "event": event, "xid": xid}

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = retired_garbage(tmp)
        before = stamps(root)
        code, text = run(SWEEP, root, "--export", export)
        t.eq("the folder of an extra an event removed is garbage, once the removal is older than the grace",
             swept(text, root), [where["old"]])
        t.ok("and the sweep says which event says so",
             "removed extra: an extra-removed event of 2026-09-19T10:05:00Z says it is no longer part of the item" in text, text)
        code, text = run_piped(SWEEP, root, "--export", export, "--apply")
        t.ok("--apply removes it through the quarantine, and nothing else",
             code == 0 and not os.path.exists(where["old"]) and "removed 1 target(s)" in text
             and no_quarantine(root)
             and all(stamps(root).get(k) == v for k, v in before.items() if not k.startswith(
                 os.path.relpath(where["old"], root) + os.sep)), text)

    def kept_alone(name, change, phrase):
        with tempfile.TemporaryDirectory() as tmp:
            root, export, where = retired_garbage(tmp)
            change(root, export, where)
            code, text = run(SWEEP, root, "--export", export)
            t.ok(f"the sweep leaves alone {name}", code == 0 and where["old"] not in swept(text, root)
                 and any(phrase in line for line in left_alone(text)), text)

    def decided(w):
        meta = os.path.join(w["movie"], "metadata.json")
        doc = jload(meta)
        doc["library"]["extras"][w["xid"]] = {"hidden": True}
        jwrite(meta, doc)
        aged(w["movie"])

    def export_edit_names(export, xid):
        doc = jload(export)
        doc["items"][0]["playbackAssets"].append({"id": "x", "kind": "packaged", "path": f"/library/extras/{xid}/package.json"})
        jwrite(export, doc)

    kept_alone("a removed extra whose removal is younger than the grace",
               lambda r, e, w: jwrite(w["event"], dict(jload(w["event"]), at=(datetime.datetime.now(datetime.timezone.utc)
                                                                            - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"))),
               "within the grace period")
    kept_alone("a removed extra's folder written to within the grace",
               lambda r, e, w: os.utime(os.path.join(w["old"], "extra.json"), None), "written to within the grace period")
    kept_alone("a removed extra the projection still names", lambda r, e, w: decided(w), "metadata.json names it")
    kept_alone("a removed extra the database still names",
               lambda r, e, w: export_edit_names(e, w["xid"]), "the export names it")
    kept_alone("a removed extra a note names",
               lambda r, e, w: (write_event(w["movie"], {"schema": "zaentrum.library.event/2", "eventId": str(uuid.uuid4()),
                                                        "at": "2026-09-21T10:00:00Z", "by": "test", "kind": "note",
                                                        "extraId": w["xid"], "reason": "a person looked at it"}),
                                aged(w["movie"])), "names it")

    with tempfile.TemporaryDirectory() as tmp:
        root, export, where = retired_garbage(tmp)
        s = sw.Sweep(root, sw.References(root, export), 86400, now)
        s.run()
        a = sw.Apply(s)
        check = a.finish

        def named_late(q):
            decided(where)
            check(q)
        a.finish = named_late
        a.run(now)
        t.ok("a removed extra the projection names by the time it is checked is put back",
             os.path.isdir(where["old"]) and any("metadata.json names it" in n for n in a.put_back), a.put_back)


# ---------------------------------------------------------------- the media check
def test_media_check(t):
    def case(name, expect_ok, change, phrase="", extra=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "library")
            shutil.copytree(EXAMPLES, root)
            change(root)
            code, text = run(MEDIA_CHECK, *extra, root)
            good = (code == 0) == expect_ok and phrase in text and "Traceback" not in text
            t.ok(f"the media check {'accepts' if expect_ok else 'catches'}: {name}", good, text)

    def movie(root):
        return glob.glob(os.path.join(root, "movies", "*", "*"))[0]

    def kept_version(root):
        for vp in sorted(glob.glob(os.path.join(movie(root), "versions", "*"))):
            if jload(os.path.join(vp, "version.json"))["originalFiles"]:
                return vp
        raise AssertionError("no version keeps an original")

    def package_version(root):
        return sorted(glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*", "versions", "*")))[0]

    case("an untouched example tree", True, lambda r: None, "OK", ("--checksums",))

    def as_poster(*kinds):
        """The movie's images of kinds made the poster's bytes: entries sharing the poster's file, and
        the files they named before left for the sweep."""
        def change(r):
            mp = os.path.join(movie(r), "metadata.json")
            doc = jload(mp)
            poster = next(i for i in doc["images"] if i["kind"] == "poster")
            facts = {k: poster[k] for k in ("file", "sha256", "contentType", "sizeBytes", "width", "height")}
            doc["images"] = [dict(i, **facts) if i["kind"] in kinds else i for i in doc["images"]] + \
                [dict(poster, kind=k, primary=False) for k in kinds if k not in {i["kind"] for i in doc["images"]}]
            jwrite(mp, doc)
        return change
    case("a backdrop that is the poster: two kinds sharing one file", True, as_poster("backdrop"), "OK")
    case("three kinds sharing one file", True, as_poster("backdrop", "logo"), "OK")

    def poster_twice(r):
        mp = os.path.join(movie(r), "metadata.json")
        doc = jload(mp)
        doc["images"].append(next(i for i in doc["images"] if i["kind"] == "poster"))
        jwrite(mp, doc)
    case("one kind listing a file twice", False, poster_twice, "listed twice in metadata.json as a poster")
    case("an image a record names is gone", False,
         lambda r: os.unlink(glob.glob(os.path.join(movie(r), "metadata", "*"))[0]),
         "listed in metadata.json but not there")
    case("an image that is not named by its own content", False, lambda r: rename_image(movie(r)),
         "not named by the hash of its own content")
    case("an image that no record names", False,
         lambda r: open(os.path.join(movie(r), "metadata", "stray.jpg"), "wb").write(b"\xff\xd8"),
         "not listed in metadata.json")
    case("an image a later projection dropped, as a note for the sweep", True,
         lambda r: open(os.path.join(movie(r), "metadata", hashlib.sha256(b"\xff\xd8dropped").hexdigest() + ".jpg"),
                        "wb").write(b"\xff\xd8dropped"), "no longer lists; library-v2-sweep.py collects it")
    case("a file that claims a hash it does not have", False,
         lambda r: open(os.path.join(movie(r), "metadata", "b" * 64 + ".jpg"), "wb").write(b"\xff\xd8other"),
         "not listed in metadata.json")
    case("an original that is not there", False,
         lambda r: os.unlink(os.path.join(kept_version(r),
                                          jload(os.path.join(kept_version(r), "version.json"))["originalFiles"][0])),
         "original file missing")
    case("an original a deletion says is gone but is still there", False, restore_deleted,
         "still here")
    case("an original whose bytes changed", False, lambda r: open(
        os.path.join(kept_version(r),
                     jload(os.path.join(kept_version(r), "version.json"))["originalFiles"][0]), "ab").write(b"x"),
         "bytes")
    case("a package without its .complete marker", False,
         lambda r: os.unlink(os.path.join(package_version(r), ".complete")),
         "only package.json")
    case("a package file the checksums do not list", False,
         lambda r: open(os.path.join(package_version(r), "hls", "v0", "extra.m4s"), "wb").write(b"x"),
         "checksums.sha256 does not list")
    case("a checksums file that lists a file that is not there", False,
         lambda r: os.unlink(os.path.join(package_version(r), "trickplay", "sprite-0000.jpg")),
         "which is not a file of this package")
    case("a package file whose bytes changed", False, lambda r: open(
        os.path.join(package_version(r), "trickplay", "sprite-0000.jpg"), "ab").write(b"x"),
         "does not match its checksum", ("--checksums",))
    case("a rendition folder that is gone", False,
         lambda r: shutil.rmtree(os.path.join(package_version(r), "hls", "a0")),
         "rendition folder hls/a0 is missing")
    case("a subtitle the package names that is gone", False, lambda r: remove_subtitle(r),
         "is missing")

    def names(r, **fields):
        """An episode package naming, beside what it holds, what fields say: a 5.1 companion, a
        subtitle's HLS rendition, a master playlist. A subtitle's is named by the package that has some."""
        vp = next(v for v in sorted(glob.glob(os.path.join(r, "series", "*", "*", "episodes", "*", "versions", "*")))
                  if jload(os.path.join(v, "package.json")).get("subtitles") or not fields.get("subtitles"))
        doc = jload(os.path.join(vp, "package.json"))
        doc["renditions"].update(fields.get("renditions") or {})
        for s, extra in zip(doc["subtitles"], fields.get("subtitles") or []):
            s.update(extra)
        if fields.get("hls"):
            doc["hls"] = fields["hls"]
        jwrite(os.path.join(vp, "package.json"), doc)
        close(vp)
    def deleted_outside(r):
        """The original of an episode version that never kept it, deleted once its package was recorded."""
        vp = next(v for v in sorted(glob.glob(os.path.join(r, "series", "*", "*", "episodes", "*", "versions", "*")))
                  if not jload(os.path.join(v, "version.json"))["originalFiles"])
        write_event(os.path.dirname(os.path.dirname(vp)), {
            "schema": "zaentrum.library.event/2", "eventId": "0e000000-0000-4000-8000-000000000001",
            "at": "2026-09-21T10:00:00Z", "by": "test", "kind": "original-deleted", "versionId": os.path.basename(vp),
            "sourceId": jload(os.path.join(vp, "version.json"))["sourceIds"][0], "accepted": []})
    case("an original a version never kept, deleted once its package was recorded", True, deleted_outside, "OK",
         ("--checksums",))
    case("the work tree beside the record, which is none of it", True, work_tree, "OK", ("--checksums",))
    case("a 5.1 companion whose folder is gone", False,
         lambda r: names(r, renditions={"audioSurround": [{"id": "a9", "dir": "hls/a9", "channels": 6}]}),
         "rendition folder hls/a9 is missing")
    case("a subtitle's HLS rendition that is gone", False,
         lambda r: names(r, subtitles=[{"id": "sub0", "hls": "hls/s9"}]),
         "the HLS rendition hls/s9 of subtitle sub0 is missing")
    case("a subtitle's styled original that is gone", False,
         lambda r: names(r, subtitles=[{"id": "sub0", "styled": {"path": "subs/9.ass", "format": "ass"}}]),
         "the styled original subs/9.ass of subtitle sub0 is missing")

    def fonts_gone(r):
        vp = package_version(r)
        doc = jload(os.path.join(vp, "package.json"))
        doc["fonts"] = [{"path": "subs/fonts/0.ttf", "format": "ttf", "names": [], "sourceStreamIndex": None}]
        jwrite(os.path.join(vp, "package.json"), doc)
        close(vp)
    case("a font file the package names that is gone", False, fonts_gone, "font subs/fonts/0.ttf is missing")
    case("a master playlist that is gone", False,
         lambda r: names(r, hls={"master": "hls/gone.m3u8", "segmentSeconds": 6, "audioGroups": ["audio"],
                                 "subtitleGroup": None}),
         "master playlist hls/gone.m3u8 is missing")
    case("a probe a source record names that is gone", False,
         lambda r: os.unlink(glob.glob(os.path.join(movie(r), "sources", "*", "ffprobe.json"))[0]),
         "probe file a source record names is missing")
    case("a file that is a hard link to another path", False, hard_link, "hard links")
    # ---- every write-once folder proves its records, and each version is one chain
    def first(pattern, root):
        return sorted(glob.glob(os.path.join(root, *pattern.split("/"))))[0]

    def change(path, **fields):
        jwrite(path, dict(jload(path), **fields))

    case("an item record changed after it was written", False,
         lambda r: change(os.path.join(movie(r), "item.json"), title="Another"), "item.json: does not match the checksum")
    case("an item folder without its checksums", False,
         lambda r: os.unlink(os.path.join(movie(r), "checksums.sha256")), "missing: item.json is covered")
    case("an item's checksums listing more than item.json", False,
         lambda r: write_sums(movie(r), ["item.json", "metadata.json"]), "lists metadata.json, which is not item.json")
    case("a source record changed after it was written", False,
         lambda r: change(first("sources/*/source.json", movie(r)), takenBy="someone else"),
         "source.json: does not match the checksum")
    case("a source's checksums without its probe", False,
         lambda r: write_sums(os.path.dirname(first("sources/*/ffprobe.json", movie(r))), ["source.json"]),
         "does not list ffprobe.json")
    case("a source in the layout before each source was a folder", False,
         lambda r: shutil.move(first("sources/*/source.json", movie(r)),
                               os.path.dirname(first("sources/*/source.json", movie(r))) + ".json"),
         "not a sources/<sourceId>/ folder (library-v2-upgrade.py")
    case("an event changed after it was written", False,
         lambda r: change(first("events/*/event.json", movie(r)), reason="changed afterwards"),
         "event.json: does not match the checksum")
    case("an event folder without its checksums", False,
         lambda r: os.unlink(first("events/*/checksums.sha256", movie(r))), "missing: event.json is covered")
    case("an event in the layout before each event was a folder", False,
         lambda r: shutil.move(first("events/*/event.json", movie(r)),
                               os.path.join(movie(r), "events", "20260920T081500Z-original-deleted.json")),
         "not an events/<YYYYMMDDTHHMMSSZ>-<eventId8>-<kind>/ folder (library-v2-upgrade.py")
    case("a version record changed after its package completed", False,
         lambda r: change(os.path.join(kept_version(r), "version.json"), runtimeMs=1),
         "version.json: does not match the checksum checksums.sha256 recorded for it: changed after the package")
    case("a version's checksums that do not list version.json", False,
         lambda r: relist(kept_version(r), [n for n in listing(kept_version(r)) if n != "version.json"]),
         "does not list version.json")
    case("a version's checksums listing the marker above them", False,
         lambda r: relist(kept_version(r), listing(kept_version(r)) + [".complete"]), "lists .complete, a link of the chain")
    case("a package record changed after it completed", False,
         lambda r: change(os.path.join(kept_version(r), "package.json"), packagedBy="someone else"),
         "does not name this package.json")
    case("a marker that is not a hash", False,
         lambda r: open(os.path.join(kept_version(r), ".complete"), "w").write("packager example\n"),
         "not sha256:<hex> of package.json")
    case("a checksums total that leaves out version.json", False,
         lambda r: (change(os.path.join(kept_version(r), "package.json"), checksums=dict(
             jload(os.path.join(kept_version(r), "package.json"))["checksums"],
             bytes=jload(os.path.join(kept_version(r), "package.json"))["checksums"]["bytes"]
             - os.path.getsize(os.path.join(kept_version(r), "version.json")))), close(kept_version(r))),
         "the files it lists total")
    case("a portrait a person record names that is gone", False,
         lambda r: os.unlink(glob.glob(os.path.join(r, "people", "*", "*", "*.jpg"))[0]),
         "image listed in person.json but not there")
    case("a stray file in a person's folder", False,
         lambda r: open(os.path.join(glob.glob(os.path.join(r, "people", "*", "*"))[0], "notes.txt"), "w").write("x"),
         "not person.json and not an image person.json lists")
    case("a portrait that is a hard link to another path", False,
         lambda r: os.link(glob.glob(os.path.join(r, "people", "*", "*", "*.jpg"))[0],
                           os.path.join(os.path.dirname(r), "elsewhere")), "hard links")

    # ---- a subtitle attached after the package completed: no file of the package, its name its check
    def attached_changed(vp):
        with open(attach_subtitle(vp), "ab") as f:
            f.write(b"Guten Abend\n")

    def pending_with(vp, change):
        as_pending(vp)
        change(vp)

    def listed_in_chain(vp):
        """An attached subtitle the checksums list, as a fill before the module knew them could have
        hashed one in: a file of the chain from then on."""
        relist(vp, sorted(listing(vp) + [os.path.relpath(attach_subtitle(vp), vp)]))

    case("a subtitle attached after the package completed, outside the checksums, its bytes its name's", True,
         lambda r: attach_subtitle(package_version(r)), "'attached': 1", ("--checksums",))
    case("attached subtitles beside a package whose checksums are pending", True,
         lambda r: pending_with(package_version(r), lambda vp: (attach_subtitle(vp), attach_subtitle(vp, language="en", sdh=True))),
         "'attached': 2", ("--checksums",))
    case("an attached subtitle whose bytes are not the ones its name says", False,
         lambda r: attached_changed(package_version(r)), "an attached subtitle whose bytes hash to", ("--checksums",))
    case("an attached subtitle whose bytes are not its name's, beside a pending package", False,
         lambda r: pending_with(package_version(r), attached_changed), "an attached subtitle whose bytes hash to",
         ("--checksums",))
    case("an attached subtitle whose bytes are not its name's, nothing hashed", True,
         lambda r: attached_changed(package_version(r)), "'attached': 1")
    case("an attached subtitle its checksums list, as a fill hashed it in", True,
         lambda r: listed_in_chain(package_version(r)), "'attached': 0", ("--checksums",))
    case("a file in subs/ named as no attached subtitle is", False,
         lambda r: open(os.path.join(package_version(r), "subs", "attached-abc.de.vtt"), "w").write(SUBTITLE_TEXT),
         "subs/attached-abc.de.vtt: is a file of this package that checksums.sha256 does not list")
    case("an attached subtitle's name in another folder of the package", False,
         lambda r: attach_subtitle(package_version(r), where="trickplay"), "checksums.sha256 does not list")
    case("a file in subs/ named as no attached subtitle is, beside a pending package", False,
         lambda r: pending_with(package_version(r), lambda vp: open(os.path.join(vp, "subs", "notes.vtt"), "w").write("x")),
         "package.json counted")

    # ---- bonus material: finished or saying it is not, its files there and every one of them covered
    def featurette(root):
        """The movie's featurette, kept as its original and as a package of its own."""
        return extra_of(root, "featurette")

    def bts(root):
        """The series' extra, kept only as its original."""
        return extra_of(root, "behind-the-scenes")

    def x_original(xp):
        return os.path.join(xp, jload(os.path.join(xp, "extra.json"))["originalFiles"][0])

    def package_only(r):
        xp = featurette(r)
        os.unlink(x_original(xp))
        change(os.path.join(xp, "extra.json"), originalFiles=[], originals=[])
        relist(xp, [n for n in listing(xp) if os.path.isfile(os.path.join(xp, n))])

    def nothing_kept(r):
        xp = bts(r)
        os.unlink(x_original(xp))
        change(os.path.join(xp, "extra.json"), originalFiles=[], originals=[])
        write_sums(xp, ["extra.json"])

    def recorded_as(r, **fields):
        xp = featurette(r)
        change(os.path.join(xp, "package.json"),
               checksums=dict(jload(os.path.join(xp, "package.json"))["checksums"], **fields))
        close(xp)

    def changed_in_place(p):
        """The same number of bytes, one of them different: only a fingerprint tells."""
        data = open(p, "rb").read()
        with open(p, "wb") as f:
            f.write(data[:-1] + (b"X" if data[-1:] != b"X" else b"Y"))

    def recorded_sha(r):
        """extra.json saying another sha256 of its original, with the checksums written again over it."""
        xp = bts(r)
        doc = jload(os.path.join(xp, "extra.json"))
        doc["originals"][0]["fixity"]["sha256"] = "sha256:" + "0" * 64
        jwrite(os.path.join(xp, "extra.json"), doc)
        write_sums(xp, listing(xp))

    case("an extra's original that is not there", False, lambda r: os.unlink(x_original(bts(r))),
         "an original extra.json names is missing")
    case("an original-only extra's original that grew, without --checksums", False,
         lambda r: open(x_original(bts(r)), "ab").write(b"x"), "bytes, extra.json says")
    case("an original-only extra's original changed in place, by its qh1 and without --checksums", False,
         lambda r: changed_in_place(x_original(bts(r))), "does not match the qh1 fingerprint extra.json wrote down")
    case("an extra's original that is not the sha256 extra.json wrote down", False, recorded_sha,
         "does not match the sha256 extra.json wrote down", ("--checksums",))
    case("an extra's original whose bytes changed", False, lambda r: open(x_original(featurette(r)), "ab").write(b"x"),
         "original.mkv: does not match its checksum", ("--checksums",))
    case("a file of an extra that its checksums do not list", False,
         lambda r: open(os.path.join(featurette(r), "hls", "v0", "seg-0001.m4s"), "wb").write(b"x"),
         "is a file of this extra that checksums.sha256 does not list")
    case("an extra's checksums listing a file that is not there", False,
         lambda r: os.unlink(os.path.join(featurette(r), "subs", "0.vtt")), "lists subs/0.vtt, which is not a file of this extra")
    case("an extra record changed after it was written", False,
         lambda r: change(os.path.join(bts(r), "extra.json"), title="Another"), "extra.json: does not match the checksum")
    case("an extra's checksums listing its package record", False,
         lambda r: relist(featurette(r), listing(featurette(r)) + ["package.json"]), "lists package.json, a link of the chain")
    case("an extra's checksums file that is gone", False,
         lambda r: os.unlink(os.path.join(featurette(r), "checksums.sha256")), "the checksums file of a finished extra is missing")
    case("an extra's checksums file that is not the one package.json recorded", False,
         lambda r: open(os.path.join(featurette(r), "checksums.sha256"), "a").write(f"{'0' * 64}  hls/extra\n"),
         "does not match the sha256 package.json wrote down")
    case("an extra's checksums counted otherwise than they list", False,
         lambda r: recorded_as(r, files=jload(os.path.join(featurette(r), "package.json"))["checksums"]["files"] + 1),
         "files, package.json says")
    case("an extra's checksums total that leaves out its original", False,
         lambda r: recorded_as(r, bytes=jload(os.path.join(featurette(r), "package.json"))["checksums"]["bytes"]
                               - os.path.getsize(x_original(featurette(r)))), "the files it lists total")
    case("an extra's package without its .complete marker", False,
         lambda r: os.unlink(os.path.join(featurette(r), ".complete")), "only package.json")
    case("an extra's package record changed after it completed", False,
         lambda r: change(os.path.join(featurette(r), "package.json"), packagedBy="someone else"),
         "does not name this package.json")
    case("an extra's rendition folder that is gone", False,
         lambda r: shutil.rmtree(os.path.join(featurette(r), "hls", "a0")), "rendition folder hls/a0 is missing")
    case("an extra with neither an original nor a package", False, nothing_kept, "holds neither an original nor a package")
    case("extras in an episode", False,
         lambda r: os.makedirs(os.path.join(glob.glob(os.path.join(r, "series", "*", "*", "episodes", "*"))[0], "extras")),
         "an episode has no extras")
    case("a file among the extra folders", False,
         lambda r: open(os.path.join(os.path.dirname(bts(r)), "loose.json"), "w").write("{}"), "not an extras/<extraId>/ folder")
    case("an extra that never finished, as a note", True, lambda r: os.unlink(os.path.join(bts(r), "checksums.sha256")),
         "an extra that never finished")
    case("an extra whose package never finished, as a note for the sweep", True,
         lambda r: [os.unlink(os.path.join(featurette(r), n)) for n in (".complete", "package.json", "checksums.sha256")],
         "an extra whose package never finished")
    case("an extra kept only as its package", True, package_only, "OK", ("--checksums",))

    def resurrect_extra(r):
        """The folder of the extra the movie's extra-removed event retired, back on storage, full of junk."""
        ev = jload(glob.glob(os.path.join(movie(r), "events", "*-extra-removed", "event.json"))[0])
        xp = os.path.join(movie(r), "extras", ev["extraId"])
        os.makedirs(xp)
        with open(os.path.join(xp, "extra.json"), "w") as f:
            f.write("this is not even JSON")

    case("the folder of an extra an event removed, still on storage: not part of the item, so not checked", True,
         resurrect_extra, "OK", ("--checksums",))


def work_tree(root):
    """.work/ beside movies/, series/ and people/, as the platform keeps the share: arrivals, a worker's
    handoff, a packager's staging, the trash, a quarantine — files a record-reading tool must not see."""
    for rel in ("incoming/Example Film (2024)/Example Film (2024).mkv", "extras/trailers/trailer.mov",
                "inbox/f001aeff-0000-4000-8000-000000000000/renditions.json", "staging/9a2e0000/version/version.json",
                "trash/20261006/0b6c0000/old.mkv", "quarantine/20261006T120000Z/sweep.json"):
        os.makedirs(os.path.dirname(os.path.join(root, ".work", rel)), exist_ok=True)
        with open(os.path.join(root, ".work", rel), "w") as f:
            f.write("not the record\n")


def rename_image(d):
    meta = jload(os.path.join(d, "metadata.json"))
    old = meta["images"][0]["file"]
    new = "a" * 64 + os.path.splitext(old)[1]
    shutil.move(os.path.join(d, "metadata", old), os.path.join(d, "metadata", new))
    meta["images"][0]["file"] = new
    jwrite(os.path.join(d, "metadata.json"), meta)


def restore_deleted(root):
    """Put back an original that an original-deleted event says is gone."""
    ev = jload(glob.glob(os.path.join(root, "movies", "*", "*", "events", "*-original-deleted", "event.json"))[0])
    vp = os.path.join(glob.glob(os.path.join(root, "movies", "*", "*"))[0], "versions", ev["versionId"])
    version = jload(os.path.join(vp, "version.json"))
    with open(os.path.join(vp, version["originalFiles"][0]), "wb") as f:
        f.write(b"back from the dead")


def remove_subtitle(root):
    for vp in sorted(glob.glob(os.path.join(root, "series", "*", "*", "episodes", "*", "versions", "*"))):
        package = jload(os.path.join(vp, "package.json"))
        if package.get("subtitles"):
            os.unlink(os.path.join(vp, package["subtitles"][0]["path"]))
            return
    raise AssertionError("no package with a subtitle")


def hard_link(root):
    d = glob.glob(os.path.join(root, "movies", "*", "*"))[0]
    image = glob.glob(os.path.join(d, "metadata", "*"))[0]
    os.link(image, os.path.join(os.path.dirname(root), "elsewhere"))


def main():
    """Every section, or with arguments only the sections whose name contains one of them."""
    t = Tally()
    wanted = sys.argv[1:]
    for section, fn in (("the pieces", test_pieces), ("the records the packager writes", test_records),
                        ("closed captions and fields", test_captions_and_fields),
                        ("the caption plan and the shared gate", test_plan_and_gate),
                        ("a read that says nothing clearly", test_unclear_read),
                        ("closed captions said anywhere", test_said_anywhere),
                        ("windows of the file they name", test_windows_of_the_file),
                        ("every frame of the file, or its fields are not known", test_frames_of_the_file),
                        ("the values of a read-through", test_values_of_a_read_through),
                        ("a signature beside a scan", test_signature_beside_a_scan),
                        ("a probe of another file", test_another_probe),
                        ("the essence is computed, not taken", test_essence_computed),
                        ("what a package has less of, one by one", test_compared_one_by_one),
                        ("what a probe tells of an original, and what it can't", test_told_of_the_original),
                        ("a variable rate and colour detail", test_variable_rate_and_colour),
                        ("where a sound starts, the pictures and the lines", test_starts_pictures_and_lines),
                        ("the number of the record logic", test_record_logic_number),
                        ("where what a scan reads of a file ends", test_contents_end),
                        ("a copy, HDR10+, two files, chapters and the whole file", test_whole_and_parts),
                        ("ordinary files", test_ordinary_files),
                        ("a disk that fails under a scan", test_a_disk_that_fails),
                        ("the gate's film, numbers and counts", test_gate_film_and_counts),
                        ("records no writer gives", test_misshapen),
                        ("the example tree", test_round_trip),
                        ("a record proves itself", test_proves_itself), ("the work tree beside the record", test_work_tree),
                        ("applying events", test_events), ("an orphan, a loss, a missing record", test_compare),
                        ("the catalog's own export", test_export_sample),
                        ("v1 -> v2", test_from_v1),
                        ("catalog -> v2", test_from_catalog), ("an image of several kinds", test_images_of_several_kinds),
                        ("the arrivals are not the record", test_arrivals),
                        ("the platform's library, staged and adopted", test_platform),
                        ("the platform's library, staged beside the old one", test_platform_beside_the_old),
                        ("the platform's library, its originals linked where the disk is", test_platform_prelinked),
                        ("probes taken several at a time, and kept", test_platform_probes),
                        ("a store the adopt could not move", test_platform_not_writable),
                        ("what the platform's library cannot hold", test_platform_problems),
                        ("one file, several episodes, staged; a disc image left out", test_platform_covers),
                        ("a downloaded trailer -> an extra", test_from_catalog_extras),
                        ("credits: a role, the source's own words, one order", test_credits), ("people", test_people),
                        ("the people list in full", test_people_in_full),
                        ("projecting again, and nothing else", test_projections_only),
                        ("the marks follow the database", test_marks),
                        ("a text as a record keeps it", test_text_form),
                        ("upgrading a tree in place", test_upgrade),
                        ("neutral names for a tree from before", test_neutral_names), ("sweeping garbage", test_sweep),
                        ("sweeping a version an event removed", test_sweep_removed_versions),
                        ("sweeping an extra that never finished", test_sweep_extras),
                        ("subtitles attached after the package completed", test_attached_subtitles),
                        ("an attached subtitle's row, and the compare", test_attached_rows),
                        ("a styled subtitle's script and the package's fonts, and the compare", test_styled_rows),
                        ("subtitles attached to a version taken in", test_attached_taken_in),
                        ("the media check", test_media_check)):
        if wanted and not any(w in section for w in wanted):
            continue
        print(f"\n--- {section}")
        try:
            fn(t)
        except Exception as e:
            t.ok(f"{section} ran to the end", False, f"{type(e).__name__}: {e}")
    print(f"\n{t.passed} passed, {t.failed} failed, {t.skipped} skipped")
    sys.exit(1 if t.failed else 0)


if __name__ == "__main__":
    main()
