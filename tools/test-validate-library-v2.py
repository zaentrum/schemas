#!/usr/bin/env python3
"""Prove that validate-library-v2.py rejects broken libraries and accepts valid variations.

Each case copies library/v2/examples into a temporary folder, changes one thing, runs the
validator, and checks the exit code and a phrase of the reason. Every rule the validator carries
has a case here that fails without it. Run from anywhere; exits non-zero when any case behaves
unexpectedly. Words on the command line run only the cases whose names contain one of them.
"""
import glob, hashlib, json, os, shutil, subprocess, sys, tempfile, uuid

TOOLS = os.path.dirname(os.path.abspath(__file__))
EXAMPLES = os.path.join(TOOLS, "..", "library", "v2", "examples")
VALIDATOR = os.path.join(TOOLS, "validate-library-v2.py")
NOWHERE = "00000000-0000-4000-8000-000000000000"


# ---------------------------------------------------------------- finding things in the fixture
def only(pattern, root):
    hits = glob.glob(os.path.join(root, pattern))
    assert len(hits) == 1, (pattern, hits)
    return hits[0]


def movie(root):
    return only("movies/*/*", root)


def series(root):
    return only("series/*/*", root)


def episode(root, number):
    for p in sorted(glob.glob(os.path.join(series(root), "episodes", "*"))):
        if json.load(open(os.path.join(p, "item.json")))["episodeNumber"] == number:
            return p
    raise AssertionError(f"no episode {number}")


def version_dirs(d):
    return sorted(glob.glob(os.path.join(d, "versions", "*")))


def version_of(d, keeps_original):
    """The version folder that does (or does not) hold its originals on disk."""
    for vp in version_dirs(d):
        v = json.load(open(os.path.join(vp, "version.json")))
        here = bool(v["originalFiles"]) and all(os.path.isfile(os.path.join(vp, n)) for n in v["originalFiles"])
        if here == keeps_original:
            return vp
    raise AssertionError(f"no version with keeps_original={keeps_original} in {d}")


def kept(root):
    """The movie version that still has its originals — the director's cut, split across two files."""
    return version_of(movie(root), True)


def gone(root):
    """The movie version whose original was deleted: only the package is left."""
    return version_of(movie(root), False)


def primary(d):
    """The version the projection says plays when the viewer does not choose."""
    return os.path.join(d, "versions", json.load(open(meta(d)))["library"]["primaryVersionId"])


def superseded(root):
    """The episode version whose package was replaced by one in a newer folder."""
    ev = json.load(open(supersede(root)))
    return os.path.join(episode(root, 2), "versions", ev["versionId"])


def originals(vp):
    return json.load(open(ver(vp)))["originalFiles"]


def item(d):
    return os.path.join(d, "item.json")


def meta(d):
    return os.path.join(d, "metadata.json")


def ver(vp):
    return os.path.join(vp, "version.json")


def pkg(vp):
    return os.path.join(vp, "package.json")


def deletion(root):
    return only("movies/*/*/events/*-original-deleted/event.json", root)


def removal(root):
    return only("movies/*/*/events/*-version-removed/event.json", root)


def supersede(root):
    return only("series/*/*/episodes/*/events/*-package-superseded/event.json", root)


def episode_source(root, number):
    return sorted(glob.glob(os.path.join(episode(root, number), "sources", "*", "source.json")))[0]


def movie_source(root):
    """The source record of the movie's deleted theatrical original: the one with a probe."""
    return sorted(glob.glob(os.path.join(movie(root), "sources", "*", "source.json")))[0]


def gone_sources(root):
    """The probed source records of the movie version whose original was deleted."""
    v = json.load(open(ver(gone(root))))
    paths = [os.path.join(movie(root), "sources", s, "source.json") for s in v["sourceIds"]]
    return [p for p in paths if os.path.isfile(p) and json.load(open(p)).get("streams")]


def picture(d):
    return next(x for x in d["streams"] if x["type"] == "video" and not x["dispositions"].get("attachedPic"))


PLACES = (0.0, 0.1, 0.3, 0.5, 0.7, 0.9)
MOVIE_LENGTH = 734.0  # the movie's deleted original's length, as its record and its probe give it


def windows(shows=(), failed=(), start=0.0, length=MOVIE_LENGTH):
    """The plan's six caption windows of a picture of length seconds from 0 - the movie's deleted original by
    default -, 2 s (48 frames at 24 a second) at its start and at 10 to 90 % of it, each but the start at most
    30 s short of its end, moved by start: those at the fractions shows names show captions, those at failed
    could not be read."""
    places = [0.0] + [min(f * length, length - 30) for f in PLACES[1:]]
    return [{"at": f, "start": round(start + p, 3), "end": round(start + p + (0 if f in failed else 2), 3),
             "frames": 0 if f in failed else 48, "captions": f in shows and f not in failed, "interlacedFrames": 0}
            for f, p in zip(PLACES, places)]


def read_of(length=MOVIE_LENGTH, gop=2.0, **kw):
    """A read by the plan of a picture of length seconds from 0: its windows (windows), the span it measured, the
    probe's, and its gop."""
    return {"windows": windows(length=length, **kw), "span": {"start": 0.0, "end": length}, "gop": gop}


def picture_read(length=MOVIE_LENGTH, gop=2.0, file=None, **kw):
    """A record's picture's keys of a read by the plan (read_of): captionWindows, captionSpan, captionGop, and the file
    it was read of (captionSizeBytes, captionQh1), the movie's deleted original by default."""
    r, file = read_of(length, gop, **kw), file or MOVIE_FILE
    return {"captionWindows": r["windows"], "captionSpan": r["span"], "captionGop": r["gop"],
            "captionSizeBytes": file["sizeBytes"], "captionQh1": file["qh1"]}


def knows_captions(path, has=False, shows=None):
    """A source record whose picture's caption read was made by the plan over the span its probe gives, every
    window read: they show captions (at the fractions shows names, or at all of them) or none."""
    def change(d):
        r = picture_read(d["container"]["durationMs"] / 1000, file=read_file(d),
                         shows=shows if shows is not None else (PLACES if has else ()))
        captions = any(x["captions"] for x in r["captionWindows"])
        picture(d).update(closedCaptions=captions, **r)
        d["essence"].update(closedCaptions=captions, closedCaptionsKnown=True)
    edit(path, change)


def carries(vp, shows, offset=None, encoder=None):
    """A package whose top rendition was read at the times of the source's windows, on a timeline offset
    seconds ahead of the original's (its timestampOffset): those at shows show captions."""
    def change(d):
        w = windows(shows, start=offset or 0.0)
        d["renditions"]["video"][0].update(closedCaptions=bool(shows), captionWindows=w,
                                           **({} if offset is None else {"timestampOffset": offset}),
                                           **({} if encoder is None else {"encoder": encoder}))
        d["essence"].update(closedCaptions=bool(shows))
    edit(pkg(vp), change)


def in_fields(path):
    """A source record of an original in fields, its kept probe saying so too."""
    def change(d):
        picture(d)["fieldOrder"] = "tb"
        d["essence"]["interlaced"] = True
    reprobe(path, lambda d: next(x for x in d["streams"] if x["codec_type"] == "video").update(field_order="tb"))
    edit(path, change)


def later(r):
    """The movie's deletion as one made after the rule, on 18 November 2026."""
    edit(deletion(r), lambda d: d.update(at="2026-11-18T08:15:00Z"))
    rename_event(deletion(r), "20261118T081500Z-f2c3e669-original-deleted")


def after_scan_rule(r):
    """The movie's deletion as one made since windows alone no longer say none, on 24 December 2026."""
    edit(deletion(r), lambda d: d.update(at="2026-12-24T08:15:00Z"))
    rename_event(deletion(r), "20261224T081500Z-f2c3e669-original-deleted")


def after_counts_rule(r, at="2027-01-02T08:15:00Z"):
    """The movie's deletion as one made since a deletion is held to where the sounds start and to how many pictures and
    lines the package has (record logic 20), on 2 January 2027 or at another moment (at)."""
    edit(deletion(r), lambda d: d.update(at=at))
    rename_event(deletion(r), f"{at.replace('-', '').replace(':', '')}-f2c3e669-original-deleted")


def by_form(r, form=4):
    """The scan the movie's deletion carries as one of an older form, which said nothing of the starts and the lines."""
    edit(deletion(r), lambda d: d["captionsRead"].update(scan={
        **{k: v for k, v in d["captionsRead"]["scan"].items() if k not in ("starts", "subtitles")}, "form": form}))


def keeps_subtitle(r, **counts):
    """The package of the movie's deleted original with its subtitle, stream 2, as WebVTT, which it dropped: counts, what
    its record says of the lines; and the deletion accepts the loss of that subtitle no more."""
    vp = gone(r)
    os.makedirs(os.path.join(vp, "subs"), exist_ok=True)
    with open(os.path.join(vp, "subs", "0.vtt"), "w") as f:
        f.write("WEBVTT\n")

    def change(d):
        d["subtitles"] = [{"id": "sub0", "path": "subs/0.vtt", "language": "eng", "title": "", "default": False,
                           "forced": False, "format": "webvtt", "visible": True, "sourceStreamIndex": 2,
                           "purpose": "dialogue", "purposeFrom": "assumed", "variant": None, **counts}]
        d["fidelity"].update(losses=[x for x in d["fidelity"]["losses"] if x["sourceStreamIndex"] != 2], droppedSourceStreams=[])
        d["essence"].update(subtitleLanguages=["en"], subtitleTracks=1)
    edit_raw(pkg(vp), change)
    rechecksum(vp)
    edit(deletion(r), lambda d: d.update(accepted=[x for x in d["accepted"] if not x.startswith("subtitle")]))


def read_file(record):
    """What a scan of the file a source record describes says of the file it read: its size and its qh1."""
    return {"sizeBytes": record["file"]["sizeBytes"], "qh1": record["file"]["fixity"]["qh1"]}


MOVIE_FILE = read_file(json.load(open(gone_sources(EXAMPLES)[0])))  # the movie's deleted original
MOVIE_SHA256 = json.load(open(deletion(EXAMPLES)))["captionsRead"]["scan"]["sha256"]
MOVIE_CHAPTERS = json.load(open(deletion(EXAMPLES)))["captionsRead"]["scan"]["chapters"]
MOVIE_STREAMS = {k: json.load(open(deletion(EXAMPLES)))["captionsRead"]["scan"][k] for k in ("subtitles", "starts")}


def clean_scan(length=MOVIE_LENGTH, codec="h264", **more):
    """A complete scan of every packet of a picture of length seconds from 0 at 24 frames a second, the movie's deleted
    original's by default, none with a caption signature; more, what it says otherwise, a key whose value is None left
    out."""
    scan = {"form": 5, "codec": codec, "complete": True, "packets": round(length * 24),
            "span": {"start": 0.0, "end": length}, "captions": False, "hdr10plus": False, **MOVIE_FILE,
            "sha256": MOVIE_SHA256, "endsAt": more.get("sizeBytes", MOVIE_FILE["sizeBytes"]), "chapters": MOVIE_CHAPTERS,
            "firstFrame": {"primaries": None, "transfer": None, "matrix": None, "sideData": []}, **MOVIE_STREAMS, **more}
    return {k: v for k, v in scan.items() if v is not None}


def knows_none(path, scan=None, signature=False):
    """A source record whose picture was read by the plan's windows and by a scan (clean_scan where none is given), so
    that its essence knows it has no captions."""
    knows_captions(path)
    edit(path, lambda d: picture(d).update(captionSignature=signature, captionScan=scan or clean_scan(
        d["container"]["durationMs"] / 1000, **read_file(d))))


def probe_film(d):
    """The film of a kept probe: its first video stream the attached_pic disposition does not mark (the
    example's probes hold no cover)."""
    return next(x for x in d["streams"] if x.get("codec_type") == "video"
                and not (x.get("disposition") or {}).get("attached_pic"))


def never_held_case(r, fixity=False, accepted=(), read=False, listed=False):
    """The adopt's record of an original gone before the library recorded it (library-v2-from-catalog.py): the
    movie's deleted original, its source without fixity, its version keeping none, the event dated after the rule,
    accepting nothing and carrying no read; or the same with one of those otherwise."""
    later(r)
    if not fixity:
        edit(movie_source(r), lambda d: (d["file"].pop("fixity"), d["probe"].update(note="gone before the library was recorded")))
    if not listed:
        edit(ver(gone(r)), lambda d: d.update(originalFiles=[]))
        edit(pkg(gone(r)), lambda d: d.update(role="canonical"))

    def change(d):
        d.update(accepted=list(accepted), reason="gone before the library was recorded")
        if read:
            w = d["captionsRead"]["windows"][2]
            w.update(frames=0, end=w["start"], interlacedFrames=0, repeatFrames=0)
        else:
            d.pop("captionsRead")
    edit(deletion(r), change)


def reprobe(path, change):
    """A source record whose kept probe change made otherwise, the record unchanged but for the probe's hash."""
    probe_path = os.path.join(os.path.dirname(path), "ffprobe.json")
    edit_raw(probe_path, change)
    edit(path, lambda d: d["probe"].update(sha256="sha256:" + digest(probe_path)))


def scanned(vp, done, **more):
    """A package whose manifest said what its picture is as far as fields go: what was done, of one found in
    fields."""
    scan = {"found": "fields", "done": done, "judgedBy": "pictures", "fieldOrder": "tb", "order": "tff",
            "orderBy": "mark", "frameRate": "50/1", "filter": "bwdif=mode=send_field:parity=tff:deint=all",
            **more}
    edit(pkg(vp), lambda d: (d.update(scan=scan), d["essence"].update(scan=done)))


def accept(root, name):
    edit(deletion(root), lambda d: d["accepted"].append(name))


def sums(folder):
    return os.path.join(folder, "checksums.sha256")


def probe(root):
    return sorted(glob.glob(os.path.join(movie(root), "sources", "*", "ffprobe.json")))[0]


def person(root, name):
    """The folder of the person the examples call name."""
    for p in sorted(glob.glob(os.path.join(root, "people", "*", "*"))):
        if json.load(open(os.path.join(p, "person.json")))["name"] == name:
            return p
    raise AssertionError(f"no person {name}")


def director(root):
    return person(root, "Ian Hubert")


def lead(root):
    return person(root, "Mara Example")


def pjson(p):
    return os.path.join(p, "person.json")


def profile(p):
    return os.path.join(p, json.load(open(pjson(p)))["images"][0]["file"])


def move_person(root, p, new_id, shard=None):
    """Put a person folder under another id, or into another shard."""
    target = os.path.join(root, "people", shard or new_id[:2], new_id)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.move(p, target)


def extra_of(root, kind):
    """The folder of the one example extra of this kind."""
    hits = [os.path.dirname(p) for p in glob.glob(os.path.join(root, "*", "*", "*", "extras", "*", "extra.json"))
            if json.load(open(p))["kind"] == kind]
    assert len(hits) == 1, (kind, hits)
    return hits[0]


def featurette(root):
    """The movie's featurette: an extra kept as its original and as a package of its own."""
    return extra_of(root, "featurette")


def trailer(root):
    """The movie's trailer, downloaded from the link its videos[] lists: kept with a package too."""
    return extra_of(root, "trailer")


def bts(root):
    """The series' behind-the-scenes extra of season 1: kept only as its original."""
    return extra_of(root, "behind-the-scenes")


def xjson(xp):
    return os.path.join(xp, "extra.json")


def x_original(xp):
    return os.path.join(xp, json.load(open(xjson(xp)))["originalFiles"][0])


def retirement(root):
    """The movie's extra-removed event: it retired the extra that kept the trailer as its original alone."""
    return only("movies/*/*/events/*-extra-removed/event.json", root)


def retired(root):
    return json.load(open(retirement(root)))["extraId"]


def resurrect_extra(root):
    """Put the removed extra's folder back, full of junk: an extra-removed event says to ignore the
    folder even when it is still on storage."""
    xp = os.path.join(movie(root), "extras", retired(root))
    os.makedirs(xp)
    with open(os.path.join(xp, "extra.json"), "w") as f:
        f.write("this is not even JSON")
    with open(os.path.join(xp, "notes.txt"), "w") as f:
        f.write("x")


def retire(item_dir, extra_id):
    """An extra-removed event in item_dir, naming extra_id when it is not None."""
    new_event(item_dir, {"schema": "zaentrum.library.event/2", "eventId": NOWHERE, "at": "2026-09-20T11:00:00Z",
                         "by": "test", "kind": "extra-removed", **({"extraId": extra_id} if extra_id else {})})


def x_decision(root, xid, decision):
    """The movie's projection deciding something about the extra xid."""
    edit(meta(movie(root)), lambda d: d["library"]["extras"].update({xid: decision}))


def package_only(root):
    """The featurette with its original gone and its package the only copy, written that way."""
    xp = featurette(root)
    os.remove(x_original(xp))
    edit(xjson(xp), lambda d: d.update(originalFiles=[], originals=[]))
    edit(pkg(xp), lambda d: d.update(role="canonical"))


def nothing_kept(root):
    """The series' extra with its original gone and its checksums written again over its record alone."""
    xp = bts(root)
    os.remove(x_original(xp))
    edit_raw(xjson(xp), lambda d: d.update(originalFiles=[], originals=[]))
    write_sums(xp, ["extra.json"])


def packaged_from(root):
    """The featurette as the platform writes an extra: only its package, and the original it was made
    from described, deleted once the package was recorded."""
    xp = featurette(root)
    original = x_original(xp)
    described = {"name": os.path.basename(original), "sizeBytes": os.path.getsize(original),
                 "fixity": json.load(open(xjson(xp)))["originals"][0]["fixity"]}
    package_only(root)
    edit(xjson(xp), lambda d: d.update(packagedFrom=[described]))


def unfinished_extra_package(root):
    """The featurette as a packager that died left it: its record, its original and part of a
    package, and no package.json, checksums or .complete."""
    for name in (".complete", "package.json", "checksums.sha256"):
        os.remove(os.path.join(featurette(root), name))


def credit_as(doc, role):
    """The credit a projection gives in role: the examples credit each role once."""
    return next(c for c in doc["credits"] if c["role"] == role)


def bare_person(root):
    """A person the database knows nothing about but a name: the smallest record there is."""
    p = director(root)
    for name in os.listdir(p):
        if name != "person.json":
            os.remove(os.path.join(p, name))
    doc = json.load(open(pjson(p)))
    write_json(pjson(p), {"schema": doc["schema"], "personId": doc["personId"], "asOf": doc["asOf"],
                          "name": doc["name"], "images": []})


# ---------------------------------------------------------------- editing the fixture
def edit(path, change):
    """Change a record and write the checksums that cover it again, so a case breaks only the rule
    it is about. edit_raw leaves them as they were, for the cases about the checksums themselves."""
    edit_raw(path, change)
    recover(path)


def edit_raw(path, change):
    with open(path) as f:
        doc = json.load(f)
    change(doc)
    with open(path, "w") as f:
        json.dump(doc, f, indent=2)


def write_json(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(doc, f, indent=2)


def digest(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def write_sums(folder, names):
    with open(sums(folder), "w") as f:
        f.write("".join(f"{digest(os.path.join(folder, n))}  {n}\n" for n in sorted(names)))


def recover(path):
    """The checksums over a record that a case changed, written again from the bottom of the chain
    up: an item, source or event folder's over the names it lists, and for a version the checksums,
    package.json's record of them and .complete."""
    folder, name = os.path.split(path)
    if name == "version.json":
        if os.path.isfile(pkg(folder)):
            rechecksum(folder)
    elif name == "extra.json" and os.path.isfile(pkg(folder)):
        rechecksum_extra(folder)
    elif name == "package.json":
        close(folder)
    elif os.path.isfile(sums(folder)) and name not in ("metadata.json", "person.json"):
        listed = [line.split("  ", 1)[1].rstrip("\n") for line in open(sums(folder)) if "  " in line]
        write_sums(folder, listed)


def close(vp):
    """.complete, the last link: the hash of package.json as it is now."""
    if os.path.isfile(os.path.join(vp, ".complete")):
        with open(os.path.join(vp, ".complete"), "w") as f:
            f.write("sha256:" + digest(pkg(vp)) + "\n")


def rechecksum(vp):
    """Rewrite checksums.sha256 over version.json and the package files, the package record's hash of
    it, and .complete, after the package files or version.json changed."""
    files = ["version.json"]
    for d in ("hls", "subs", "trickplay", "trailers"):
        for root, dirs, names in os.walk(os.path.join(vp, d)):
            dirs.sort()
            files += [os.path.relpath(os.path.join(root, n), vp) for n in sorted(names)]
    write_sums(vp, files)
    edit_raw(pkg(vp), lambda d: d["checksums"].update(
        sha256="sha256:" + digest(sums(vp)), files=len(files),
        bytes=sum(os.path.getsize(os.path.join(vp, r)) for r in files)))
    close(vp)


def pending(vp):
    """The version folder as a migration adopts one whose files it did not read: no checksums.sha256,
    a package.json that counts its files and says its checksums are pending, and .complete over that."""
    os.remove(sums(vp))
    edit_raw(pkg(vp), lambda d: (d["checksums"].pop("sha256"), d["checksums"].update(pending=True)))
    close(vp)


SUBTITLE_TEXT = "WEBVTT\n\n00:00:01.000 --> 00:00:02.500\nGuten Tag\n"


def attach(folder, text=SUBTITLE_TEXT, language="de", forced=False, sdh=False, where="subs"):
    """A subtitle attached after the package in folder completed, as katalog-manager writes one: in
    the version's subs/ (where, relative to folder, puts it elsewhere), named by the hash of its bytes,
    its language and its flags, and listed by nothing. Returns its path."""
    data = text.encode("utf-8")
    name = f"attached-{hashlib.sha256(data).hexdigest()}.{language}" + (".forced" if forced else "") \
        + (".sdh" if sdh else "") + ".vtt"
    path = os.path.join(folder, where, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path


def attached_changed(folder):
    """An attached subtitle whose bytes changed since it was attached: its name says other bytes."""
    with open(attach(folder), "ab") as f:
        f.write(b"Guten Abend\n")


def stray(folder, rel, text=SUBTITLE_TEXT):
    """A file at rel in folder that nothing names, its folders made as needed."""
    path = os.path.join(folder, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


ASS_TEXT = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 640\nPlayResY: 360\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
            "MarginR, MarginV, Encoding\n"
            "Style: Default,Example Sans,28,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,2,1,2,"
            "20,20,20,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
            "Dialogue: 0,0:00:01.00,0:00:02.50,Default,,0,0,0,,{\\i1}Guten{\\i0} Tag\n")
# A font file's first bytes, a TrueType font's, and nothing of a font after them: no check reads further.
FONT_BYTES = b"\x00\x01\x00\x00" + bytes(60)


def styled(root, at=None, font_at="subs/fonts/0.ttf", files=True, essence=True, fonts=True):
    """The first episode's package as the packager writes one of a styled original: its first subtitle
    keeping its ASS script beside its WebVTT copy (at, by default beside it in subs/), a font the
    original carried in subs/fonts/ (font_at), both named in package.json, the essence saying so, and the
    chain closed over them — files False writes neither file, fonts False names no font."""
    vp = primary(episode(root, 1))
    doc = json.load(open(pkg(vp)))
    sub = doc["subtitles"][0]
    at = at or os.path.splitext(sub["path"])[0] + ".ass"
    sub["styled"] = {"path": at, "format": "ass"}
    if fonts:
        doc["fonts"] = [{"path": font_at, "format": "ttf", "names": ["Example Sans", "ExampleSans-Regular"],
                         "sourceStreamIndex": None}]
    doc["essence"].update(styledSubtitles=essence, fonts=essence and fonts)
    if files:
        for rel, data in [(at, ASS_TEXT.encode())] + ([(font_at, FONT_BYTES)] if fonts else []):
            os.makedirs(os.path.dirname(os.path.join(vp, rel)), exist_ok=True)
            with open(os.path.join(vp, rel), "wb") as f:
                f.write(data)
    write_json(pkg(vp), doc)
    rechecksum(vp)


def styled_source(root, styled=(), fonts=0):
    """The first episode's source record with its subtitle streams of the indices styled made ASS scripts,
    and fonts font attachments more after its last stream, its essence saying both."""
    def change(d):
        for x in d["streams"]:
            if x["index"] in styled:
                x.update(codec="ass", styled=True)
        for _ in range(fonts):
            d["streams"].append({"index": max(x["index"] for x in d["streams"]) + 1, "codec": "ttf", "language": None,
                                 "languageRaw": None, "title": None, "type": "attachment", "filename": "Example Sans.ttf",
                                 "mimetype": "font/ttf", "role": "font"})
        d["essence"].update(styledSubtitles=bool(styled) or d["essence"].get("styledSubtitles", False),
                            fonts=bool(fonts) or d["essence"].get("fonts", False))
    edit(episode_source(root, 1), change)


def carried(root, styled=(), fonts=()):
    """The first episode's package with a styled original beside each subtitle made from a stream of the
    indices styled, a font file taken from each attachment of the indices fonts, the essence saying both,
    and the chain closed over them."""
    vp = primary(episode(root, 1))
    doc = json.load(open(pkg(vp)))
    files = []
    for x in doc["subtitles"]:
        if x.get("sourceStreamIndex") in styled:
            x["styled"] = {"path": os.path.splitext(x["path"])[0] + ".ass", "format": "ass"}
            files.append((x["styled"]["path"], ASS_TEXT.encode()))
    doc["fonts"] = [{"path": f"subs/fonts/{n}.ttf", "format": "ttf", "names": ["Example Sans"], "sourceStreamIndex": i}
                    for n, i in enumerate(fonts)]
    files += [(f["path"], FONT_BYTES) for f in doc["fonts"]]
    if not doc["fonts"]:
        del doc["fonts"]
    doc["essence"].update(styledSubtitles=bool(styled), fonts=bool(fonts))
    for rel, data in files:
        os.makedirs(os.path.dirname(os.path.join(vp, rel)), exist_ok=True)
        with open(os.path.join(vp, rel), "wb") as f:
            f.write(data)
    write_json(pkg(vp), doc)
    rechecksum(vp)


def attachment(root, **fields):
    """The movie's probed source with one more stream, an attachment: fields say its name, MIME type,
    role and signature."""
    def add(d):
        d["streams"].append({"index": max(s["index"] for s in d["streams"]) + 1, "codec": None, "language": None,
                             "languageRaw": None, "title": None, "type": "attachment", "filename": None,
                             "mimetype": None, "role": "other", **fields})
    edit(movie_source(root), add)


def pending_extra(root):
    """The trailer's package said to be pending, which only a version's may be."""
    xp = next(x for x in (featurette(root), trailer(root), bts(root)) if os.path.isfile(pkg(x)))
    pending(xp)


def rechecksum_extra(xp):
    """Rewrite an extra's checksums over extra.json, the originals that are there and its package
    files, the package record's hash of them, and .complete, after one of them changed."""
    files = ["extra.json"] + [n for n in json.load(open(xjson(xp)))["originalFiles"] if os.path.isfile(os.path.join(xp, n))]
    for d in ("hls", "subs", "trickplay"):
        for root, dirs, names in os.walk(os.path.join(xp, d)):
            dirs.sort()
            files += [os.path.relpath(os.path.join(root, n), xp) for n in sorted(names)]
    relist(xp, files)


def new_event(item_dir, doc, name=None):
    """An event folder, events/<stamp>-<eventId8>-<kind>/, with the checksums written with it."""
    stamp = doc["at"].replace("-", "").replace(":", "")
    folder = os.path.join(item_dir, "events", name or f"{stamp}-{doc['eventId'][:8]}-{doc['kind']}")
    write_json(os.path.join(folder, "event.json"), doc)
    write_sums(folder, ["event.json"])
    return folder


def event_name(root):
    """The folder name of the movie's original-deleted event."""
    return os.path.basename(os.path.dirname(deletion(root)))


def rename_event(path, name):
    """Move an event folder to another name, its checksums with it."""
    shutil.move(os.path.dirname(path), os.path.join(os.path.dirname(os.path.dirname(path)), name))


def listing(folder):
    """The names a checksums file lists."""
    return [line.split("  ", 1)[1].rstrip("\n") for line in open(sums(folder)) if "  " in line]


def relist(vp, names):
    """A version's checksums over exactly names, with the package record and .complete closed over
    them, so only what is or is not listed can be wrong."""
    write_sums(vp, names)
    edit_raw(pkg(vp), lambda d: d["checksums"].update(
        sha256="sha256:" + digest(sums(vp)), files=len(names),
        bytes=sum(os.path.getsize(os.path.join(vp, n)) for n in names)))
    close(vp)


def old_source(root):
    """Put a source back the way it was before each source was a folder: sources/<id>.json."""
    sp = movie_source(root)
    shutil.move(sp, os.path.dirname(os.path.dirname(sp)) + "/" + os.path.basename(os.path.dirname(sp)) + ".json")


def old_event(root):
    """Put an event back the way it was before each event was a folder: events/<stamp>-<kind>.json."""
    ep = deletion(root)
    shutil.move(ep, os.path.join(os.path.dirname(os.path.dirname(ep)), "20260920T081500Z-original-deleted.json"))
    shutil.rmtree(os.path.dirname(ep))


def dropped_image(folder):
    """An image a projection listed once and a later one dropped: named by the hash of its bytes."""
    data = b"\xff\xd8\xff\xfe\x00\x0bdropped\xff\xd9"
    with open(os.path.join(folder, hashlib.sha256(data).hexdigest() + ".jpg"), "wb") as f:
        f.write(data)


def unfinished_package(root):
    """The director's cut as a packager that died left it: its originals and record, part of a
    package, and no package.json or .complete."""
    vp = kept(root)
    for name in (".complete", "package.json", "checksums.sha256"):
        os.remove(os.path.join(vp, name))


def note(root, at="2026-09-20T09:45:00Z", **fields):
    """Add a note event to the movie."""
    new_event(movie(root), {"schema": "zaentrum.library.event/2", "eventId": NOWHERE, "at": at, "by": "test",
                            "kind": "note", "reason": "a fact no other record holds", **fields})


IMAGE_FACTS = ("file", "sha256", "contentType", "sizeBytes", "width", "height")


def as_poster(root, *kinds, **fields):
    """The movie's images of kinds made the poster's bytes, as the catalog makes an episode's backdrop:
    entries of their own kind sharing the poster's one file — the files they named before left for the
    sweep — and fields set on each."""
    def change(d):
        poster = next(i for i in d["images"] if i["kind"] == "poster")
        d["images"] = [{**i, **{k: poster[k] for k in IMAGE_FACTS}, **fields} if i["kind"] in kinds else i
                       for i in d["images"]]
    edit(meta(movie(root)), change)


def season_as_series(root):
    """The series' season 1 poster made the series' own poster's bytes: one file, a poster of the series
    itself and of the season."""
    def change(d):
        own = next(i for i in d["images"] if i["kind"] == "poster" and i.get("season") is None)
        d["images"] = [dict(i, **{k: own[k] for k in IMAGE_FACTS}) if i.get("season") == 1 else i for i in d["images"]]
    edit(meta(series(root)), change)


def note_in(item_dir, **fields):
    """Add a note event to any item."""
    new_event(item_dir, {"schema": "zaentrum.library.event/2", "eventId": "0e000000-0000-4000-8000-0000000000d1",
                         "at": "2026-09-23T09:00:00Z", "by": "test", "kind": "note", "reason": "a fact", **fields})


def remove_version(item_dir, vp, at="2026-09-22T10:00:00Z", events_in=None):
    """What the retire job does once a superseded version's grace has passed: the version-removed
    event — among item_dir's events, or another item's — and the version's folder deleted."""
    new_event(events_in or item_dir, {"schema": "zaentrum.library.event/2", "eventId": "0e000000-0000-4000-8000-" + at[8:10] * 6,
                                      "at": at, "by": "test", "kind": "version-removed",
                                      "versionId": os.path.basename(vp), "reason": "superseded, after the grace"})
    shutil.rmtree(vp)


def superseded_removed(root):
    """A version replaced as the platform replaces one: the movie's version whose original was deleted,
    superseded by the director's cut, then removed after the grace and its folder deleted. The deletion
    of its original and the supersession of its package stay, as its history. Gives the removed
    version's packageId."""
    old, new = gone(root), kept(root)
    old_pkg, new_pkg = json.load(open(pkg(old)))["packageId"], json.load(open(pkg(new)))["packageId"]
    new_event(movie(root), {"schema": "zaentrum.library.event/2", "eventId": "0e000000-0000-4000-8000-0000000000c1",
                            "at": "2026-09-21T10:00:00Z", "by": "test", "kind": "package-superseded",
                            "versionId": os.path.basename(old), "packageId": old_pkg,
                            "supersededBy": {"versionId": os.path.basename(new), "packageId": new_pkg},
                            "reason": "replaced by the director's cut"})
    remove_version(movie(root), old)
    return old_pkg


def replaced_later(root):
    """The movie's deletion of 24 December 2026, whose version was superseded and removed since by one made of the same source
    too, which carries the proof of its frames itself."""
    after_scan_rule(root)
    scan = json.load(open(pkg(gone(root))))["scan"]
    edit(pkg(kept(root)), lambda d: (d.update(scan=scan), d["essence"].update(scan=scan["done"])))
    superseded_removed(root)


def raw_replace(path, old, new):
    """A record whose text says old as new, once - a key given twice, NaN -, its checksums written again; of a
    probe, the hash its record keeps of it too."""
    with open(path) as f:
        text = f.read()
    assert old in text, (path, old)
    with open(path, "w") as f:
        f.write(text.replace(old, new, 1))
    folder = os.path.dirname(path)
    if os.path.basename(path) == "ffprobe.json":
        edit(os.path.join(folder, "source.json"), lambda d: d["probe"].update(sha256="sha256:" + digest(path)))
    recover(path)


def remove_superseded(root, delete_folder):
    """The re-packaged episode's first version - superseded, and keeping its source's original, as the gate
    keeps it - removed by a version-removed event: its folder left where it is, or deleted with the original
    in it, as the sweep never does, and no event saying the original was deleted."""
    ev = json.load(open(supersede(root)))
    d = os.path.dirname(os.path.dirname(os.path.dirname(supersede(root))))
    vp = os.path.join(d, "versions", ev["versionId"])
    if delete_folder:
        remove_version(d, vp)
    else:
        new_event(d, {"schema": "zaentrum.library.event/2", "eventId": "0e000000-0000-4000-8000-0000000000e1",
                      "at": "2026-09-22T10:00:00Z", "by": "test", "kind": "version-removed",
                      "versionId": ev["versionId"], "reason": "superseded, after the grace"})


def all_removed(root):
    """Every version of the movie removed — the second after superseding the first, so only the
    supersession, as its successor, names the second's package — and the projection deciding nothing."""
    superseded_removed(root)
    remove_version(movie(root), kept(root), at="2026-09-23T10:00:00Z")
    edit(meta(movie(root)), lambda d: d["library"].update(primaryVersionId=None, versionLabels={}))


def resurrect(root):
    """Put the removed version's folder back, full of junk: a version-removed event says to ignore
    the folder even when it is still on storage."""
    vp = os.path.join(movie(root), "versions", json.load(open(removal(root)))["versionId"])
    os.makedirs(vp)
    with open(os.path.join(vp, "version.json"), "w") as f:
        f.write("this is not even JSON")


def rename_image(root):
    """Keep the bytes and the recorded hash, but give the file a name that is not its hash."""
    d = movie(root)
    doc = json.load(open(meta(d)))
    old = doc["images"][0]["file"]
    new = "a" * 64 + ".jpg"
    shutil.move(os.path.join(d, "metadata", old), os.path.join(d, "metadata", new))
    doc["images"][0]["file"] = new
    write_json(meta(d), doc)


def with_surround(vp, **fields):
    """The package in vp with a 5.1 companion of its first audio track, in a folder of its own."""
    os.makedirs(os.path.join(vp, "hls", "a9"), exist_ok=True)
    open(os.path.join(vp, "hls", "a9", ".keep"), "w").close()
    edit_raw(pkg(vp), lambda d: d["renditions"].update(audioSurround=[dict(
        d["renditions"]["audio"][0], **{"id": "a9", "dir": "hls/a9", "codec": "ec-3", "channels": 6, "default": True,
                                        **fields})]))
    rechecksum(vp)


def hls_layout(vp, **fields):
    """The package in vp as the packager writes one now: a master playlist and the HLS layout that names
    it, every audio rendition named in its group, every rung with its peak, range, name and encoder."""
    with open(os.path.join(vp, "hls", "master.m3u8"), "w") as f:
        f.write("#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=9192000\nv0/playlist.m3u8\n")

    def change(d):
        d["hls"] = {"master": "hls/master.m3u8", "segmentSeconds": 6, "audioGroups": ["audio", "audio-surround"],
                    "subtitleGroup": None, **fields}
        for a in d["renditions"]["audio"]:
            a.update(group="audio", name="English")
        for a in d["renditions"].get("audioSurround") or []:
            a.update(group="audio-surround", name="English 5.1")
        for v in d["renditions"]["video"]:
            v.update(peakBitrateBps=9000000, videoRange="SDR", label="source", encoder="copy")
    edit_raw(pkg(vp), change)
    rechecksum(vp)


def subtitle_hls(root, made=True):
    """Episode 1's full English subtitle segmented into an HLS rendition — whose folder is there, or not."""
    vp = version_of(episode(root, 1), True)
    if made:
        os.makedirs(os.path.join(vp, "hls", "s1"))
        open(os.path.join(vp, "hls", "s1", "playlist.m3u8"), "w").write("#EXTM3U\n")
    edit_raw(pkg(vp), lambda d: d["subtitles"][1].update(hls="hls/s1", name="English"))
    rechecksum(vp)


def from_sidecar(root, listed=True, path=None, name="subtitle-1.de.srt", original_name=None):
    """Episode 1 as the packager leaves one that came with a German subtitle file: its copy in the source
    folder, under the name the library gives it — or name — listed in source.json when listed, and a
    subtitle of the package made from it — or from path. original_name, the name the file came with, the
    entry names as a record written before 2026-10-08 did."""
    sp = os.path.dirname(episode_source(root, 1))
    sid = os.path.basename(sp)
    with open(os.path.join(sp, name), "w") as f:
        f.write("1\n00:00:01,000 --> 00:00:02,000\nHallo\n")
    if listed:
        edit_raw(os.path.join(sp, "source.json"), lambda d: d["sidecars"].append({
            "file": f"sources/{sid}/{name}", **({"originalName": original_name} if original_name else {}),
            "kind": "subtitle", "format": "srt", "language": "de",
            "forced": False, "hearingImpaired": False, "purpose": "dialogue",
            "sizeBytes": os.path.getsize(os.path.join(sp, name)), "sha256": "sha256:" + digest(os.path.join(sp, name))}))
        write_sums(sp, ["source.json", "ffprobe.json", name])
    else:
        os.remove(os.path.join(sp, name))
    vp = version_of(episode(root, 1), True)
    with open(os.path.join(vp, "subs", "3.vtt"), "w") as f:
        f.write("WEBVTT\n")
    edit_raw(pkg(vp), lambda d: d["subtitles"].append({
        "id": "sub3", "path": "subs/3.vtt", "language": "ger", "title": "Deutsch", "default": False, "forced": False,
        "format": "webvtt", "visible": True, "purpose": "dialogue", "purposeFrom": "assumed", "variant": None,
        "fromSidecar": path or f"sources/{sid}/{name}"}))
    rechecksum(vp)


def deleted_outside(root, source="its own", accepted=()):
    """Episode 2's current version, packaged by a packager that never kept the original in its folder, and
    the event of the original's deletion once its package was recorded — naming the version's source,
    another one, or none."""
    vp = primary(episode(root, 2))
    sid = json.load(open(ver(vp)))["sourceIds"][0] if source == "its own" else source
    new_event(episode(root, 2), {"schema": "zaentrum.library.event/2", "eventId": NOWHERE, "at": "2026-09-20T11:00:00Z",
                                 "by": "test", "kind": "original-deleted", "versionId": os.path.basename(vp),
                                 **({"sourceId": sid} if sid else {}), "reason": "originals are not kept",
                                 "accepted": list(accepted)})


def work_tree(root):
    """The share's root as the platform keeps it: beside movies/, series/ and people/, .work/ holds the
    arrivals, the workers' handoffs, the trash and a sweep's quarantine — nothing of the record."""
    for rel, body in (("incoming/Example Film (2024)/Example Film (2024).mkv", "an original waiting"),
                      ("inbox/" + NOWHERE + "/renditions.json", "{}"), ("staging/" + NOWHERE + "/.packaging", "{}"),
                      ("trash/20261006/" + NOWHERE + "/old.mkv", "x"), ("quarantine/20261006T120000Z/sweep.json", "{}"),
                      ("migration/2026-10-07a/units/" + NOWHERE + ".json", "{}")):
        os.makedirs(os.path.dirname(os.path.join(root, ".work", rel)), exist_ok=True)
        with open(os.path.join(root, ".work", rel), "w") as f:
            f.write(body)


def silent(root):
    """An original with no audio: the package has video only."""
    vp = primary(episode(root, 2))
    edit(pkg(vp), lambda d: d["renditions"].update(audio=[]))
    shutil.rmtree(os.path.join(vp, "hls", "a0"))
    rechecksum(vp)


def kept_nfo(root):
    """Episode 1's source keeping a copy of the .nfo that came with its original, as a source recorded
    before 2026-10-08 could."""
    sp = os.path.dirname(episode_source(root, 1))
    sid = os.path.basename(sp)
    with open(os.path.join(sp, "notes.nfo"), "w") as f:
        f.write("<episodedetails/>\n")
    edit_raw(os.path.join(sp, "source.json"), lambda d: d["sidecars"].append({
        "file": f"sources/{sid}/notes.nfo", "kind": "nfo", "format": "nfo",
        "sizeBytes": os.path.getsize(os.path.join(sp, "notes.nfo")), "sha256": "sha256:" + digest(os.path.join(sp, "notes.nfo"))}))
    write_sums(sp, ["source.json", "ffprobe.json", "notes.nfo"])


def probe_says(root, change):
    """The movie's first source with its probe changed, and its record and checksums following it, so only
    what the probe says can be wrong."""
    pp = probe(root)
    edit_raw(pp, change)
    edit_raw(os.path.join(os.path.dirname(pp), "source.json"), lambda d: d["probe"].update(sha256="sha256:" + digest(pp)))
    recover(os.path.join(os.path.dirname(pp), "source.json"))


def parts_as_they_arrived(root):
    """The director's cut keeping its two originals under the names they arrived with, its sources naming
    them so, as a version written before 2026-10-08 did."""
    vp = kept(root)
    names = originals(vp)
    for i, name in enumerate(names, 1):
        arrived = f"Example Film - Part {i}.mkv"
        shutil.move(os.path.join(vp, name), os.path.join(vp, arrived))
        for sp in glob.glob(os.path.join(movie(root), "sources", "*", "source.json")):
            if json.load(open(sp))["file"]["name"] == name and os.path.basename(os.path.dirname(sp)) in \
                    json.load(open(ver(vp)))["sourceIds"]:
                edit(sp, lambda d: d["file"].update(name=arrived))
    edit(ver(vp), lambda d: d.update(originalFiles=[f"Example Film - Part {i}.mkv" for i in range(1, len(names) + 1)]))


def extra_as_it_arrived(root):
    """The series' extra keeping its original under the name it arrived with."""
    xp = bts(root)
    arrived = "Example Show - Behind the Scenes.mkv"
    shutil.move(x_original(xp), os.path.join(xp, arrived))
    edit_raw(xjson(xp), lambda d: (d.update(originalFiles=[arrived]), d["originals"][0].update(name=arrived)))
    write_sums(xp, ["extra.json", arrived])


def taken_in(root):
    """Episode 1's version as the platform takes one in before anything packaged it: its record and its
    original alone."""
    vp = version_of(episode(root, 1), True)
    for name in ("hls", "subs", "trickplay"):
        shutil.rmtree(os.path.join(vp, name))
    for name in ("package.json", "checksums.sha256", ".complete"):
        os.remove(os.path.join(vp, name))


def taken_in_attached(root, changed=False, beside=None):
    """Episode 1's version taken in before anything packaged it, with two subtitles attached to it since,
    as katalog-manager attaches them: in its subs/, which holds nothing else — or the first one changed
    since it was attached (changed), or a file nobody attached beside them (beside, its path in subs/)."""
    taken_in(root)
    vp = version_of(episode(root, 1), True)
    attach(vp)
    attach(vp, "WEBVTT\n\n00:00:03.000 --> 00:00:04.000\n[Music]\n", "zh-hans", forced=True, sdh=True)
    if changed:
        attached_changed(vp)
    if beside:
        stray(vp, beside)


def new_episode(root, number, title, season=1, covered_by=None, primary=None, end=None):
    """An episode folder of the example series with its record, the checksums over it and its projection,
    and nothing else — as a covered episode is, or one whose file has not been recorded yet; end is where
    its place ends, as a holder's does."""
    sdir = series(root)
    eid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"test:episode:{season}:{number}"))
    d = os.path.join(sdir, "episodes", eid)
    write_json(item(d), {"schema": "zaentrum.library.item/2", "itemId": eid, "type": "episode", "title": title,
                         "externalIds": {}, "createdAt": "2026-09-18T09:00:00Z", "createdBy": "test",
                         "seriesId": os.path.basename(sdir), "seasonNumber": season, "episodeNumber": number,
                         "episodeCode": f"S{season:02d}E{number:02d}"})
    write_sums(d, ["item.json"])
    library = {"primaryVersionId": primary, "numbering": {"aired": {"season": season, "episode": number, "episodeEnd": end}},
               **({"coveredBy": covered_by} if covered_by else {})}
    write_json(meta(d), {"schema": "zaentrum.library.metadata/2", "itemId": eid, "type": "episode",
                         "asOf": "2026-09-20T12:00:00Z", "titles": {"primary": title}, "images": [], "library": library})
    return d


def third_on_one_file(root, **library):
    """Episode 3, which the examples keep as a file of several episodes keeps the ones after its holder:
    episode 2's file holds it — the second episode, and the third on one file — so episode 2's source
    covers both, the holder first, and episode 3 is a folder of its record and its projection alone,
    which names the holder and plays the holder's version. library changes episode 3's projection.
    Returns episode 3's folder."""
    third = episode(root, 3)
    if library:
        edit(meta(third), lambda d: d["library"].update(library))
    return third


def covers_of(root, covers):
    """Episode 2's source covering the episodes covers names, given by episode number or as an id."""
    edit(episode_source(root, 2), lambda d: d.update(
        covers=[os.path.basename(episode(root, c)) if isinstance(c, int) else c for c in covers]))


def numbering_of(root, number, **place):
    """The aired place of an episode, changed in its projection."""
    edit(meta(episode(root, number)), lambda d: d["library"]["numbering"]["aired"].update(place))


def second_file_of_holder(root):
    """Episode 4's source and the version taken in from it copied into episode 2: a second source of the
    holder, which covers nothing, and a version made from it. Returns that version's id."""
    tailwind = episode(root, 4)
    for sub in ("sources", "versions"):
        for name in os.listdir(os.path.join(tailwind, sub)):
            shutil.copytree(os.path.join(tailwind, sub, name), os.path.join(episode(root, 2), sub, name))
    return os.listdir(os.path.join(tailwind, "versions"))[0]


def removed_from_holder(root):
    """Episode 2's first version — its original deleted, its package superseded — removed by an event and its
    folder deleted, as the retire job does after the grace. Returns its id."""
    old = json.load(open(supersede(root)))["versionId"]
    remove_version(episode(root, 2), os.path.join(episode(root, 2), "versions", old))
    return old


CASES = [
    # (name, expect_ok, change(root), reason phrase, extra args)
    ("examples are valid", True, lambda r: None, "OK", []),
    ("examples pass the media check", True, lambda r: None, "OK", ["--check-checksums"]),

    # ---- records are written once: nothing here is a living document
    ("a record carrying a revision", False, lambda r: edit(item(movie(r)), lambda d: d.update(rev=2)), "'rev' was unexpected", []),
    ("a record carrying updatedAt", False, lambda r: edit(item(movie(r)), lambda d: d.update(updatedAt="2026-09-20T12:00:00Z")), "'updatedAt' was unexpected", []),
    ("unknown field in a package", False, lambda r: edit(pkg(kept(r)), lambda d: d.update(extra=1)), "extra", []),
    ("createdAt not a timestamp", False, lambda r: edit(item(movie(r)), lambda d: d.update(createdAt="yesterday")), "$.createdAt: 'yesterday' is not a 'date-time'", []),
    ("a timestamp with a lower-case t", False, lambda r: edit(pkg(kept(r)), lambda d: d.update(createdAt="2026-09-18t11:30:00z")), "$.createdAt:", []),
    ("a timestamp with a trailing line break", False, lambda r: edit(item(movie(r)), lambda d: d.update(createdAt="2026-09-18T09:00:00Z\n")), "line break", []),
    ("a reference id with a line break", False, lambda r: edit(item(movie(r)), lambda d: d["externalIds"].update(tmdbMovie="133701\n")), "line break", []),
    ("integer beyond int64", False, lambda r: edit(pkg(kept(r)), lambda d: d["renditions"]["video"][0].update(bitrateBps=10 ** 20)), "bitrateBps", []),
    ("channels as 2.0", False, lambda r: edit(pkg(kept(r)), lambda d: d["renditions"]["audio"][0].update(channels=2.0)), "integer", []),
    ("a nested error names the field", False, lambda r: edit(pkg(kept(r)), lambda d: d.update(state="done")), "'done' is not one of", []),

    # ---- identity
    ("itemId differs from its folder", False, lambda r: edit(item(movie(r)), lambda d: d.update(itemId=NOWHERE)), "does not match folder", []),
    ("item in the wrong shard", False, lambda r: shutil.move(movie(r), os.path.join(r, "movies", "ff", os.path.basename(movie(r)))) if os.makedirs(os.path.join(r, "movies", "ff")) is None else None, "is not in shard", []),
    ("a category that is not movies, series or people", False, lambda r: os.makedirs(os.path.join(r, "music", "aa")), "holds only movies/, series/ and people/", []),
    ("the work tree beside the record", True, work_tree, "OK", ["--check-checksums"]),
    ("a file whose name begins with a dot at the root", True, lambda r: open(os.path.join(r, ".seed-done"), "w").write("x"), "OK", []),
    ("the store before the library beside it, until the migration's cleanup", True, lambda r: [os.makedirs(os.path.join(r, n, "left")) for n in ("media", "packages", "extras", "incoming")], "a folder of the store before the library", []),
    ("a file named like a folder of the store before the library", False, lambda r: open(os.path.join(r, "media"), "w").write("x"), "a library root holds only movies/, series/ and people/", []),
    ("a movie carrying episode numbering", False, lambda r: edit(item(movie(r)), lambda d: d.update(seasonNumber=1)), "must not have seasonNumber", []),
    ("an episode without its series", False, lambda r: edit(item(episode(r, 1)), lambda d: d.pop("seriesId")), "'seriesId' is a required property", []),
    ("a movie carrying an episode reference id", False, lambda r: edit(item(movie(r)), lambda d: d["externalIds"].update(tmdbEpisode="1")), "carries series or episode reference ids", []),

    # ---- the item folder holds no media
    ("media in the item folder", False, lambda r: open(os.path.join(movie(r), "original.mkv"), "w").write("x"), "media belongs in versions/", []),
    ("a stray document in the item folder", False, lambda r: open(os.path.join(movie(r), "notes.txt"), "w").write("x"), "unexpected entry in a movie folder", []),
    ("versions in a series folder", False, lambda r: os.makedirs(os.path.join(series(r), "versions")), "unexpected entry in a series folder", []),

    # ---- every version is a folder under versions/
    ("a version that is a file", False, lambda r: open(os.path.join(movie(r), "versions", "loose.json"), "w").write("{}"), "every version is a folder under versions/", []),
    ("a version folder not named by its id", False, lambda r: shutil.move(kept(r), os.path.join(movie(r), "versions", "directors-cut")), "named by its versionId", []),
    ("a version stored under another version's id", False, lambda r: edit(ver(kept(r)), lambda d: d.update(versionId=NOWHERE)), "does not match folder", []),
    ("a stray entry in a version folder", False, lambda r: open(os.path.join(kept(r), "notes.txt"), "w").write("x"), "not a record, the package or an original", []),
    ("a version naming a source with no record", False, lambda r: edit(ver(kept(r)), lambda d: d.update(sourceIds=[NOWHERE])), "has no record under sources/", []),

    # ---- a package.json exists exactly when .complete does
    ("a package without its marker", False, lambda r: os.remove(os.path.join(kept(r), ".complete")), "package.json exists exactly when .complete does", []),
    ("a marker without its package", False, lambda r: os.remove(pkg(kept(r))), "package.json exists exactly when .complete does", []),

    # ---- what the package says about itself
    ("lossless with losses", False, lambda r: edit(pkg(kept(r)), lambda d: d["fidelity"].update(lossless=True)), "lossless must be true exactly when", []),
    ("canonical while the version keeps its original", False, lambda r: edit(pkg(kept(r)), lambda d: d.update(role="canonical")), "role must be 'canonical' exactly when", []),
    ("derived while the version keeps no original", False, lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d.update(role="derived")), "role must be 'canonical' exactly when", []),
    ("a package recording a gate nothing records", False, lambda r: edit(pkg(kept(r)), lambda d: d.update(lostIfOriginalDeleted=[])), "'lostIfOriginalDeleted' was unexpected", []),
    ("a version recording a gate nothing records", False, lambda r: edit(ver(kept(r)), lambda d: d.update(lostIfOriginalDeleted=[])), "'lostIfOriginalDeleted' was unexpected", []),
    ("completeness the format does not measure", False, lambda r: edit(ver(gone(r)), lambda d: d["completeness"].update(status="unknown")), "'unknown' is not one of", []),
    ("two default audio renditions", False, lambda r: edit(pkg(version_of(episode(r, 1), True)), lambda d: d["renditions"]["audio"][1].update(default=True)), "exactly one audio rendition must be default", []),
    ("a forced track flagged default", False, lambda r: edit(pkg(version_of(episode(r, 1), True)), lambda d: d["subtitles"][0].update(default=True)), "is a forced track flagged default", []),
    ("a forced flag on a dialogue track", False, lambda r: edit(pkg(version_of(episode(r, 1), True)), lambda d: d["subtitles"][1].update(forced=True)), "flagged forced but its purpose is dialogue", []),
    ("a purpose known without what it rests on", False, lambda r: edit(pkg(version_of(episode(r, 1), True)), lambda d: d["subtitles"][2].update(purposeFrom=None)), "needs purposeFrom exactly when", []),
    ("a forced purpose that is only assumed", False, lambda r: edit(pkg(version_of(episode(r, 1), True)), lambda d: d["subtitles"][1].update(purpose="forced")), "cannot be assumed", []),
    ("a rendition without a purpose", False, lambda r: edit(pkg(kept(r)), lambda d: [d["renditions"]["audio"][0].pop("purpose"), d["renditions"]["audio"][0].pop("purposeFrom")]), "'purpose' is a required property", []),
    ("a rendition language that is not a language", False, lambda r: edit(pkg(kept(r)), lambda d: d["renditions"]["audio"][0].update(language="English (5.1)")), "does not match", []),
    ("two renditions with one id", False, lambda r: edit(pkg(gone(r)), lambda d: d["renditions"]["video"][1].update(id="v0")), "rendition ids are not unique", []),
    ("a rendition in PQ that says nothing of HDR10 static metadata", True, lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d["renditions"]["video"][1].pop("hdr10Metadata")), "OK", []),
    ("HDR10 static metadata in an HLG rendition", False, lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d["renditions"]["video"][0].update(videoRange="HLG")), "video rendition v0 says its init segment carries HDR10 static metadata, which only a rendition in PQ carries", []),
    ("HDR10 static metadata in an SDR rendition", False, lambda r: edit(pkg(gone(r)), lambda d: d["renditions"]["video"][0].update(hdr10Metadata=True)), "video rendition v0 says its init segment carries HDR10 static metadata", []),
    ("HDR10 static metadata in a rendition that does not say its range", False, lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d["renditions"]["video"][0].pop("videoRange")), "video rendition v0 says its init segment carries HDR10 static metadata", []),
    ("closed captions a source never read, accepted with the deletion of its encode's original", False,
     lambda r: accept(r, "closedCaptions"), "'closedCaptions' should not be valid under", []),
    ("closed captions a source knows it has none of, accepted with the deletion", False,
     lambda r: ([knows_captions(p) for p in gone_sources(r)], accept(r, "closedCaptions")),
     "'closedCaptions' should not be valid under", []),
    ("fields accepted of an original marked as fields whose package made every field a frame", False,
     lambda r: ([in_fields(p) for p in gone_sources(r)], scanned(gone(r), "deinterlaced-field"), accept(r, "interlaced")),
     "'interlaced' should not be valid under", []),
    ("fields accepted of an original that is not in fields", False, lambda r: accept(r, "interlaced"),
     "'interlaced' should not be valid under", []),
    ("an original marked as fields deleted before, nothing of its fields accepted", True,
     lambda r: [in_fields(p) for p in gone_sources(r)], "OK", []),
    ("a deletion whose read shows closed captions", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"]["windows"][2].update(captions=True)),
     "the read it carries shows closed captions", []),
    ("a deletion before the rule whose read has a window that could not be read: a note", True,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"]["windows"][2].update(
         frames=0, end=d["captionsRead"]["windows"][2]["start"], interlacedFrames=0, repeatFrames=0)), "OK", []),
    ("a deletion after the rule whose read has a window that could not be read", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"]["windows"][2].update(
         frames=0, end=d["captionsRead"]["windows"][2]["start"], interlacedFrames=0, repeatFrames=0))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose read is the plan's, clean", True, lambda r: later(r), "OK", []),
    # windows alone say none no longer: a scan of every packet does, beside them
    ("a deletion whose read has windows and a scan that tell none", True, after_scan_rule, "OK", [],
     "captions between two windows"),
    ("a deletion whose read is of windows alone", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].pop("scan"))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose read is the whole picture decoded, without a scan", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: (d["captionsRead"].pop("scan"), d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17616, "captions": False, "interlacedFrames": 0, "whole": True, "packets": 17616,
          "leading": 0}])))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose read is of windows alone, made while they were enough: a note", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].pop("scan"))),
     "deleted, before 2026-12-23, an original whose windows alone told no closed captions", []),
    ("a deletion whose scan was cut short", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(complete=False)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose scan read half the picture's packets", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(packets=8808)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose scan ended before its picture", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(700.0)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose scan is of another form", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(form=6)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose scan is of form 2, which looked into no attachments", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(form=2)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose scan read another codec than its picture's", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(codec="hevc")))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose scan read a file of another size than its record's", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(sizeBytes=6300000001)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose scan read a file of another qh1 than its record's", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(
         qh1="sha256:" + "0" * 64)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose windows name no file, though its scan does", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: [d["captionsRead"].pop(k) for k in ("sizeBytes", "qh1")])),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose windows are of a file of another qh1 than its record's, its scan of its own", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(qh1="sha256:" + "0" * 64))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion one of whose windows does not count its interlaced frames", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"]["windows"][4].pop("interlacedFrames"))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    # fields between two windows are seen by a read-through of every frame alone
    ("a deletion of an original no package's scan read through", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: (d.pop("scan"), d["essence"].pop("scan")))),
     "deletes an original the gate keeps (interlaced: no scan of a package of the title read every frame of this very "
     "file and found it progressive)", []),
    ("a deletion of an original whose package's read-through names no file", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: [d["scan"]["verified"].pop(k) for k in ("sizeBytes", "qh1")])),
     "deletes an original the gate keeps (interlaced: no scan of a package of the title read every frame", []),
    ("a deletion of an original whose package's read-through was of another file", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["scan"]["verified"].update(qh1="sha256:" + "0" * 64))),
     "deletes an original the gate keeps (interlaced: no scan of a package of the title read every frame", []),
    ("a deletion of an original no package's scan read through, made while windows were enough: a note", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].pop("scan")),
                edit(pkg(gone(r)), lambda d: (d.pop("scan"), d["essence"].pop("scan")))),
     "deleted, before 2026-12-23, an original whose windows alone told no closed captions", []),
    # and only by one whose every value says so: one it leaves out proves nothing, one that says otherwise holds the title
    ("a deletion of an original whose package's read-through is of no form", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["scan"]["verified"].pop("form"))),
     "deletes an original the gate keeps (interlaced: no scan of a package of the title read every frame", []),
    ("a deletion of an original whose package's read-through was of another stream", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["scan"]["verified"].update(streamIndex=1))),
     "deletes an original the gate keeps (interlaced: no scan of a package of the title read every frame", []),
    ("a deletion of an original every frame of which its package's read-through saw comb in runs", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["scan"]["verified"].update(seen=17616))),
     "deletes an original the gate keeps (interlaced: the scan of a package of the title found progressive, and says "
     "otherwise itself: seen)", []),
    ("a deletion of an original of whose sample 480 of 1000 frames comb", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["scan"]["idet"].update(tff=480, progressive=488))),
     "deletes an original the gate keeps (interlaced: the scan of a package of the title found progressive, and says "
     "otherwise itself: idet)", []),
    # what an original costs is computed from the records: every loss is accepted by its name, and the package stands
    ("a deletion from 2026-12-23 on that accepts nothing of what is lost", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d.update(accepted=[]))),
     "deletes an original whose loss nobody accepted (audioChannels:1: sound 1 has 6 channels, its renditions 2 at most; "
     "maxAudioChannels; subtitleLanguages:en; subtitleTrack:2: no subtitle is of stream 2 (subrip, en), as text; subtitleTracks; surround)", []),
    ("one that leaves out one loss", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["accepted"].remove("surround"))),
     "deletes an original whose loss nobody accepted (surround)", []),
    ("one that left them all out while that was enough: a note", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d.update(accepted=[]))),
     "of which more is lost than it accepted (audioChannels:1: ", []),
    ("a deletion for a package that says no length of its picture", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["renditions"]["video"][0].pop("durationMs"))),
     "deletes an original the gate keeps (duration: its top video rendition does not say that it lasts to the end (None ms))", []),
    ("a deletion that accepts another length", False, lambda r: accept(r, "duration"), "accepted names duration, which no deletion accepts", []),
    # its package gone with its version, what that package said of itself can't be asked for any more
    ("a deletion from 2027-01-01 on whose version was removed since, its package with it", True,
     lambda r: (replaced_later(r), after_counts_rule(r)), "OK", [], "soundStart"),
    # record logic 20: where the sounds start, how many pictures and how many lines, held from 2027-01-01 on
    ("a deletion from 2027-01-01 on for a package that has its sounds in step and all its pictures", True, after_counts_rule, "OK", [],
     "doesn't show that it has"),
    ("one for a package whose sound starts half a second late", False,
     lambda r: (after_counts_rule(r), edit(pkg(gone(r)), lambda d: d["renditions"]["audio"][0].update(startMs=500))),
     "deletes an original the gate keeps (soundStart: sound 1 starts 500 ms later against the picture than in the original", []),
    ("the same, made before 2027-01-01: a note", True,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["renditions"]["audio"][0].update(startMs=500))),
     "deleted, before 2027-01-01, an original whose package doesn't show that it has its sounds in step, all its pictures "
     "and all its lines (soundStart: ", []),
    # the very moment the rule begins
    ("the same, made in the last second of 2026: a note", True,
     lambda r: (after_counts_rule(r, "2026-12-31T23:59:59Z"), edit(pkg(gone(r)), lambda d: d["renditions"]["audio"][0].update(startMs=500))),
     "deleted, before 2027-01-01, an original whose package doesn't show that it has its sounds in step", [], "deletes an original the gate keeps"),
    ("the same, made in the first of 2027", False,
     lambda r: (after_counts_rule(r, "2027-01-01T00:00:00Z"), edit(pkg(gone(r)), lambda d: d["renditions"]["audio"][0].update(startMs=500))),
     "deletes an original the gate keeps (soundStart: sound 1 starts 500 ms later against the picture than in the original", [], "deleted, before 2027-01-01"),
    ("half the lines of its subtitle, in the last second of 2026: a note", True,
     lambda r: (after_counts_rule(r, "2026-12-31T23:59:59Z"), keeps_subtitle(r, cues=450, emptyCues=0)),
     "deleted, before 2027-01-01, an original whose package doesn't show that it has", [], "whose loss nobody accepted"),
    ("half the lines of its subtitle, in the first of 2027", False,
     lambda r: (after_counts_rule(r, "2027-01-01T00:00:00Z"), keeps_subtitle(r, cues=450, emptyCues=0)),
     "deletes an original whose loss nobody accepted (subtitleCues:2: ", [], "deleted, before 2027-01-01"),
    # what the scan of a deletion says of the starts
    ("a scan that says a start of the sound no package has", False,
     lambda r: (after_counts_rule(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"].update(starts=[{"index": 0, "at": 0.0, "priming": 0.0}, {"index": 1, "at": 0.5, "priming": 0.0}]))),
     "deletes an original the gate keeps (soundStart: sound 1 starts 500 ms earlier against the picture than in the original", []),
    ("a scan that says no start of the sound", False,
     lambda r: (after_counts_rule(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"].update(starts=[{"index": 0, "at": 0.0, "priming": 0.0}, {"index": 1, "at": None, "priming": 0.0}]))),
     "deletes an original the gate keeps (soundStart: where sound 1 starts in the original, or its picture, is not told by the scan of its packets", []),
    ("a scan that tells the start and not how long the samples in front of the sound are", False,
     lambda r: (after_counts_rule(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"]["starts"][1].update(priming=None))),
     "deletes an original the gate keeps (soundStart: where sound 1 starts in the original, or its picture, is not told by the scan of its packets", []),
    ("one of a sound in step without the 88 ms its codec put in front of it, and not with them", False,
     lambda r: (after_counts_rule(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"]["starts"][1].update(at=-0.088, priming=0.088))),
     "deletes an original the gate keeps (soundStart: sound 1 starts 88 ms later against the picture than in the original, where the 88 ms its codec put in front of it are heard", []),
    ("a start without a word of those samples", False, lambda r: edit(deletion(r), lambda d: d["captionsRead"]["scan"]["starts"][1].pop("priming")), "'priming' is a required property", []),
    ("less than none of them", False, lambda r: edit(deletion(r), lambda d: d["captionsRead"]["scan"]["starts"][1].update(priming=-0.021)), "-0.021 is less than the minimum of 0", []),
    *((f"a complete scan of form 5 without its {k}", False, lambda r, k=k: edit(deletion(r), lambda d: d["captionsRead"]["scan"].pop(k)),
       f"'{k}' is a required property", []) for k in ("starts", "subtitles")),
    ("a start as a text", False, lambda r: edit(deletion(r), lambda d: d["captionsRead"]["scan"]["starts"][1].update(at="0.0")), "'0.0' is not of type 'number', 'null'", []),
    ("a scan of form 4, which says neither: a record as good as it was", True,
     lambda r: by_form(r), "OK", []),
    # the gate takes no scan of form 4 any more: of a deletion done before 2027-01-01 that alone is a note
    *((f"a deletion of {at[:10]} by a scan of form 4: a note", True, lambda r, at=at: (after_counts_rule(r, at), by_form(r)),
       "deleted, before 2027-01-01, by a scan of form 4, which the gate takes no more (closedCaptions: ", [], "deletes an original the gate keeps")
      for at in ("2026-12-23T00:00:00Z", "2026-12-24T08:15:00Z", "2026-12-31T23:59:59Z")),
    *((f"one of {at[:10]}", False, lambda r, at=at: (after_counts_rule(r, at), by_form(r)),
       "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", [], "by a scan of form 4")
      for at in ("2027-01-01T00:00:00Z", "2027-01-02T08:15:00Z")),
    ("one of December by a scan of form 3", False, lambda r: (after_scan_rule(r), by_form(r, 3)),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", [], "by a scan of form"),
    ("one by a scan of form 4 of half the picture", False,
     lambda r: (after_scan_rule(r), by_form(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"].update(span={"start": 0.0, "end": 367.0}))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", [], "by a scan of form 4"),
    ("one by a scan of form 4 that counts another number of chapters: a loss nobody accepted, as before", False,
     lambda r: (after_scan_rule(r), by_form(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"].update(chapters=99))),
     "deletes an original whose loss nobody accepted (chapters", []),
    ("one by a scan of form 4 that accepts those chapters", True,
     lambda r: (after_scan_rule(r), by_form(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"].update(chapters=99)), accept(r, "chapters")),
     "deleted, before 2027-01-01, by a scan of form 4", []),
    ("the same from 2027-01-01 on, when such a scan says nothing", False,
     lambda r: (after_counts_rule(r, "2027-01-01T00:00:00Z"), by_form(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"].update(chapters=99)), accept(r, "chapters")),
     "accepted names chapters, which the records do not say the package failed to carry", []),
    ("one by a scan of form 4 whose version was removed since: a note", True, lambda r: (replaced_later(r), after_scan_rule(r), by_form(r)),
     "deleted, before 2027-01-01, by a scan of form 4, which the gate takes no more (closedCaptions: ", [], "nobody accepted"),
    ("the same, and the scan of half the picture, with another number of chapters", False,
     lambda r: (replaced_later(r), after_scan_rule(r), by_form(r), edit(deletion(r), lambda d: d["captionsRead"]["scan"].update(span={"start": 0.0, "end": 367.0}, chapters=99))),
     "deletes an original the gate keeps (closedCaptions: ", [], "nobody accepted"),
    ("one by a scan of form 4 for a package as long as nine tenths of the original", False,
     lambda r: (after_scan_rule(r), by_form(r), edit(pkg(gone(r)), lambda d: d.update(durationMs=d["durationMs"] * 9 // 10))),
     "duration", []),
    ("one for a package that says neither where it starts nor its pictures", False,
     lambda r: (after_counts_rule(r), edit(pkg(gone(r)), lambda d: [x.pop(k, None) for x in d["renditions"]["video"] + d["renditions"]["audio"]
                                                                    for k in ("startMs", "pictures")])),
     "deletes an original the gate keeps (pictures: its package does not say how many pictures", []),
    ("the same, made before 2027-01-01: a note, as every package on disk is", True,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: [x.pop(k, None) for x in d["renditions"]["video"] + d["renditions"]["audio"]
                                                                  for k in ("startMs", "pictures")])),
     "deleted, before 2027-01-01, an original whose package doesn't show that it has", [], "before 2026-12-23"),
    ("one for a package with a thousand pictures less", False,
     lambda r: (after_counts_rule(r), edit(pkg(gone(r)), lambda d: d["renditions"]["video"][0].update(pictures=16616))),
     "deletes an original the gate keeps (pictures: its top video rendition has 16616 pictures, the original 17616", []),
    ("one that accepts lost pictures", False, lambda r: accept(r, "pictures"), "accepted names pictures, which no deletion accepts", []),
    ("one that accepts a sound out of step", False, lambda r: accept(r, "soundStart"), "accepted names soundStart, which no deletion accepts", []),
    ("one for a package with every line of its subtitle", True,
     lambda r: (after_counts_rule(r), keeps_subtitle(r, cues=900, emptyCues=0)), "OK", ["--check-checksums"], "doesn't show that it has"),
    ("one for a package with half the lines of its subtitle", False,
     lambda r: (after_counts_rule(r), keeps_subtitle(r, cues=450, emptyCues=0)),
     "deletes an original whose loss nobody accepted (subtitleCues:2: ", []),
    ("the same, accepted by a person", True,
     lambda r: (after_counts_rule(r), keeps_subtitle(r, cues=450, emptyCues=0), accept(r, "subtitleCues:2")), "OK", []),
    ("the same, made before 2027-01-01: a note", True,
     lambda r: (after_scan_rule(r), keeps_subtitle(r, cues=450, emptyCues=0)),
     "deleted, before 2027-01-01, an original whose package doesn't show that it has", []),
    ("one that accepts lost lines of a subtitle that has them all", False,
     lambda r: (after_counts_rule(r), keeps_subtitle(r, cues=900, emptyCues=0), accept(r, "subtitleCues:2")),
     "accepted names subtitleCues:2, which the records do not say the package failed to carry", []),
    ("a package that says how many pictures it has as a text", False,
     lambda r: edit(pkg(gone(r)), lambda d: d["renditions"]["video"][0].update(pictures="17616")), "'17616' is not of type 'integer'", []),
    ("a package that says less than no cues", False,
     lambda r: edit(pkg(version_of(episode(r, 1), True)), lambda d: d["subtitles"][0].update(cues=-1)), "-1 is less than the minimum of 0", []),
    ("a package whose sound starts before 0", True,
     lambda r: edit(pkg(gone(r)), lambda d: d["renditions"]["audio"][0].update(startMs=-21)), "OK", []),
    ("the scan of a deletion that lists a subtitle without its events", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(subtitles=[{"index": 2}]))), "'events' is a required property", []),
    ("a deletion for a package whose sound names no stream, nobody told", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["renditions"]["audio"][0].pop("sourceStreamIndex")),
                edit(deletion(r), lambda d: d["accepted"].remove("audioChannels:1"))),
     "deletes an original whose loss nobody accepted (audioTrack:1: no rendition is of sound 1", []),
    ("a scan that says where it ends as a text", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(endsAt="9"))), "'9' is not of type 'integer'", []),
    ("the scan of a deletion says its first frame without its side data", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(firstFrame={"primaries": None, "transfer": None, "matrix": None}))), "'sideData' is a required property", []),
    ("the scan of a deletion says how many chapters its file holds as a text", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(chapters="9"))), "'9' is not of type 'integer'", []),
    ("a deletion by a scan of a file that goes on where it ended", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(endsAt=MOVIE_FILE["sizeBytes"] - 1)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion by a scan that doesn't say where it ended", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(endsAt=None)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose version was replaced by one that proves its source as well, and removed", True, replaced_later, "OK", []),
    ("the same, its original in fields", False, lambda r: (replaced_later(r), in_fields(movie_source(r))), "deletes an original the gate keeps (interlaced: ", []),
    ("a deletion that accepts a sound of an original its version has not: a name it may have, and no loss of this one", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["accepted"].append(f"audioTrack:{NOWHERE}:3"))),
     f"accepted names audioTrack:{NOWHERE}:3, which the records do not say the package failed to carry", [], "does not match"),
    ("one that accepts three things in one", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["accepted"].append("audioTrack:a:b:3"))), "does not match", []),
    ("a deletion for a package that was never finished", False,
     lambda r: (after_scan_rule(r), [os.remove(p) for p in (pkg(gone(r)), sums(gone(r)), os.path.join(gone(r), ".complete"))]),
     "package: it has no package, or one that can't be read", []),
    ("a deletion for a stale package", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d.update(state="stale"))),
     "deletes an original the gate keeps (package: its package is 'stale', not complete)", []),
    ("a deletion for a package none of whose files was hashed", False, lambda r: (after_scan_rule(r), pending(gone(r))),
     "deletes an original the gate keeps (package: the checksums of its package are pending)", []),
    ("a deletion for a package without a .complete", False,
     lambda r: (after_scan_rule(r), os.remove(os.path.join(gone(r), ".complete"))),
     "package: its package is not finished: no .complete beside it that names its record", []),
    ("a deletion for a stale package, made before 2026-12-23: a note", True,
     lambda r: (later(r), edit(pkg(gone(r)), lambda d: d.update(state="stale"))),
     "deleted, before 2026-12-23, an original the gate keeps today (package: its package is 'stale', not complete)", []),
    ("a deletion for a package whose essence is empty", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d.update(essence={}))),
     "records: the essence its package states is not what its renditions, subtitles and fonts say", []),
    ("a deletion for a package whose essence has a surround it has no rendition of", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["essence"].update(surround=True, maxAudioChannels=6)),
                edit(deletion(r), lambda d: [d["accepted"].remove(k) for k in ("surround", "maxAudioChannels")])),
     "deletes an original whose loss nobody accepted (maxAudioChannels; surround)", []),
    ("a deletion of an original whose essence is empty", False,
     lambda r: (after_scan_rule(r), edit(movie_source(r), lambda d: d.update(essence={}))),
     "records: the essence its record states is not what its streams and its probe say", []),
    ("a deletion of an original whose record lists a sound less than its probe", False,
     lambda r: (after_scan_rule(r), edit(movie_source(r), lambda d: d.update(streams=[
         x for x in d["streams"] if x["type"] != "audio"]))), "deletes an original the gate keeps (records: ", []),
    ("a deletion for a package whose picture is a copy", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["renditions"]["video"][0].update(encoder="copy"))),
     "deletes an original the gate keeps (copiedPicture: its top video rendition is not known to be encoded (encoder 'copy')", []),
    ("a deletion for a package that doesn't say what encoded its picture", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["renditions"]["video"][0].pop("encoder"))),
     "deletes an original the gate keeps (copiedPicture: ", []),
    ("one that accepts it", False, lambda r: accept(r, "copiedPicture"), "accepted names copiedPicture, which no deletion accepts", []),
    ("a deletion of an original whose scan found HDR10+", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(hdr10plus=True)))),
     "deletes an original whose loss nobody accepted (hdr10Plus: its picture carries HDR10+, which no package does)", []),
    ("one that accepts its loss", True,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(hdr10plus=True))),
                accept(r, "hdr10Plus")), "OK", []),
    # record logic 19: colour of more detail than 4:2:0 is a loss a person may accept
    ("a deletion of an original in 4:4:4 that doesn't accept what that loses", False,
     lambda r: (after_scan_rule(r), reprobe(gone_sources(r)[0], lambda d: probe_film(d).update(pix_fmt="yuv444p"))),
     "deletes an original whose loss nobody accepted (chroma: ", []),
    ("one that accepts it", True,
     lambda r: (after_scan_rule(r), reprobe(gone_sources(r)[0], lambda d: probe_film(d).update(pix_fmt="yuv444p")),
                accept(r, "chroma")), "OK", []),
    ("a deletion for a package made of another source", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d.update(sourceIds=[NOWHERE]))),
     "deletes an original the gate keeps (sources: the version is made of 1 originals", []),
    ("one that accepts that", False, lambda r: accept(r, "sources"), "accepted names sources, which no deletion accepts", []),
    ("a package that names its sources by no id", False, lambda r: edit(pkg(gone(r)), lambda d: d.update(sourceIds=["one"])),
     "'one' does not match", []),
    ("a package that names no source in its list", False, lambda r: edit(pkg(gone(r)), lambda d: d.update(sourceIds=[])),
     "sourceIds", []),
    ("a deletion whose scan and whose package's read-through read other bytes", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(sha256="sha256:" + "0" * 64)))),
     "deletes an original the gate keeps (closedCaptions: its caption scan and the read-through of its frames read other bytes", []),
    ("a deletion whose package's read-through gives no sha256", False,
     lambda r: (after_scan_rule(r), edit(pkg(gone(r)), lambda d: d["scan"]["verified"].pop("sha256"))),
     "deletes an original the gate keeps (interlaced: no scan of a package of the title read every frame", []),
    ("a scan without the file's sha256", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(sha256=None))), "'sha256' is a required property", []),
    ("one that doesn't say whether it found HDR10+", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(hdr10plus=None))), "'hdr10plus' is a required property", []),
    ("a scan of form 1, which had neither: valid, and it tells nothing", True,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(form=1, hdr10plus=None, sha256=None))), "OK", []),
    ("a deletion that goes by a scan of form 1", False,
     lambda r: (after_scan_rule(r), edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(form=1, hdr10plus=None, sha256=None)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion that accepts that there is no package", False, lambda r: accept(r, "package"),
     "accepted names package, which no deletion accepts", []),
    ("a deletion that accepts that its records can't be read", False, lambda r: accept(r, "records"),
     "accepted names records, which no deletion accepts", []),
    ("a source record from before 2026-12-23 whose essence is not its streams': a note", True,
     lambda r: edit(episode_source(r, 1), lambda d: d["essence"].update(commentaryTracks=3)),
     "written before 2026-12-23, it stays valid, and the deletion gate keeps the original", []),
    ("one from then on", False,
     lambda r: edit(episode_source(r, 1), lambda d: (d["essence"].update(commentaryTracks=3), d.update(takenAt="2026-12-23T00:00:00Z"))),
     "not what its streams and its probe say: commentaryTracks: the deletion gate computes both", []),
    ("a package from 2026-12-23 on whose essence is not its renditions'", False,
     lambda r: edit(pkg(kept(r)), lambda d: (d["essence"].update(commentaryTracks=1), d.update(createdAt="2026-12-23T00:00:00Z"))),
     "not what its renditions, subtitles and fonts say: commentaryTracks", []),
    ("a deletion whose package's read-through saw frames comb in runs, made while windows were enough: a note", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].pop("scan")),
                edit(pkg(gone(r)), lambda d: d["scan"]["verified"].update(seen=17616))),
     "deleted, before 2026-12-23, an original whose windows alone told no closed captions", []),
    ("a package's scan with every value of a proof", True,
     lambda r: edit(pkg(primary(episode(r, 2))), lambda d: (d.update(scan=json.load(open(pkg(gone(r))))["scan"]),
                                                            d["essence"].update(scan="none"))), "OK", []),
    ("a package's read-through of a stream below 0", False,
     lambda r: edit(pkg(gone(r)), lambda d: d["scan"]["verified"].update(streamIndex=-1)), "-1 is less than the minimum of 0", []),
    ("a read-through whose qh1 is no hash", False,
     lambda r: edit(pkg(gone(r)), lambda d: d["scan"]["verified"].update(qh1="0" * 64)), "does not match", []),
    ("a source record whose windows were read of another file than the record's", False,
     lambda r: edit(movie_source(r), lambda d: picture(d).update(**dict(picture_read(), captionSizeBytes=1))),
     "the caption windows of its record's picture were read of another file than its record's: 1 bytes", []),
    ("a source record whose windows name no file, its scan its own: not known to the gate, a note", True,
     lambda r: (knows_none(movie_source(r)), edit(movie_source(r), lambda d: [picture(d).pop(k) for k in (
         "captionSizeBytes", "captionQh1")])), "by windows that don't name the file they were read of", []),
    ("a complete scan that says no file it read", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(qh1=None))),
     "'qh1' is a required property", []),
    ("a source record whose scan read another file than the record's", False,
     lambda r: (knows_none(movie_source(r), clean_scan(sizeBytes=1)), edit(movie_source(r), lambda d: d["essence"].pop(
         "closedCaptionsKnown"))), "the scan of the picture's packets read another file than the record's: 1 bytes", []),
    ("a source record whose scan read other bytes than its fixity says the file has", False,
     lambda r: (knows_none(movie_source(r)), edit(movie_source(r), lambda d: (d["essence"].pop("closedCaptionsKnown"), d["file"]["fixity"].update(
         sha256="sha256:" + "0" * 64)))), "the scan of the picture's packets read other bytes than the record's file has", []),
    ("a source record whose scan read the bytes its fixity says the file has", True,
     lambda r: (knows_none(movie_source(r)), edit(movie_source(r), lambda d: d["file"]["fixity"].update(sha256=MOVIE_SHA256))), "OK", []),
    ("a deletion after the rule of an original its record knew none of by its windows, no read, made while they were "
     "enough: a note", True,
     lambda r: (later(r), [knows_captions(p) for p in gone_sources(r)], edit(deletion(r), lambda d: d.pop("captionsRead"))),
     "deleted, before 2026-12-23, an original whose windows alone told no closed captions", []),
    ("a deletion of an original whose probe says closed captions, though its read tells none", False,
     lambda r: (after_scan_rule(r), [reprobe(p, lambda d: probe_film(d).update(closed_captions=1)) for p in gone_sources(r)]),
     "deletes an original the gate keeps (closedCaptions: a stream of its probe says closed captions)", []),
    ("the same deletion made while windows alone were enough, which did not ask the probe: a note", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].pop("scan")),
                [reprobe(p, lambda d: probe_film(d).update(closed_captions=1)) for p in gone_sources(r)]),
     "deleted, before 2026-12-23, an original whose windows alone told no closed captions", []),
    ("a deletion made then whose record knew none, and whose own read had a window that failed: a note", True,
     lambda r: (later(r), [knows_captions(p) for p in gone_sources(r)], edit(deletion(r), lambda d: (
         d["captionsRead"].pop("scan"), d["captionsRead"]["windows"][2].update(
             frames=0, end=d["captionsRead"]["windows"][2]["start"], interlacedFrames=0, repeatFrames=0)))),
     "deleted, before 2026-12-23, an original whose windows alone told no closed captions", []),
    ("a deletion whose scan found captions no window shows", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(
         complete=False, captions=True, packets=None, span=None))), "the read it carries shows closed captions", []),
    ("a complete scan that says no packets", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan=clean_scan(packets=None))),
     "'packets' is a required property", []),
    ("a scan that is no scan", False, lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(scan="clean")),
     "'clean' is not of type 'object'", []),
    ("a deletion of an original whose record's scan tells none, no read", True,
     lambda r: (after_scan_rule(r), [knows_none(p) for p in gone_sources(r)],
                edit(deletion(r), lambda d: d.pop("captionsRead"))), "OK", []),
    ("a deletion of an original whose record knows none by its windows alone, no read", False,
     lambda r: (after_scan_rule(r), [knows_captions(p) for p in gone_sources(r)],
                edit(deletion(r), lambda d: d.pop("captionsRead"))),
     "deletes an original the gate keeps (closedCaptions: its essence says it knows its closed captions, which its "
     "record's streams don't bear out", []),
    ("a source record that knows none by its windows and its scan", True, lambda r: knows_none(movie_source(r)), "OK", [],
     "by its caption windows alone"),
    ("a source record that knows none by its windows alone, of record logic before 12: valid, a note", True,
     lambda r: knows_captions(movie_source(r)), "by its caption windows alone", []),
    ("a source record that keeps a scan cut short that found none", False,
     lambda r: (knows_none(movie_source(r), clean_scan(complete=False)), edit(movie_source(r), lambda d: (
         picture(d).pop("captionSignature"), d["essence"].pop("closedCaptionsKnown")))),
     "$.streams[0].captionScan.captions: True was expected", []),
    ("a source record that keeps a scan cut short at the signature it found", True,
     lambda r: (knows_none(movie_source(r), clean_scan(complete=False, captions=True, packets=None, span=None,
                                                       sizeBytes=None, qh1=None), True),
                edit(movie_source(r), lambda d: (picture(d).update(closedCaptions=True),
                                                 d["essence"].update(closedCaptions=True)))), "OK", []),
    ("a source record whose captionSignature is not what its scan says", False,
     lambda r: (knows_none(movie_source(r)), edit(movie_source(r), lambda d: picture(d).pop("captionSignature"))),
     "the picture's captionSignature is None, where the scan of its packets says False", []),
    ("a source record whose scan read another codec than its picture's", False,
     lambda r: knows_none(movie_source(r), clean_scan(codec="hevc")),
     "the scan of the picture's packets read them as hevc, where the picture is h264", []),
    ("a deletion after the rule whose read is five windows without the start, made before the plan", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(
         windows=d["captionsRead"]["windows"][1:] + [dict(d["captionsRead"]["windows"][1], at=0.2, start=146.8,
                                                         end=148.8)]))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion before the rule whose read is five windows and a stray one, made before the plan: a note", True,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(
         windows=d["captionsRead"]["windows"][1:] + [dict(d["captionsRead"]["windows"][1], at=0.2, start=146.8,
                                                         end=148.8)])), "OK", []),
    ("a deletion after the rule whose read is the whole picture, every packet decoded", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17616, "captions": False, "interlacedFrames": 0,
          "repeatFrames": 0, "whole": True, "packets": 17616, "leading": 0}]))), "OK", []),
    ("a deletion after the rule whose whole read missed a packet", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17615, "captions": False, "interlacedFrames": 0, "whole": True, "packets": 17616,
          "leading": 0}]))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose whole read decoded every packet but the stream's two leading pictures", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17614, "captions": False, "interlacedFrames": 0, "whole": True, "packets": 17616,
          "leading": 2}]))), "OK", []),
    ("a deletion after the rule whose whole read decoded one fewer than every packet but its leading pictures", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17613, "captions": False, "interlacedFrames": 0, "whole": True, "packets": 17616,
          "leading": 2}]))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose whole read decoded its leading pictures too", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17616, "captions": False, "interlacedFrames": 0, "whole": True, "packets": 17616,
          "leading": 2}]))), "OK", []),
    ("a deletion after the rule whose whole read gives no leading pictures", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17616, "captions": False, "whole": True, "packets": 17616}]))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a whole read with more than 16 leading pictures", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17599, "captions": False, "whole": True, "packets": 17616,
          "leading": 17}])), "17 is greater than the maximum of 16", []),
    # the plan's span, its tolerance, its gop and its windows of all their packets
    # every original-deleted event is held to its source's gate, whatever became of its version
    ("a deletion after the rule of an original in fields, its version removed a day later", False,
     lambda r: (later(r), [in_fields(p) for p in gone_sources(r)], remove_version(movie(r), gone(r), at="2026-11-19T10:00:00Z")),
     "deletes an original the gate keeps (interlaced: its record is marked interlaced)", []),
    ("a deletion after the rule whose read shows captions, its version removed a day later", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"]["windows"][2].update(captions=True)),
                remove_version(movie(r), gone(r), at="2026-11-19T10:00:00Z")),
     "the read it carries shows closed captions", []),
    ("a deletion before the rule of an original in fields, its version removed: a note", True,
     lambda r: ([in_fields(p) for p in gone_sources(r)], remove_version(movie(r), gone(r), at="2026-11-19T10:00:00Z")),
     "deleted, before 2026-11-16, an original the gate keeps today (interlaced", []),
    # an original the library never held - its source keeps no fixity, no version lists it, the event accepted
    # nothing and carries no read - is history: a note at any date
    ("an adopt's event of an original gone before the library recorded it, after the rule: history, a note", True,
     lambda r: never_held_case(r), "records an original the library never held", []),
    ("the same event on a source that keeps its fixity, after the rule", False,
     lambda r: never_held_case(r, fixity=True), "deletes an original the gate keeps", []),
    ("the same event, its source without fixity, that accepted a loss, after the rule", False,
     lambda r: never_held_case(r, accepted=["surround"]), "deletes an original the gate keeps", []),
    ("the same event, its source without fixity, that carries a read of a failed window, after the rule", False,
     lambda r: never_held_case(r, read=True), "deletes an original the gate keeps", []),
    ("a source without fixity whose original a version lists, deleted since", False,
     lambda r: never_held_case(r, listed=True), "keeps no fixity, though a version lists its original", []),
    # from the rule on an original-deleted event names its source; an older one that names none, its version gone,
    # can no longer be held to its gate
    ("a deletion after the rule that names no source", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d.pop("sourceId"))), "names no source: from 2026-11-16 on", []),
    ("a deletion after the rule that names no source, its version removed a day later", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d.pop("sourceId")),
                remove_version(movie(r), gone(r), at="2026-11-19T10:00:00Z")), "names no source: from 2026-11-16 on", []),
    ("a deletion before the rule that names no source, its version removed: a note", True,
     lambda r: (edit(deletion(r), lambda d: d.pop("sourceId")), remove_version(movie(r), gone(r), at="2026-11-19T10:00:00Z")),
     "can no longer be held to its gate", []),
    # the record's picture is its probe's film, of its codec
    ("a record whose picture's codec is not its probe's film's", False,
     lambda r: [reprobe(p, lambda d: next(x for x in d["streams"] if x["codec_type"] == "video").update(codec_name="hevc"))
                for p in gone_sources(r)],
     "the picture's codec is 'h264', where its probe's film is 'hevc'", []),
    ("a record whose picture its record marks an attachment, unlike its probe", False,
     lambda r: [edit(p, lambda d: picture(d)["dispositions"].update(attachedPic=True)) for p in gone_sources(r)],
     "the record's picture is stream None, where its probe's film (by the closed lists' cover rule) is stream 0", []),
    # no key twice in a kept probe, and no NaN or Infinity in any record
    ("a kept probe that gives a key twice", False,
     lambda r: [raw_replace(os.path.join(os.path.dirname(p), "ffprobe.json"), '"format_name": "matroska,webm"',
                            '"format_name": "matroska,webm", "format_name": "flv"') for p in gone_sources(r)],
     "gives the key format_name twice", []),
    ("an event that gives NaN", False,
     lambda r: raw_replace(deletion(r), '"frames": 48', '"frames": NaN'), "NaN is no number a record holds", []),
    ("an event that gives a number past what a float holds, 1e999, which is Infinity", False,
     lambda r: raw_replace(deletion(r), '"frames": 48', '"frames": 1e999'), "1e999 is no number a record holds", []),
    ("a source record that gives Infinity", False,
     lambda r: [raw_replace(p, '"durationMs": 734000', '"durationMs": Infinity') for p in gone_sources(r)],
     "Infinity is no number a record holds", []),
    ("a deletion after the rule whose read reports a span its record's probe does not give", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"]["span"].update(end=736.0))),
     "reports the span 0.0-736.0 s, where its record's probe gives 0.000-734.000 s", []),
    ("a deletion whose read's span is its record's within a frame step and 0.5 s", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"]["span"].update(start=-0.5, end=734.54))),
     "OK", []),
    ("a deletion whose read's span lies a hair more than a frame step and 0.5 s off its record's", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"]["span"].update(start=-0.55)),
     "reports the span -0.55-734.0 s", []),
    ("a deletion after the rule whose read reports no span", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].pop("span"))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose record's probe gives no frame rate to place the windows by", False,
     lambda r: (later(r), [reprobe(p, lambda d: [next(x for x in d["streams"] if x["codec_type"] == "video").pop(k)
                                                for k in ("avg_frame_rate", "r_frame_rate")]) for p in gone_sources(r)]),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known; interlaced: no scan", []),
    ("a deletion after the rule whose read has a seventh window past the plan's six", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"]["windows"].append(
         dict(d["captionsRead"]["windows"][-1], at=0.95, start=700.0, end=702.0)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose read has a window of fewer frames than half its packets", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"]["windows"][3].update(
         frames=23, interlacedFrames=0, repeatFrames=0))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose read has a window of half its packets", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"]["windows"][3].update(
         frames=24, end=round(d["captionsRead"]["windows"][3]["start"] + 1, 3), interlacedFrames=0, repeatFrames=0))),
     "OK", []),
    ("a deletion after the rule whose windows start 20 s before their places, each its keyframe the last before", True,
     lambda r: (later(r), edit(deletion(r), lambda d: [w.update(start=round(w["start"] - 20, 3), end=round(w["end"] - 20, 3),
                                                               keyframeBefore=True)
                                                      for w in d["captionsRead"]["windows"][1:]])), "OK", []),
    ("a deletion after the rule whose windows start 20 s before their places, no keyframe said", False,
     lambda r: (later(r), edit(deletion(r), lambda d: [w.update(start=round(w["start"] - 20, 3), end=round(w["end"] - 20, 3))
                                                      for w in d["captionsRead"]["windows"][1:]])),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion whose read's keyframeBefore is no boolean", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"]["windows"][2].update(keyframeBefore="yes")),
     "'yes' is not of type 'boolean'", []),
    ("a deletion after the rule whose windows start a keyframe before their places, within the slack", True,
     lambda r: (later(r), edit(deletion(r), lambda d: [w.update(start=round(w["start"] - 1.5, 3), end=round(w["end"] - 1.5, 3))
                                                      for w in d["captionsRead"]["windows"][1:]])), "OK", []),
    ("a deletion after the rule whose windows start a keyframe before their places, a gop of 0", False,
     lambda r: (later(r), edit(deletion(r), lambda d: (d["captionsRead"].update(gop=0), [
         w.update(start=round(w["start"] - 1.5, 3), end=round(w["end"] - 1.5, 3)) for w in d["captionsRead"]["windows"][1:]]))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose windows overlap, a gop of 0", False,
     lambda r: (later(r), edit(deletion(r), lambda d: (d["captionsRead"].update(gop=0),
                                                      d["captionsRead"]["windows"][2].update(end=d["captionsRead"]["windows"][3]["start"] + 1)))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose read reports a gop of 80 s, above the 50 s its first 1200 packets hold at "
     "24 frames a second", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(gop=80.0))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose whole read reports such a gop", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(gop=80.0, windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17616, "captions": False, "interlacedFrames": 0,
          "repeatFrames": 0, "whole": True, "packets": 17616, "leading": 0}]))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule whose whole read reports a gop of 50 s, all its first 1200 packets hold", True,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(gop=50.0, windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 17616, "captions": False, "interlacedFrames": 0,
          "repeatFrames": 0, "whole": True, "packets": 17616, "leading": 0}]))), "OK", []),
    ("a deletion after the rule whose whole read does not cover its record's span", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 700.0, "frames": 16800, "captions": False, "whole": True, "packets": 16800}]))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a picture whose read measured an end its probe does not give, its essence knowing it has no captions", False,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(**dict(picture_read(), captionSpan={"start": 0.0, "end": 744.0})),
                                                d["essence"].update(closedCaptionsKnown=True))),
     "the essence knows the closed captions exactly when", []),
    ("a picture whose read measured an end its probe does not give, its captions not known", True,
     lambda r: edit(movie_source(r), lambda d: picture(d).update(**dict(picture_read(), captionSpan={"start": 0.0, "end": 744.0}))),
     "OK", []),
    ("a whole read beside other windows", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"]["windows"].append(
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 10, "captions": False, "whole": True, "packets": 10})),
     "a read of the whole picture beside other windows", []),
    ("a whole read without its packets", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(windows=[
         {"at": 0, "start": 0.0, "end": 734.0, "frames": 10, "captions": False, "whole": True}])),
     "'packets' is a dependency of 'whole'", []),
    ("a deletion after the rule of an original whose windows show captions, no read", False,
     lambda r: (later(r), [knows_captions(p, has=True) for p in gone_sources(r)],
                edit(deletion(r), lambda d: d.pop("captionsRead"))),
     "deletes an original the gate keeps (closedCaptions", []),
    ("a deletion after the rule of an original never read, no read", False,
     lambda r: (later(r), edit(deletion(r), lambda d: d.pop("captionsRead"))),
     "deletes an original the gate keeps (closedCaptions: its closed captions are not known)", []),
    ("a deletion after the rule of an original in fields", False,
     lambda r: (later(r), [in_fields(p) for p in gone_sources(r)]),
     "deletes an original the gate keeps (interlaced: its record is marked interlaced)", []),
    ("a deletion after the rule of an original off the closed lists", False,
     lambda r: (later(r), [(reprobe(p, lambda d: next(x for x in d["streams"] if x["codec_type"] == "video").update(
         codec_name="vc1")), edit(p, lambda d: (picture(d).update(codec="vc1"), d.update(offList=["codec:vc1"]))))
                           for p in gone_sources(r)]),
     "deletes an original the gate keeps (closedCaptions: off the closed lists: codec:vc1", []),
    ("a deletion after the rule of an original whose kept probe can't be read", False,
     lambda r: (later(r), [(open(os.path.join(os.path.dirname(p), "ffprobe.json"), "w").write("[]"),
                            edit(p, lambda d, p=p: d["probe"].update(
                                sha256="sha256:" + digest(os.path.join(os.path.dirname(p), "ffprobe.json")))))
                           for p in gone_sources(r)]),
     "its probe can't be read", []),
    ("a deletion before the rule of an original in fields: a note of what was lost", True,
     lambda r: [in_fields(p) for p in gone_sources(r)], "OK", []),
    ("a deletion whose read is dated after it", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(at="2027-01-01T00:00:00Z")),
     "the read it carries is dated 2027-01-01T00:00:00Z, after the deletion it allowed", []),
    ("a record that gives a key twice", False,
     lambda r: (lambda text: (open(deletion(r), "w").write(text.replace('"captions": false',
                                                                       '"captions": true,\n "captions": false', 1)),
                               write_sums(os.path.dirname(deletion(r)), ["event.json"])))(open(deletion(r)).read()),
     "gives the key captions twice", []),
    ("a source whose picture's field order is not its probe's", False,
     lambda r: edit(movie_source(r), lambda d: picture(d).update(fieldOrder=None)),
     "the picture's field order is None, where its probe gives 'progressive'", []),
    ("a source whose container's format is not its probe's", False,
     lambda r: edit(movie_source(r), lambda d: d["container"].update(format="mpegts")),
     "the container's format is 'mpegts', where its probe gives 'matroska,webm'", []),
    ("a source whose kept probe is no probe", False,
     lambda r: reprobe(movie_source(r), lambda d: d.update(streams=[])), "its probe is no probe", []),
    ("a deletion whose read has no window", False, lambda r: edit(deletion(r), lambda d: d["captionsRead"].update(windows=[])),
     "should be non-empty", []),
    ("a deletion whose read counted interlaced frames", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"]["windows"][0].update(interlacedFrames=12)),
     "the read it carries counted interlaced frames", []),
    ("a deletion whose read counts more interlaced frames than it decoded", False,
     lambda r: edit(deletion(r), lambda d: d["captionsRead"]["windows"][0].update(repeatFrames=60)),
     "counts 60 repeatFrames of the 48 frames it decoded", []),
    ("a read on an event that deletes nothing", False,
     lambda r: edit(supersede(r), lambda d: d.update(captionsRead={"windows": [], "at": d["at"]})),
     "captionsRead", []),
    ("a picture whose packets carry a caption signature, its captions known", True,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(captionSignature=True, closedCaptions=True),
                                                d["essence"].update(closedCaptions=True, closedCaptionsKnown=True))),
     "OK", []),
    ("a picture whose packets carry a caption signature, its stream not saying the captions", False,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(captionSignature=True),
                                                d["essence"].update(closedCaptionsKnown=True))),
     "shows closed captions its stream does not say", []),
    ("a source with a caption track of its own, its captions known", True,
     lambda r: edit(movie_source(r), lambda d: (d["streams"].append(dict(
         next(x for x in d["streams"] if x["type"] == "subtitle"), index=9, codec="eia_608", closedCaptions=True)),
         d["essence"].update(closedCaptions=True, closedCaptionsKnown=True,
                             subtitleTracks=d["essence"]["subtitleTracks"] + 1))),
     "OK", []),
    ("a source with a caption track of its own, its essence not saying the captions", False,
     lambda r: edit(movie_source(r), lambda d: (d["streams"].append(dict(
         next(x for x in d["streams"] if x["type"] == "subtitle"), index=9, codec="eia_608", closedCaptions=True)),
         d["essence"].update(closedCaptionsKnown=True, subtitleTracks=d["essence"]["subtitleTracks"] + 1))),
     "a stream carries closed captions the essence does not say", []),
    ("a caption window that counts more interlaced frames than it decoded", False,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: picture(d)["captionWindows"][1].update(
         interlacedFrames=49))),
     "counts 49 interlacedFrames of the 48 frames it decoded", []),
    ("a caption window that counted interlaced frames, its essence not in fields", False,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: picture(d)["captionWindows"][1].update(
         interlacedFrames=20))),
     "counted interlaced frames, and the essence does not say the picture is in fields", []),
    ("a caption window that counted interlaced frames, its essence in fields", True,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: (
         picture(d)["captionWindows"][1].update(interlacedFrames=20), d["essence"].update(interlaced=True)))),
     "OK", []),
    ("an essence that knows a source its offList and its probe put off the closed lists has no captions", False,
     lambda r: (knows_captions(movie_source(r)), reprobe(movie_source(r), lambda d: d["format"].update(format_name="flv")),
                edit(movie_source(r), lambda d: (d["container"].update(format="flv"),
                                                 d.update(offList=["container:flv"])))),
     "the essence knows the closed captions exactly when", []),
    ("a source record whose offList is what the closed lists say of its probe", True,
     lambda r: edit(movie_source(r), lambda d: d.update(offList=[])), "OK", []),
    ("a source record whose offList is not what the closed lists say of its probe", False,
     lambda r: edit(movie_source(r), lambda d: d.update(offList=["codec:vc1"])),
     "offList says ['codec:vc1'], where the closed lists say [] of its probe", []),
    ("an HEVC picture whose windows show no captions, its essence knowing it has none though its packets were "
     "not read whole", False,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: picture(d).update(codec="hevc")),
                reprobe(movie_source(r), lambda d: probe_film(d).update(codec_name="hevc"))),
     "the essence knows the closed captions exactly when", []),
    ("an HEVC picture whose windows show no captions and whose packets carry no caption signature, its essence "
     "knowing it has none", True,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: picture(d).update(
         codec="hevc", captionSignature=False)), reprobe(movie_source(r), lambda d: probe_film(d).update(codec_name="hevc"))),
     "OK", []),
    ("an essence that knows a source in a container off the closed list has no captions", False,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: (d["container"].update(format="flv"), d.pop("offList", None))),
                reprobe(movie_source(r), lambda d: d["format"].update(format_name="flv"))),
     "the essence knows the closed captions exactly when", []),
    ("a source in a container off the closed list, its captions not known", True,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: (
         (d["container"].update(format="flv"), d.pop("offList", None)), d["essence"].pop("closedCaptionsKnown"))),
                reprobe(movie_source(r), lambda d: d["format"].update(format_name="flv"))), "OK", []),
    ("an essence that knows a picture in a codec off the closed list has no captions", False,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: (picture(d).update(codec="vc1"),
                                                                                  d.pop("offList", None)))),
     "the essence knows the closed captions exactly when", []),
    ("an essence that knows a source with a stream of a kind off the closed list has no captions", False,
     lambda r: (knows_captions(movie_source(r)), edit(movie_source(r), lambda d: (d["streams"].append(
         {"index": 9, "type": "data", "codec": None, "language": None, "languageRaw": None, "title": None,
          "dispositions": picture(d)["dispositions"]}), d.pop("offList", None)))),
     "the essence knows the closed captions exactly when", []),
    ("an essence that knows a picture whose window showed captions in a container off the closed list", True,
     lambda r: (knows_captions(movie_source(r), has=True), edit(movie_source(r), lambda d: (d["container"].update(
         format="flv"), d.pop("offList", None))), reprobe(movie_source(r), lambda d: d["format"].update(
             format_name="flv"))), "OK", []),
    ("a source whose picture's caption windows were read, and show captions", True,
     lambda r: knows_captions(movie_source(r), has=True), "OK", []),
    ("a source essence that knows closed captions its picture's windows do not tell", False,
     lambda r: edit(movie_source(r), lambda d: d["essence"].update(closedCaptionsKnown=True)),
     "the essence knows the closed captions exactly when", []),
    ("a picture whose caption windows and scan tell its captions, its essence not knowing them", False,
     lambda r: (knows_none(movie_source(r)), edit(movie_source(r), lambda d: d["essence"].pop("closedCaptionsKnown"))),
     "the essence knows the closed captions exactly when", []),
    ("a picture whose caption windows alone show none, its essence not knowing its captions", True,
     lambda r: edit(movie_source(r), lambda d: picture(d).update(**picture_read())), "OK", []),
    ("a picture with a window that could not be read, its essence not knowing its captions", True,
     lambda r: edit(movie_source(r), lambda d: picture(d).update(captionWindows=windows(failed=(0.5,)))), "OK", []),
    ("a caption window that decoded nothing and says it shows captions", False,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(
         closedCaptions=True,
         captionWindows=[dict(w, captions=True) if w["at"] == 0.5 else w for w in windows(failed=(0.5,))]),
         d["essence"].update(closedCaptions=True, closedCaptionsKnown=True))),
     "decoded no frame and says it shows captions", []),
    ("a caption window that shows captions its picture does not say", False,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(captionWindows=windows((0.9,))),
                                                d["essence"].update(closedCaptionsKnown=True))),
     "shows closed captions its stream does not say", []),
    ("a rendition whose caption windows show captions it does not say", False,
     lambda r: edit(pkg(kept(r)), lambda d: d["renditions"]["video"][0].update(captionWindows=windows((0.5,)))),
     "carries closed captions exactly when a caption window of it shows them", []),
    ("captions an original shows, its package carrying them in every window, accepted with the deletion", False,
     lambda r: ([knows_captions(p, shows=(0.5, 0.9)) for p in gone_sources(r)],
                carries(gone(r), (0.1, 0.3, 0.5, 0.7, 0.9)), accept(r, "closedCaptions")),
     "'closedCaptions' should not be valid under", []),
    ("captions not known, a window of the original failed and none shows them, accepted with the deletion", False,
     lambda r: ([edit(p, lambda d: (picture(d).update(captionWindows=windows(failed=(0.5,))),
                                    d["essence"].pop("closedCaptionsKnown", None))) for p in gone_sources(r)],
                accept(r, "closedCaptions")), "'closedCaptions' should not be valid under", []),
    ("a reader's failed caption window, captions null", True,
     lambda r: edit(movie_source(r), lambda d: picture(d).update(
         captionWindows=[dict(w, captions=None) if w["at"] == 0.5 else w for w in windows(failed=(0.5,))])),
     "OK", []),
    ("a caption window that decoded frames and says nothing of captions", False,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(
         captionWindows=[dict(w, captions=None) if w["at"] == 0.5 else w for w in windows()]),
         d["essence"].update(closedCaptionsKnown=True))),
     "says nothing of captions: null is a failed window's", []),
    ("captions a copied package's windows lack where the original's show them, accepted with the deletion", False,
     lambda r: ([knows_captions(p, shows=(0.5, 0.9)) for p in gone_sources(r)],
                carries(gone(r), (0.5,), encoder="copy"), accept(r, "closedCaptions")),
     "'closedCaptions' should not be valid under", []),
    ("a picture read in the plan's six windows, the start among them, knowing it has no captions", True,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(**picture_read()),
                                                d["essence"].update(closedCaptionsKnown=True))),
     "OK", []),
    ("a picture read in five windows without the start, knowing it has no captions", False,
     lambda r: edit(movie_source(r), lambda d: (picture(d).update(**dict(picture_read(), captionWindows=windows()[1:])),
                                                d["essence"].update(closedCaptionsKnown=True))),
     "the essence knows the closed captions exactly when", []),
    ("a caption window past the picture's end", False,
     lambda r: edit(movie_source(r), lambda d: picture(d).update(
         captionWindows=[{"at": 1.5, "start": 0.0, "end": 2.0, "frames": 48, "captions": False}])),
     "1.5 is greater than the maximum of 1", []),
    ("a package whose top rendition carries closed captions, and its essence", True,
     lambda r: edit(pkg(kept(r)), lambda d: (d["renditions"]["video"][0].update(closedCaptions=True),
                                                            d["essence"].update(closedCaptions=True))), "OK", []),
    ("a top rendition that carries closed captions its package's essence lacks", False,
     lambda r: edit(pkg(kept(r)), lambda d: d["renditions"]["video"][0].update(closedCaptions=True)),
     "the essence has closed captions exactly when the top video rendition's stream carries them", []),
    ("closed captions on a rendition that are no boolean", False,
     lambda r: edit(pkg(kept(r)), lambda d: d["renditions"]["video"][0].update(closedCaptions="yes")),
     "'yes' is not of type 'boolean'", []),
    ("a package's essence that knows closed captions", False,
     lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d["essence"].update(closedCaptionsKnown=True)),
     "closedCaptionsKnown is a source's", []),
    ("a package with a scan its essence carries", True, lambda r: scanned(primary(episode(r, 2)), "inverse-telecine"),
     "OK", []),
    ("a package's scan done in words no record knows, kept as it is", True,
     lambda r: scanned(primary(episode(r, 2)), "woven"), "OK", []),
    ("a package's scan of a source left as it is, its fields too few to make it over", True,
     lambda r: scanned(primary(episode(r, 2)), "fields-left", found="mixed", filter=None), "OK", []),
    ("a package's scan of a source whose pictures were not examined", True,
     lambda r: scanned(primary(episode(r, 2)), "unexamined", found="unexamined", judgedBy="failed"), "OK", []),
    ("a package's scan with the transcoder's counts, its windows and its read-through", True,
     lambda r: scanned(primary(episode(r, 2)), "deinterlaced-frame", orderSeen=True, idet={
         "frames": 1000, "tff": 980, "bff": 0, "progressive": 0, "undetermined": 20, "repeatedTop": 0,
         "repeatedBottom": 0, "matchedCombed": 560, "matchedDetermined": 1000, "matchedRun": 14, "cadenceBlocks": 0,
         "otherBlocks": 200, "blindBlocks": 0, "windows": {"film": 0, "video": 5, "whole": 0, "unsure": 0, "detail": 0}},
         verified={"ok": True, "complete": True, "why": None, "sampleDone": "deinterlaced-frame",
                   "sampleFound": "fields", "frames": 5000, "seen": 5000, "blindRun": 0}), "OK", []),
    ("a package's scan found in a blank word", False,
     lambda r: scanned(primary(episode(r, 2)), "deinterlaced-frame", found=" "), "does not match", []),
    ("a package's read-through with its leading pictures and its packets", True,
     lambda r: scanned(primary(episode(r, 2)), "progressive", found="progressive", filter=None, verified={
         "ok": True, "complete": True, "why": None, "sampleDone": "progressive", "sampleFound": "progressive",
         "frames": 1000, "packets": 1002, "leading": 2}), "OK", []),
    ("a package's read-through whose leading pictures are below 0", False,
     lambda r: scanned(primary(episode(r, 2)), "progressive", found="progressive", filter=None, verified={
         "ok": True, "complete": True, "why": None, "sampleDone": "progressive", "sampleFound": "progressive",
         "frames": 1000, "packets": 1002, "leading": -1}), "-1 is less than the minimum of 0", []),
    ("a package's read-through whose leading pictures are no whole number", False,
     lambda r: scanned(primary(episode(r, 2)), "progressive", found="progressive", filter=None, verified={
         "ok": True, "complete": True, "why": None, "sampleDone": "progressive", "sampleFound": "progressive",
         "frames": 1000, "packets": 1002, "leading": "2"}), "'2' is not of type 'integer'", []),
    ("a package whose scan is no object", False,
     lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d.update(scan="fields")), "is not of type 'object'", []),
    ("a package's scan with a count the transcoder does not write", False,
     lambda r: scanned(primary(episode(r, 2)), "deinterlaced-frame", idet={"frames": 1000, "cadence": 0.5}),
     "Additional properties", []),
    ("a package's scan that keeps more than the transcoder's words of it", False,
     lambda r: scanned(primary(episode(r, 2)), "progressive", kind="progressive"), "Additional properties", []),
    ("a package's scan found in words no record knows, kept as it is", True,
     lambda r: scanned(primary(episode(r, 2)), "progressive", found="woven"), "OK", []),
    ("a package's scan without the transcoder's words of how", False,
     lambda r: edit(pkg(primary(episode(r, 2))), lambda d: (d.update(scan={"found": "fields", "done": "progressive"}),
                                                            d["essence"].update(scan="progressive"))),
     "is a required property", []),
    ("an essence whose scan is not the package's", False,
     lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d["essence"].update(scan="progressive")),
     "the essence's scan is progressive, but the package's scan says None was done", []),
    ("HDR10 static metadata that is no boolean", False, lambda r: edit(pkg(primary(episode(r, 2))), lambda d: d["renditions"]["video"][0].update(hdr10Metadata="yes")), "'yes' is not of type 'boolean'", []),
    ("a styled original beside its WebVTT copy, and a font the original carried", True, styled, "OK", ["--check-checksums"]),
    ("a styled original and a font the essence says nothing of", True, lambda r: styled(r, essence=False), "OK", ["--check-checksums"]),
    ("a styled original that is not there", False, lambda r: styled(r, files=False, fonts=False),
     "the styled original subs/0.ass of subtitle sub0 is missing", ["--check-media"]),
    ("a font file that is not there", False, lambda r: (styled(r), os.remove(os.path.join(primary(episode(r, 1)), "subs", "fonts", "0.ttf"))),
     "font subs/fonts/0.ttf missing", ["--check-media"]),
    ("a styled original outside subs/", False, lambda r: styled(r, at="hls/0.ass"), "a package keeps it in its subs/", []),
    ("a styled original that is the subtitle's own file", False, lambda r: styled(r, at="subs/1.vtt", files=False, fonts=False),
     "the styled original of subtitle sub0 is subs/1.vtt", []),
    ("a font file outside subs/", False, lambda r: styled(r, font_at="fonts/0.ttf"), "a font file is fonts/0.ttf", []),
    ("a styled original in a format a record does not know", False,
     lambda r: (styled(r), edit(pkg(primary(episode(r, 1))), lambda d: d["subtitles"][0]["styled"].update(format="ssa"))),
     "'ass' was expected", []),
    ("a styled original that says how many lines it has and how many show nothing", True,
     lambda r: (styled(r), edit(pkg(primary(episode(r, 1))), lambda d: d["subtitles"][0]["styled"].update(cues=1, emptyCues=0))), "OK", []),
    ("a styled original whose empty lines are a text", False,
     lambda r: (styled(r), edit(pkg(primary(episode(r, 1))), lambda d: d["subtitles"][0]["styled"].update(cues=1, emptyCues="0"))),
     "'0' is not of type 'integer'", []),
    ("a font file of a format a record does not know", False,
     lambda r: (styled(r), edit(pkg(primary(episode(r, 1))), lambda d: d["fonts"][0].update(format="pfb"))),
     "is not one of", []),
    ("an empty list of fonts", False, lambda r: (styled(r), edit(pkg(primary(episode(r, 1))), lambda d: d.update(fonts=[]))),
     "should be non-empty", []),
    ("styled subtitles in an essence whose package keeps no styled original", False,
     lambda r: edit(pkg(primary(episode(r, 1))), lambda d: d["essence"].update(styledSubtitles=True)),
     "the essence has styled subtitles, but no subtitle keeps its styled original", []),
    ("fonts in an essence whose package lists no font file", False,
     lambda r: edit(pkg(primary(episode(r, 1))), lambda d: d["essence"].update(fonts=True)),
     "the essence has fonts, but the package lists no font file", []),
    # per stream: the essence has them when the package carries them for every stream of its source that has them
    ("every styled stream and every font of the source carried", True,
     lambda r: (styled_source(r, styled=(3, 4), fonts=2), carried(r, styled=(3, 4), fonts=(6, 7))), "OK", []),
    ("a styled stream of the source whose package keeps no styled original of it", False,
     lambda r: (styled_source(r, styled=(3, 4)), carried(r, styled=(3,))),
     "the essence has styled subtitles, but the styled subtitle stream(s) 4 of the source keep no styled original", []),
    ("a font of the source the package carries no file of", False,
     lambda r: (styled_source(r, fonts=2), carried(r, fonts=(7,))),
     "the essence has fonts, but the font attachment(s) 6 of the source are no font file of the package", []),
    ("a styled original its package's checksums do not list", False, lambda r: styled(r, files=False, fonts=False),
     "the styled original of subtitle sub0 is subs/0.ass, which is no file of the package", []),
    ("a font file its package's checksums do not list", False,
     lambda r: (styled(r), os.remove(os.path.join(primary(episode(r, 1)), "subs", "fonts", "0.ttf")),
                rechecksum(primary(episode(r, 1)))),
     "a font file is subs/fonts/0.ttf, which is no file of the package", []),
    ("an attachment that is a font by its OpenType MIME type alone", True,
     lambda r: attachment(r, mimetype="application/vnd.ms-opentype", role="font"), "OK", []),
    ("an attachment that is a font by its first bytes alone, saying so", True,
     lambda r: attachment(r, filename="data.bin", mimetype="application/octet-stream", role="font", signature="otf"),
     "OK", []),
    ("an attachment that is a font by nothing it says", False,
     lambda r: attachment(r, filename="data.bin", mimetype="application/octet-stream", role="font"),
     "is a font by neither its MIME type nor its name, and says no signature its bytes are", []),
    ("a font's signature on an attachment that is no font", False,
     lambda r: attachment(r, filename="cover.jpg", mimetype="image/jpeg", role="cover", signature="ttf"),
     "says a font's signature, ttf, but its role is cover", []),
    ("a signature that is no font's", False,
     lambda r: attachment(r, filename="data.bin", role="font", signature="exe"), "source.json: $.streams[3]", []),
    ("a font by its MIME type that a record from before record logic 10 calls other is a note", True,
     lambda r: attachment(r, filename="Example Display", mimetype="application/vnd.ms-opentype", role="other"),
     "is a font by its MIME type or its name, but its record calls it other: the deletion gate counts no font there",
     []),

    # ---- the marks the version keeps
    ("chapters out of order", False, lambda r: edit(ver(gone(r)), lambda d: d["chapters"].reverse()), "chapters are not in timeline order", []),
    ("a chapter source without chapters", False, lambda r: edit(ver(kept(r)), lambda d: d.update(chaptersFrom="human")), "chaptersFrom must be set exactly when", []),
    ("the original's chapter marks not kept", False, lambda r: edit(ver(gone(r)), lambda d: d.update(chapters=[], chaptersFrom=None)), "the version keeps none", []),
    ("a detected range ending before it starts", False, lambda r: edit(ver(gone(r)), lambda d: d["segments"][0].update(endMs=0)), "ends before it starts", []),

    # ---- checksums cover the package and nothing else
    ("a checksums file edited", False, lambda r: open(os.path.join(kept(r), "checksums.sha256"), "a").write("0" * 64 + "  hls/extra\n"), "does not match its recorded sha256", []),
    ("a package file not in the checksums", False, lambda r: open(os.path.join(kept(r), "hls", "v0", "seg-0001.m4s"), "wb").write(b"x"), "hls/v0/seg-0001.m4s is not in checksums.sha256", ["--check-media"]),
    ("a checksums entry that is not a package file", False, lambda r: (os.remove(os.path.join(kept(r), "trickplay", "sprite-0000.jpg")), edit(pkg(kept(r)), lambda d: None)), "which is not a file of this package", ["--check-media"]),
    ("a package file changed after checksumming", False, lambda r: open(os.path.join(version_of(episode(r, 1), True), "subs", "1.vtt"), "ab").write(b"x"), "does not match its checksum", ["--check-checksums"]),

    # ---- the bytes the package names
    ("a rendition folder missing", False, lambda r: shutil.rmtree(os.path.join(gone(r), "hls", "v1")), "rendition dir hls/v1 missing", ["--check-media"]),
    ("a subtitle missing", False, lambda r: os.remove(os.path.join(version_of(episode(r, 1), True), "subs", "1.vtt")), "subtitle subs/1.vtt missing", ["--check-media"]),
    ("a trickplay sprite sheet missing", False, lambda r: os.remove(os.path.join(version_of(episode(r, 1), True), "trickplay", "sprite-0002.jpg")), "sprite sheet sprite-0002.jpg named by the VTT is missing", ["--check-media"]),
    ("trickplay that stops early", False, lambda r: open(os.path.join(gone(r), "trickplay", "thumbnails.vtt"), "w").write("WEBVTT\n\n00:00:00.000 --> 00:00:10.000\nsprite-0000.jpg#xywh=0,0,320,180\n"), "trickplay covers 1 of 73 thumbnails", ["--check-media"]),
    # ---- a library adopted beside the one before it: checksums pending, originals shared
    ("a package adopted with its checksums pending", True, lambda r: pending(kept(r)), "1 package(s) with their checksums pending", ["--check-checksums"]),
    ("a pending package once every one is said to be filled", False, lambda r: pending(kept(r)), "checksums are pending: no file of this package was ever hashed", ["--no-pending"]),
    ("a checksums file beside a record that says its checksums are pending", False, lambda r: (pending(kept(r)), open(sums(kept(r)), "w").write("")), "while the record says its checksums are pending", []),
    ("a pending package that holds another file than its record counted", False, lambda r: (pending(kept(r)), open(os.path.join(kept(r), "hls", "v0", "seg-0001.m4s"), "wb").write(b"x")), "the record counted", ["--check-media"]),
    ("a pending package whose file is of another size", False, lambda r: (pending(version_of(episode(r, 1), True)), open(os.path.join(version_of(episode(r, 1), True), "subs", "1.vtt"), "ab").write(b"x")), "bytes, the record counted", ["--check-media"]),
    ("an extra whose checksums are pending", False, pending_extra, "checksums are never pending", []),
    # ---- a subtitle attached to a version after its package completed: no file of the package
    ("a subtitle attached after the package completed, outside the checksums", True, lambda r: attach(gone(r)), "'attached': 1", ["--check-checksums"]),
    ("attached subtitles forced, SDH, of a script and of a region, beside the package's own", True, lambda r: (attach(version_of(episode(r, 1), True), language="zh-hans", forced=True), attach(version_of(episode(r, 1), True), "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n[Music]\n", "pt-br", sdh=True), attach(version_of(episode(r, 1), True), "WEBVTT\n\n00:00:03.000 --> 00:00:04.000\nHello\n", "en", True, True)), "'attached': 3", ["--check-checksums"]),
    ("an attached subtitle beside a package whose checksums are pending", True, lambda r: (pending(kept(r)), attach(kept(r))), "1 package(s) with their checksums pending", ["--check-checksums"]),
    ("an attached subtitle whose bytes are not the ones its name says", False, lambda r: attached_changed(gone(r)), "an attached subtitle whose bytes hash to", ["--check-checksums"]),
    ("an attached subtitle whose bytes are not its name's, beside a pending package", False, lambda r: (pending(kept(r)), attached_changed(kept(r))), "an attached subtitle whose bytes hash to", ["--check-checksums"]),
    ("an attached subtitle whose bytes are not its name's, nothing hashed", True, lambda r: attached_changed(gone(r)), "'attached': 1", ["--check-media"]),
    ("an attached subtitle its checksums list, as a fill hashed it in", True, lambda r: (attach(gone(r)), rechecksum(gone(r))), "'attached': 0", ["--check-checksums"]),
    ("a file in subs/ named as no attached subtitle is", False, lambda r: stray(gone(r), "subs/attached-abc.de.vtt"), "subs/attached-abc.de.vtt is not in checksums.sha256", ["--check-media"]),
    ("an attached subtitle's name with its language in capitals", False, lambda r: attach(gone(r), language="DE"), ".DE.vtt is not in checksums.sha256", ["--check-media"]),
    ("an attached subtitle's name deeper in subs/", False, lambda r: attach(gone(r), where="subs/more"), "is not in checksums.sha256", ["--check-media"]),
    ("an attached subtitle's name in another folder of the package", False, lambda r: attach(gone(r), where="hls"), "package file hls/attached-", ["--check-media"]),
    ("a file in subs/ named as no attached subtitle is, beside a pending package", False, lambda r: (pending(kept(r)), stray(kept(r), "subs/attached-abc.de.vtt")), "the record counted", ["--check-media"]),
    ("an attached subtitle's name in an extra's package", False, lambda r: attach(trailer(r)), "an extra's checksums cover extra.json and every file beside it", []),
    # ---- a subtitle attached to a version taken in before anything packaged it: no package, nothing unfinished
    ("subtitles attached to a version taken in, counted and held to their names, and no package that never finished", True, taken_in_attached, "'attached': 2", ["--check-checksums"], "a package that never finished"),
    ("subtitles attached to a version taken in, nothing hashed", True, lambda r: taken_in_attached(r, changed=True), "'attached': 2", ["--check-media"], "a package that never finished"),
    ("subtitles attached to a version taken in, the bytes not read", True, taken_in_attached, "OK", [], "a package that never finished"),
    ("an attached subtitle of a version taken in whose bytes are not the ones its name says", False, lambda r: taken_in_attached(r, changed=True), "an attached subtitle whose bytes hash to", ["--check-checksums"]),
    ("a file of a package beside the subtitles attached to a version taken in is a package that never finished", True, lambda r: taken_in_attached(r, beside="subs/0.vtt"), "a package that never finished", []),
    ("a file in subs/ named as no attached subtitle is, beside those of a version taken in", True, lambda r: taken_in_attached(r, beside="subs/attached-abc.de.vtt"), "a package that never finished", ["--check-checksums"]),
    ("an attached subtitle's name deeper in the subs/ of a version taken in", True, lambda r: taken_in_attached(r, beside=f"subs/more/attached-{hashlib.sha256(SUBTITLE_TEXT.encode()).hexdigest()}.de.vtt"), "a package that never finished", []),
    ("a subs/ beside a version taken in that holds nothing is a package that never finished", True, lambda r: (taken_in(r), os.makedirs(os.path.join(version_of(episode(r, 1), True), "subs"))), "a package that never finished", []),
    ("an original the library before still names, with --shared-originals", True, lambda r: os.link(os.path.join(kept(r), originals(kept(r))[0]), os.path.join(r, "..", "outside-link")), "1 original(s) shared with another path", ["--check-media", "--shared-originals"]),
    ("an original the library before still names", False, lambda r: os.link(os.path.join(kept(r), originals(kept(r))[0]), os.path.join(r, "..", "outside-link")), "hard links shared with another path", ["--check-media"]),
    ("a package file shared with another path, whatever --shared-originals allows", False, lambda r: os.link(os.path.join(kept(r), "hls", "v0", ".keep"), os.path.join(r, "..", "outside-link")), "hard links shared with another path", ["--check-media", "--shared-originals"]),
    ("a hard-linked file", False, lambda r: os.link(os.path.join(kept(r), "hls", "v0", ".keep"), os.path.join(r, "..", "outside-link")), "hard links shared with another path", ["--check-media"]),

    # ---- the original, and the event that says it is gone
    ("one part of a split original missing", False, lambda r: os.remove(os.path.join(kept(r), originals(kept(r))[1])), "no original-deleted event says it was removed", ["--check-media"]),
    ("an original changed", False, lambda r: open(os.path.join(kept(r), originals(kept(r))[0]), "ab").write(b"x"), "its source record says", ["--check-media"]),
    ("an original still there after its deletion", False, lambda r: open(os.path.join(gone(r), originals(gone(r))[0]), "w").write("x"), "but it is still here", ["--check-media"]),
    ("an original that belongs to no source of this version", False, lambda r: edit(ver(kept(r)), lambda d: d.update(originalFiles=["original-9.mkv"])), "is not the file name of any source", []),

    # ---- events
    ("a deletion without what it cost", False, lambda r: edit(deletion(r), lambda d: d.pop("accepted")), "'accepted' is a required property", []),
    ("a note claiming a loss", False, lambda r: note(r, accepted=["surround"]), "must not have accepted", []),
    ("an event naming a version that does not exist", False, lambda r: edit(deletion(r), lambda d: d.update(versionId=NOWHERE)), "names no version folder under versions/", []),
    ("an event naming a package that does not exist", False, lambda r: edit(deletion(r), lambda d: d.update(packageId=NOWHERE)), "names no package of any version", []),
    ("an event naming a source that does not exist", False, lambda r: edit(deletion(r), lambda d: d.update(sourceId=NOWHERE)), "names no source record under sources/", []),
    ("an event folder named for another kind", False, lambda r: rename_event(deletion(r), event_name(r).replace("original-deleted", "note")), "folder name says note but the record's kind", []),
    ("an event folder named for another moment", False, lambda r: rename_event(deletion(r), event_name(r).replace("20260920T081500Z", "20261231T235959Z")), "the record happened at", []),
    ("an event folder that is not a record name", False, lambda r: rename_event(deletion(r), "deleted"), "not an events/", []),
    ("an event folder without its eventId", False, lambda r: rename_event(deletion(r), "20260920T081500Z-original-deleted"), "not an events/", []),
    ("an event folder naming another eventId", False, lambda r: rename_event(deletion(r), "20260920T081500Z-00000000-original-deleted"), "which does not start the eventId", []),
    ("a deletion of an original a version never kept, that does not say whose it was", False, lambda r: deleted_outside(r, source=None),
     "keeps no original in its folder, so an original-deleted event for it records one deleted outside the record, and names its source", []),
    ("an original deleted outside the record once its package was recorded", True, deleted_outside, "OK", ["--check-checksums"]),
    ("an original deleted outside the record, accepting more than the gate", False, lambda r: deleted_outside(r, accepted=["dolbyVision"]),
     "which the records do not say the package failed to carry", []),
    ("an original deleted outside the record, of a source the version was not made from", False, lambda r: deleted_outside(r, source=NOWHERE),
     "names no source record under sources/", []),

    # ---- the metadata projection and its images
    ("metadata of another item", False, lambda r: edit(meta(movie(r)), lambda d: d.update(itemId=NOWHERE)), "itemId differs from item.json", []),
    ("metadata of another type", False, lambda r: edit(meta(movie(r)), lambda d: d.update(type="episode")), "type differs from item.json", []),
    ("an image missing", False, lambda r: os.remove(os.path.join(movie(r), "metadata", json.load(open(meta(movie(r))))["images"][0]["file"])), "does not exist", []),
    ("an image whose hash is wrong", False, lambda r: open(os.path.join(movie(r), "metadata", json.load(open(meta(movie(r))))["images"][0]["file"]), "ab").write(b"x"), "sha256 does not match", []),
    ("an image not named by its hash", False, rename_image, "file name is not the hash of its own content", []),
    ("an image of another type", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(contentType="image/png")), "recorded as image/png", []),
    ("an image of other dimensions", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(width=3840)), "width is 1", []),
    ("an image of another size", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(sizeBytes=99)), "!= recorded 99", []),
    ("an image sized in v1's words", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(bytes=d["images"][0].pop("sizeBytes"))), "'bytes' was unexpected", []),
    ("one kind listing an image twice", False, lambda r: edit(meta(movie(r)), lambda d: d["images"].append(dict(d["images"][0]))), "listed twice in metadata.json as a poster", []),
    ("a backdrop that is the poster: two kinds sharing one file", True, lambda r: as_poster(r, "backdrop"), "OK", ["--check-media"]),
    ("three kinds sharing one file", True, lambda r: as_poster(r, "backdrop", "logo"), "OK", ["--check-media"]),
    ("a file shared by two kinds, primary for each", True, lambda r: as_poster(r, "backdrop", primary=True), "OK", ["--check-media"]),
    ("a kind of a shared file recording another size", False, lambda r: as_poster(r, "backdrop", sizeBytes=1), "!= recorded 1", ["--check-media"]),
    ("a kind of a shared file that names no file there", False, lambda r: edit(meta(movie(r)), lambda d: d["images"].append(
        dict(d["images"][0], kind="thumb", file="0" * 64 + ".jpg", sha256="sha256:" + "0" * 64))), "listed in metadata.json but does not exist", []),
    ("a series' poster that is its season's: one file for the series itself and for the season", True, season_as_series, "OK", ["--check-media"]),
    ("one file twice as a season's poster", False, lambda r: edit(meta(series(r)), lambda d: d["images"].append(
        dict(next(i for i in d["images"] if i.get("season") == 1), primary=False))), "listed twice in metadata.json as a poster of season 1", []),
    ("an unlisted file in metadata/", False, lambda r: open(os.path.join(movie(r), "metadata", "extra.jpg"), "wb").write(b"x"), "not listed in metadata.json", []),
    ("a season image on a movie", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(season=1)), "season-specific image on a non-series item", []),
    ("a season image of a season nothing describes", False, lambda r: edit(meta(series(r)), lambda d: d["images"][1].update(season=3)), "which metadata.json does not describe", []),

    # ---- the reference ids an item has now, beside the ones item.json was created with
    ("a projection naming the reference ids the item has now", True, lambda r: edit(meta(movie(r)), lambda d: d.update(externalIds={"tmdbMovie": "133702", "imdb": "tt2285752"})), "OK", []),
    ("a projection naming a reference id the format does not know", False, lambda r: edit(meta(movie(r)), lambda d: d.update(externalIds={"tmdb": "1"})), "'tmdb' was unexpected", []),
    ("a movie's projection naming a series' reference id", False, lambda r: edit(meta(movie(r)), lambda d: d.update(externalIds={"tmdbTv": "1"})), "metadata.json: a movie carries series or episode reference ids", []),
    ("an episode's projection naming a movie's reference id", False, lambda r: edit(meta(episode(r, 1)), lambda d: d.update(externalIds={"tmdbMovie": "1"})), "metadata.json: an episode carries movie reference ids", []),

    # ---- a projection says which state of its database row it reflects, and how fresh its reference data is
    ("a projection's database state that is not a moment", False, lambda r: edit(meta(movie(r)), lambda d: d.update(databaseUpdatedAt="last week")), "$.databaseUpdatedAt", []),
    ("a projection that does not say which state it reflects", True, lambda r: edit(meta(movie(r)), lambda d: d.pop("databaseUpdatedAt")), "OK", []),
    ("a reference source the format does not know", False, lambda r: edit(meta(movie(r)), lambda d: d["sources"].update(tvdb={"fetchedAt": "2026-09-20T11:50:00Z"})), "'tvdb' was unexpected", []),
    ("a source that does not say when it was fetched", False, lambda r: edit(meta(movie(r)), lambda d: d["sources"]["tmdb"].pop("fetchedAt")), "'fetchedAt' is a required property", []),
    ("a source fetched at something that is not a moment", False, lambda r: edit(meta(movie(r)), lambda d: d["sources"]["tmdb"].update(fetchedAt="yesterday")), "$.sources.tmdb.fetchedAt", []),
    ("a source's last change that is not a date", False, lambda r: edit(meta(movie(r)), lambda d: d["sources"]["tmdb"].update(changedAt="16 September")), "$.sources.tmdb.changedAt", []),
    ("a source's freshness the format does not model", False, lambda r: edit(meta(movie(r)), lambda d: d["sources"]["tmdb"].update(etag="abc")), "'etag' was unexpected", []),
    ("a source that never reported a change", True, lambda r: edit(meta(movie(r)), lambda d: d["sources"]["tmdb"].pop("changedAt")), "OK", []),
    ("a projection never taken from a reference source", True, lambda r: edit(meta(movie(r)), lambda d: d.pop("sources")), "OK", []),

    # ---- the image a reader shows for its kind, and where an image's bytes came from
    ("two primary posters", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][1].update(kind="poster", primary=True)), "2 poster images are primary", []),
    ("a primary poster and a primary backdrop", True, lambda r: edit(meta(movie(r)), lambda d: d["images"][1].update(primary=True)), "OK", []),
    ("two primary posters for one season", False, lambda r: edit(meta(series(r)), lambda d: d["images"][0].update(season=1)), "2 poster images for season 1 are primary", []),
    ("two primary posters for the series itself", False, lambda r: edit(meta(series(r)), lambda d: d["images"][1].update(season=None)), "2 poster images for the series itself are primary", []),
    ("a primary poster for the series and another for its season", True, lambda r: edit(meta(series(r)), lambda d: [i.update(primary=True) for i in d["images"]]), "OK", []),
    ("two primary portraits", False, lambda r: edit(pjson(lead(r)), lambda d: [i.update(primary=True) for i in d["images"]]), "2 profile images are primary", []),
    ("a primary that is not a yes or a no", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(primary="yes")), "is not of type 'boolean'", []),
    ("a projection that marks no image primary", True, lambda r: edit(pjson(lead(r)), lambda d: [i.pop("primary", None) for i in d["images"]]), "OK", []),
    ("an image origin that does not name its source", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0]["origin"].pop("source")), "'source' is a required property", []),
    ("an image origin of a source the format does not know", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0]["origin"].update(source="scan")), "'scan' is not one of", []),
    ("an image origin the format does not model", False, lambda r: edit(pjson(lead(r)), lambda d: d["images"][1]["origin"].update(by="someone")), "'by' was unexpected", []),
    ("an image origin fetched at something that is not a moment", False, lambda r: edit(pjson(lead(r)), lambda d: d["images"][1]["origin"].update(fetchedAt="yesterday")), "origin.fetchedAt", []),
    ("an image origin with an empty ref", False, lambda r: edit(pjson(lead(r)), lambda d: d["images"][1]["origin"].update(ref="")), "should be non-empty", []),
    ("an image origin whose ref holds a line break", False, lambda r: edit(pjson(lead(r)), lambda d: d["images"][1]["origin"].update(ref="/a\n.jpg")), "ref contains a line break", []),
    ("an image origin that knows only its source", True, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(origin={"source": "manual"})), "OK", []),
    ("an image origin in the form before 2026-10-02 (f), the source alone", True, lambda r: edit(meta(movie(r)), lambda d: [i.update(origin="legacy-catalog") for i in d["images"]]), "OK", ["--check-media"]),
    ("an image origin in that form naming a source it never had", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(origin="file")), "'file' is not one of", []),

    # ---- a source record of an original gone before the library recorded it
    ("a source record of an original gone before the library recorded it", True, lambda r: (edit(movie_source(r), lambda d: (d["file"].pop("fixity"), d["probe"].update(note="gone before the library was recorded"))), edit(ver(gone(r)), lambda d: d.update(originalFiles=[])), edit(pkg(gone(r)), lambda d: d.update(role="canonical"))), "OK", ["--check-checksums"]),
    ("a source record without the file's fixity that does not say why", False, lambda r: edit(movie_source(r), lambda d: d["file"].pop("fixity")), "$.probe.note: None is not of type 'string'", []),
    ("an original kept beside its package whose record has no fixity", False, lambda r: edit(os.path.join(movie(r), "sources", json.load(open(ver(kept(r))))["sourceIds"][0], "source.json"), lambda d: (d["file"].pop("fixity"), d["probe"].update(note="x"))), "keeps no fixity, though a version lists its original (original-1.mkv)", []),

    # ---- sources
    ("a probe whose hash is wrong", False, lambda r: open(probe(r), "a").write(" "), "probe sha256 does not match", []),
    ("a probe missing", False, lambda r: os.remove(probe(r)), "probe file missing", []),
    ("a source folder without its record", False, lambda r: os.makedirs(os.path.join(movie(r), "sources", "22222222-2222-4222-8222-222222222222")), "a source folder without its source.json record", []),
    ("a stray file in a source folder", False, lambda r: open(os.path.join(os.path.dirname(probe(r)), "notes.txt"), "w").write("x"), "not the record, the probe, a sidecar or the checksums of this source", []),
    ("a source record under another name", False, lambda r: shutil.move(
        os.path.dirname(movie_source(r)), os.path.join(movie(r), "sources", NOWHERE)), "does not match the folder name", []),

    # ---- the series and its episodes
    ("an episode naming another series", False, lambda r: edit(item(episode(r, 1)), lambda d: d.update(seriesId=NOWHERE)), "is not the enclosing series", []),
    ("an episode in a season the series does not list", False, lambda r: edit(item(episode(r, 1)), lambda d: d.update(seasonNumber=4, episodeCode="S04E01")), "which the series' metadata.json does not list", []),
    ("two episodes with one numbering", False, lambda r: edit(item(episode(r, 2)), lambda d: d.update(episodeNumber=1, episodeCode="S01E01")), "is already the numbering of episode", []),
    ("an episodeCode against the numbering", False, lambda r: edit(item(episode(r, 1)), lambda d: d.update(episodeCode="S04E01")), "differs from seasonNumber", []),
    ("an episode carrying another series' reference id", False, lambda r: (edit(item(series(r)), lambda d: d.update(externalIds={"tmdbTv": "1"})), edit(item(episode(r, 1)), lambda d: d.update(externalIds={"tmdbTv": "2"}))), "differs from the series'", []),
    ("a file among the episode folders", False, lambda r: open(os.path.join(series(r), "episodes", "notes.txt"), "w").write("x"), "unexpected file among the episode folders", []),

    # ---- the deletion gate and the event that answers it
    ("a deletion accepting more than was lost", False, lambda r: edit(deletion(r), lambda d: d["accepted"].append("dolbyVision")), "which the records do not say the package failed to carry", []),
    ("a deletion accepting a language the package kept", False, lambda r: edit(deletion(r), lambda d: d["accepted"].append("audioLanguages:en")), "audioLanguages:en", []),
    ("an accepted loss that is not an essence property", False, lambda r: edit(deletion(r), lambda d: d["accepted"].append("audio downmixed 6->2")), "does not match", []),
    ("a deletion naming a source the version was not made from", False, lambda r: edit(deletion(r), lambda d: d.update(sourceId=json.load(open(ver(kept(r))))["sourceIds"][0])), "was not made from", []),

    # ---- a version removed from the item, and a package replaced by another
    ("a removal naming a version that is still counted", False, lambda r: edit(removal(r), lambda d: d.update(kind="note", reason="x")), "folder name says version-removed but the record's kind", []),
    ("a re-package with no successor", False, lambda r: edit(supersede(r), lambda d: d.pop("supersededBy")), "'supersededBy' is a required property", []),
    ("a successor that does not exist", False, lambda r: edit(supersede(r), lambda d: d["supersededBy"].update(packageId=NOWHERE)), "supersededBy.packageId", []),
    ("a package superseded by its own version", False, lambda r: edit(supersede(r), lambda d: d["supersededBy"].update(versionId=d["versionId"])), "supersededBy names the version it supersedes", []),
    ("a note claiming a successor", False, lambda r: note(r, supersededBy={"versionId": NOWHERE, "packageId": NOWHERE}), "must not have supersededBy", []),
    ("the projection pointing at a removed version", False, lambda r: edit(meta(movie(r)), lambda d: d["library"].update(primaryVersionId=json.load(open(removal(r)))["versionId"])), "names a version that was removed", []),
    ("a version superseded, then removed and its folder deleted", True, superseded_removed, "OK", ["--check-checksums"]),
    ("an original deleted, then its version removed and its folder deleted", True, lambda r: remove_version(movie(r), gone(r)), "OK", ["--check-checksums"]),
    ("a removed version named by its package alone", True, lambda r: note(r, packageId=superseded_removed(r)), "OK", []),
    ("a superseded version that keeps its source's original removed, its folder still there", True,
     lambda r: remove_superseded(r, delete_folder=False), "OK", []),
    ("a superseded version that keeps its source's original removed and its folder deleted, no event deleting the "
     "original: a note", True, lambda r: remove_superseded(r, delete_folder=True),
     "whose original no version folder lists and no original-deleted event says was deleted: it is gone outside "
     "the record", []),
    ("every version of an item removed, the second after superseding the first", True, all_removed, "OK", ["--check-checksums"]),
    ("a version removed by another item's event", False, lambda r: remove_version(movie(r), gone(r), events_in=episode(r, 1)),
     "names no version folder under versions/, nor one a version-removed event of this item removed", []),
    ("a removed version's package named by another item", False, lambda r: note_in(episode(r, 1), packageId=superseded_removed(r)),
     "names no package of any version, nor the package of one a version-removed event of this item removed", []),

    # ---- what the database decided about this item's storage
    ("a primary version that does not exist", False, lambda r: edit(meta(movie(r)), lambda d: d["library"].update(primaryVersionId=NOWHERE)), "primaryVersionId", []),
    ("a label on a version that does not exist", False, lambda r: edit(meta(movie(r)), lambda d: d["library"]["versionLabels"].update({NOWHERE: "Extended"})), "library.versionLabels names", []),
    ("an unknown field among the decisions", False, lambda r: edit(meta(movie(r)), lambda d: d["library"].update(extra=1)), "'extra' was unexpected", []),
    ("a match status the format does not know", False, lambda r: edit(meta(movie(r)), lambda d: d["library"]["match"].update(status="maybe")), "'maybe' is not one of", []),
    ("an ordering decision on a movie", False, lambda r: edit(meta(movie(r)), lambda d: d["library"].update(defaultOrdering="aired")), "must not have defaultOrdering", []),
    ("a series listing its episodes' orderings", False, lambda r: edit(meta(series(r)), lambda d: d["library"].update(orderings={})), "'orderings' was unexpected", []),
    ("a place in an ordering on a movie", False, lambda r: edit(meta(movie(r)), lambda d: d["library"].update(numbering={})), "must not have numbering", []),

    # ---- the marks as the database holds them
    ("a movie's marks as the database holds them", True, lambda r: edit(meta(movie(r)), lambda d: d.update(marks={
        "chapters": [{"startMs": 0, "endMs": 300000, "title": None, "ordinal": None},
                     {"startMs": 300000, "endMs": 600000, "title": "Chapter 2", "ordinal": 3}],
        "segments": [{"kind": "credits", "startMs": 580000, "endMs": 600000, "detector": "blackframe", "confidence": 0.7,
                      "label": "black 20.0s"}]})), "OK", []),
    ("an episode the database holds no marks of", True, lambda r: edit(meta(episode(r, 1)), lambda d: d.update(
        marks={"chapters": [], "segments": []})), "OK", []),
    ("marks on a series", False, lambda r: edit(meta(series(r)), lambda d: d.update(marks={"chapters": [], "segments": []})),
     "must not have marks", []),
    ("a range of a kind the format does not know", False, lambda r: edit(meta(movie(r)), lambda d: d.update(marks={
        "chapters": [], "segments": [{"kind": "chaptersdb", "startMs": 0, "endMs": 1, "detector": None, "confidence": None,
                                      "label": None}]})), "'chaptersdb' is not one of", []),
    ("a chapter without the ordinal the database gives it", False, lambda r: edit(meta(movie(r)), lambda d: d.update(marks={
        "chapters": [{"startMs": 0, "endMs": 1, "title": "One"}], "segments": []})), "'ordinal' is a required property", []),

    # ---- where the episodes sit in each ordering
    ("a numbering against the item's own aired numbers", False, lambda r: edit(meta(episode(r, 1)), lambda d: d["library"]["numbering"]["aired"].update(episode=5)), "but item.json was created with", []),
    ("a numbering in an ordering the format does not know", False, lambda r: edit(meta(episode(r, 1)), lambda d: d["library"]["numbering"].update(broadcast={"season": 1, "episode": 1, "episodeEnd": None})), "$.library.numbering: 'broadcast' is not one of", []),
    ("two episodes in one place in one ordering", False, lambda r: edit(meta(episode(r, 2)), lambda d: d["library"]["numbering"]["dvd"].update(episode=2)), "puts this episode where", []),

    # ---- how the file itself was numbered, and where the item came from
    ("a naming scheme the format does not know", False, lambda r: edit(episode_source(r, 2), lambda d: d["naming"].update(scheme="broadcast")), "'broadcast' is not one of", []),
    ("a naming field the format does not model", False, lambda r: edit(episode_source(r, 2), lambda d: d["naming"].update(title="Crosswind")), "'title' was unexpected", []),
    ("provenance the format does not model", False, lambda r: edit(item(movie(r)), lambda d: d["provenance"].update(legacyPath="/old/library")), "'legacyPath' was unexpected", []),
    ("a legacy id that is not an id", False, lambda r: edit(item(movie(r)), lambda d: d["provenance"].update(legacyItemId="movie-12")), "does not match", []),

    # ---- every write-once folder proves its records: the item's identity
    ("an item record changed after it was written", False, lambda r: edit_raw(item(movie(r)), lambda d: d.update(title="Another Title")), "does not match the checksum checksums.sha256 recorded for it", []),
    ("an item folder without its checksums", False, lambda r: os.remove(sums(movie(r))), "missing: item.json is covered by a checksums file", []),
    ("a series folder without its checksums", False, lambda r: os.remove(sums(series(r))), "missing: item.json is covered by a checksums file", []),
    ("an episode folder without its checksums", False, lambda r: os.remove(sums(episode(r, 1))), "missing: item.json is covered by a checksums file", []),
    ("an item's checksums listing more than item.json", False, lambda r: write_sums(movie(r), ["item.json", "metadata.json"]), "lists metadata.json, which is not item.json", []),
    ("an item's checksums listing nothing", False, lambda r: open(sums(movie(r)), "w").write(""), "does not list item.json", []),
    ("an item's checksums that are not a sha256sum file", False, lambda r: open(sums(movie(r)), "a").write("item.json is fine\n"), "not a sha256sum line", []),

    # ---- a source: its record, probe and sidecars, one folder
    ("a source record changed after it was written", False, lambda r: edit_raw(movie_source(r), lambda d: d.update(takenBy="someone else")), "does not match the checksum checksums.sha256 recorded for it", []),
    ("a probe changed after it was written", False, lambda r: (edit_raw(probe(r), lambda d: d.update(note="x")), edit(movie_source(r), lambda d: d["probe"].update(sha256="sha256:" + digest(probe(r)))), write_sums(os.path.dirname(probe(r)), ["source.json"]), open(sums(os.path.dirname(probe(r))), "a").write(f"{'0' * 64}  ffprobe.json\n")), "ffprobe.json: does not match the checksum", []),
    ("a source's checksums without its probe", False, lambda r: write_sums(os.path.dirname(movie_source(r)), ["source.json"]), "does not list ffprobe.json", []),
    ("a source folder without its checksums", False, lambda r: os.remove(sums(os.path.dirname(movie_source(r)))), "missing: source.json, its probe or one of its sidecars is covered", []),
    ("a source in the layout before each source was a folder", False, old_source, "a source record in the layout before 2026-10-02 (b)", []),

    # ---- an event: one folder per fact
    ("an event changed after it was written", False, lambda r: edit_raw(deletion(r), lambda d: d.update(reason="changed afterwards")), "does not match the checksum checksums.sha256 recorded for it", []),
    ("an event folder without its checksums", False, lambda r: os.remove(sums(os.path.dirname(deletion(r)))), "missing: event.json is covered by a checksums file", []),
    ("a stray file in an event folder", False, lambda r: open(os.path.join(os.path.dirname(deletion(r)), "notes.txt"), "w").write("x"), "not event.json or the checksums written with it", []),
    ("an event in the layout before each event was a folder", False, old_event, "an event record in the layout before 2026-10-02 (b)", []),

    # ---- a version: .complete -> package.json -> checksums.sha256 -> version.json and the package
    ("a version record changed after its package completed", False, lambda r: edit_raw(ver(kept(r)), lambda d: d.update(runtimeMs=1)), "version.json: does not match the checksum checksums.sha256 recorded for it", []),
    ("a version's checksums that do not list version.json", False, lambda r: relist(kept(r), [n for n in listing(kept(r)) if n != "version.json"]), "does not list version.json", []),
    ("a version's checksums listing the marker above them", False, lambda r: relist(kept(r), listing(kept(r)) + [".complete"]), "lists .complete, which is written after it", []),
    ("a version's checksums listing the package record", False, lambda r: relist(kept(r), listing(kept(r)) + ["package.json"]), "lists package.json, which holds the hash of this file", []),
    ("a package record changed after it completed", False, lambda r: edit_raw(pkg(kept(r)), lambda d: d.update(packagedBy="someone else")), "does not name this package.json", []),
    ("a marker naming another package record", False, lambda r: open(os.path.join(kept(r), ".complete"), "w").write("sha256:" + "0" * 64 + "\n"), "does not name this package.json", []),
    ("a marker that is not a hash", False, lambda r: open(os.path.join(kept(r), ".complete"), "w").write("packager example 2026-09-18\n"), "not sha256:<hex> of package.json", []),
    ("a checksums total that leaves out version.json", False, lambda r: edit(pkg(kept(r)), lambda d: d["checksums"].update(bytes=d["checksums"]["bytes"] - os.path.getsize(ver(kept(r))))), "the record says", ["--check-media"]),
    ("a marker without a trailing line break", True, lambda r: open(os.path.join(kept(r), ".complete"), "w").write("sha256:" + digest(pkg(kept(r)))), "OK", ["--check-checksums"]),

    # ---- people: a category of their own, a projection like metadata.json
    ("a person folder not named by its id", False, lambda r: move_person(r, director(r), "a1" + NOWHERE[2:]), "does not match folder", []),
    ("a person in the wrong shard", False, lambda r: move_person(r, director(r), os.path.basename(director(r)), shard="ff"), "person folder is not in shard", []),
    ("a person folder without its record", False, lambda r: os.remove(pjson(director(r))), "person.json: missing", []),
    ("a person record listing credits", False, lambda r: edit(pjson(director(r)), lambda d: d.update(credits=[])), "'credits' was unexpected", []),
    ("a stray file in a person folder", False, lambda r: open(os.path.join(director(r), "notes.txt"), "w").write("x"), "not person.json and not an image person.json lists", []),
    ("a portrait whose hash is wrong", False, lambda r: open(profile(director(r)), "ab").write(b"x"), "sha256 does not match person.json", []),
    ("a portrait listed but missing", False, lambda r: os.remove(profile(director(r))), "listed in person.json but does not exist", []),
    ("a person image of an item's kind", False, lambda r: edit(pjson(director(r)), lambda d: d["images"][0].update(kind="poster")), "'poster' is not one of ['profile']", []),
    ("an item image of a person's kind", False, lambda r: edit(meta(movie(r)), lambda d: d["images"][0].update(kind="profile")), "'profile' is not one of", []),
    ("a person image belonging to a season", False, lambda r: edit(pjson(director(r)), lambda d: d["images"][0].update(season=1)), "must not have season here", []),
    ("a death before the birth", False, lambda r: edit(pjson(lead(r)), lambda d: d.update(deathDate="1984-12-31")), "is before birthDate", []),
    ("a biography in something that is not a language", False, lambda r: edit(pjson(lead(r)), lambda d: d["biography"].update(English="x")), "$.biography", []),
    ("a title id as a person's imdb id", False, lambda r: edit(pjson(lead(r)), lambda d: d["externalIds"].update(imdb="tt2285752")), "does not match", []),
    ("a person name that is empty", False, lambda r: edit(pjson(lead(r)), lambda d: d.update(name="")), "$.name", []),
    ("a department that is not a name", False, lambda r: edit(pjson(lead(r)), lambda d: d.update(knownForDepartment=["Acting"])), "$.knownForDepartment", []),
    ("a person known for nothing the reference database says", True, lambda r: edit(pjson(lead(r)), lambda d: d.update(knownForDepartment=None)), "OK", []),
    ("a person's database state that is not a moment", False, lambda r: edit(pjson(lead(r)), lambda d: d.update(databaseUpdatedAt="2026-09-20")), "$.databaseUpdatedAt", []),
    ("a person's reference source the format does not know", False, lambda r: edit(pjson(lead(r)), lambda d: d["sources"].update(imdb={"fetchedAt": "2026-09-20T11:50:00Z"})), "'imdb' was unexpected", []),
    ("a person's source fetched at something that is not a moment", False, lambda r: edit(pjson(lead(r)), lambda d: d["sources"]["tmdb"].update(fetchedAt="2026-09-20 11:50")), "$.sources.tmdb.fetchedAt", []),
    ("a credit to a person with no record is a note", True, lambda r: shutil.rmtree(director(r)), "who has no people/", []),
    ("a person nothing is known about but a name", True, bare_person, "OK", ["--check-media"]),
    ("a death known only to the year of the birth", True, lambda r: edit(pjson(lead(r)), lambda d: d.update(deathDate="1985")), "OK", []),

    # ---- a credit: one person in one role, a token of an open vocabulary, and the source's own words for the job
    ("a creator credited in the source's own words", True, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "creator").update(job="Creator")), "OK", []),
    ("a writer's jobs joined into one credit", True, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "writer").update(job="Screenplay, Story, Teleplay")), "OK", []),
    ("a role the well-known ones do not name", True, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "creator").update(role="production-designer", job="Production Design")), "OK", []),
    ("a series credit counting no episodes", True, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "writer").update(episodeCount=0)), "OK", []),
    ("a credit from before credits had a job or an episode count", True, lambda r: edit(meta(series(r)), lambda d: [[c.pop(k) for k in ("job", "episodeCount")] for c in d["credits"]]), "OK", []),
    ("a role in the source's words rather than a token", False, lambda r: edit(meta(movie(r)), lambda d: d["credits"][0].update(role="Director")), "$.credits[0].role: 'Director' does not match", []),
    ("a role written as words", False, lambda r: edit(meta(movie(r)), lambda d: d["credits"][0].update(role="production designer")), "$.credits[0].role: 'production designer' does not match", []),
    ("a role longer than the forty characters the catalog keeps", False, lambda r: edit(meta(movie(r)), lambda d: d["credits"][0].update(role="supervising-art-director-and-production-designer")), "$.credits[0].role: 'supervising-art-director-and-production-designer' does not match", []),
    ("a credit naming no role", False, lambda r: edit(meta(movie(r)), lambda d: d["credits"][0].update(role="")), "$.credits[0].role: '' does not match", []),
    ("several jobs listed rather than joined", False, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "writer").update(job=["Story", "Teleplay"])), "is not of type 'string', 'null'", []),
    ("a negative episode count", False, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "actor").update(episodeCount=-1)), "$.credits[0].episodeCount: -1 is less than the minimum of 0", []),
    ("an episode count that is not a whole number", False, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "actor").update(episodeCount=2.5)), "$.credits[0].episodeCount: 2.5 is not of type 'integer', 'null'", []),
    ("a billing order that is not a whole number", False, lambda r: edit(meta(series(r)), lambda d: credit_as(d, "actor").update(order=1.5)), "$.credits[0].order: 1.5 is not of type 'integer', 'null'", []),

    # ---- garbage a writer left: a note for the sweep, not a broken record
    ("an image a later projection dropped is a note", True, lambda r: dropped_image(os.path.join(movie(r), "metadata")), "metadata.json no longer lists; library-v2-sweep.py", []),
    ("a portrait a later projection dropped is a note", True, lambda r: dropped_image(lead(r)), "person.json no longer lists; library-v2-sweep.py", ["--check-media"]),
    ("a file beside a projection that claims a hash it does not have", False, lambda r: open(os.path.join(movie(r), "metadata", "a" * 64 + ".jpg"), "wb").write(b"\xff\xd8 other bytes"), "not named by the hash of its own content", []),
    ("a package that never finished is a note", True, unfinished_package, "a package that never finished", []),
    ("a quarantine an interrupted sweep left, from before the work tree", False, lambda r: os.makedirs(os.path.join(r, "_swept", "20261002T120000Z")), "the quarantine of a library-v2-sweep.py --apply from before 2026-10-06 that did not finish", []),

    # ---- bonus material: inside its movie or series, never an item of its own and never an episode's
    ("an extra of a kind the format does not know", False, lambda r: edit(xjson(featurette(r)), lambda d: d.update(kind="bonus")), "'bonus' is not one of", []),
    ("an extra without a title", False, lambda r: edit(xjson(bts(r)), lambda d: d.pop("title")), "'title' is a required property", []),
    ("an extra record carrying updatedAt", False, lambda r: edit(xjson(bts(r)), lambda d: d.update(updatedAt="2026-09-20T12:00:00Z")), "'updatedAt' was unexpected", []),
    ("what the probe found, without the probe", False, lambda r: edit(xjson(bts(r)), lambda d: d.pop("probe")), "'probe' is a dependency of", []),
    ("a probe without what it found", False, lambda r: edit(xjson(bts(r)), lambda d: d.pop("essence")), "'essence' is a dependency of 'probe'", []),
    ("an extra's title in something that is not a language", False, lambda r: edit(xjson(featurette(r)), lambda d: d["localizedTitles"].update(Dutch="x")), "$.localizedTitles", []),
    ("an original named like a record of its folder", False, lambda r: edit(xjson(bts(r)), lambda d: d.update(originalFiles=["checksums.sha256"])), "should not be valid under", []),

    # ---- where an extra's file came from: a link it was downloaded from
    ("an extra's origin of a kind the format does not know", False, lambda r: edit(xjson(trailer(r)), lambda d: d["origin"].update(kind="scan")), "'scan' is not one of", []),
    ("an origin that does not say what kind it is", False, lambda r: edit(xjson(trailer(r)), lambda d: d["origin"].pop("kind")), "'kind' is a required property", []),
    ("an origin the format does not model", False, lambda r: edit(xjson(trailer(r)), lambda d: d["origin"].update(seenBy="someone")), "'seenBy' was unexpected", []),
    ("an origin fetched at something that is not a moment", False, lambda r: edit(xjson(trailer(r)), lambda d: d["origin"].update(fetchedAt="yesterday")), "$.origin.fetchedAt", []),
    ("an origin that knows only its kind", True, lambda r: edit(xjson(trailer(r)), lambda d: d.update(origin={"kind": "link"})), "OK", ["--check-checksums"]),

    # ---- an extra describes each original as a source record describes its file: size and fixity
    ("an extra without its originals' fixity", False, lambda r: edit(xjson(bts(r)), lambda d: d.pop("originals")), "'originals' is a required property", []),
    ("an original described without its fixity", False, lambda r: edit(xjson(bts(r)), lambda d: d["originals"][0].pop("fixity")), "'fixity' is a required property", []),
    ("originals describing another file than originalFiles names", False, lambda r: edit(xjson(bts(r)), lambda d: d["originals"][0].update(name="original-9.mkv")), "originals describes other files than originalFiles names", []),
    ("an extra's original of another size than recorded", False, lambda r: edit(xjson(bts(r)), lambda d: d["originals"][0].update(sizeBytes=d["originals"][0]["sizeBytes"] + 1)), "bytes, extra.json says", ["--check-media"]),
    ("an extra's original that does not match its recorded qh1", False, lambda r: edit(xjson(bts(r)), lambda d: d["originals"][0]["fixity"].update(qh1="sha256:" + "0" * 64)), "does not match the qh1 fixity extra.json records", ["--check-media"]),
    ("an extra's original that does not match its recorded sha256", False, lambda r: edit(xjson(featurette(r)), lambda d: d["originals"][0]["fixity"].update(sha256="sha256:" + "0" * 64)), "does not match the sha256 extra.json records", ["--check-checksums"]),
    ("an original whose sha256 nobody computed", True, lambda r: edit(xjson(featurette(r)), lambda d: [d["originals"][0]["fixity"].pop(k) for k in ("sha256", "sha256At")]), "OK", ["--check-checksums"]),
    ("extras in an episode", False, lambda r: os.makedirs(os.path.join(episode(r, 1), "extras")), "an episode has no extras", []),
    ("an extra that is a file", False, lambda r: open(os.path.join(series(r), "extras", "loose.json"), "w").write("{}"), "every extra is a folder under extras/", []),
    ("an extra folder not named by its id", False, lambda r: shutil.move(bts(r), os.path.join(series(r), "extras", "behind-the-scenes")), "an extra folder is named by its extraId", []),
    ("an extra stored under another extra's id", False, lambda r: edit(xjson(bts(r)), lambda d: d.update(extraId=NOWHERE)), "does not match folder", []),
    ("an extra folder without its record", False, lambda r: os.remove(xjson(bts(r))), "an extra folder without its extra.json record", []),
    ("a stray entry in an extra folder", False, lambda r: open(os.path.join(bts(r), "notes.txt"), "w").write("x"), "not a record, the package or an original this extra names", []),

    # ---- an extra proves itself: its checksums list extra.json and every file beside it, the originals included
    ("an extra record changed after it was written", False, lambda r: edit_raw(xjson(bts(r)), lambda d: d.update(title="Another Title")), "extra.json: does not match the checksum checksums.sha256 recorded for it", []),
    ("an extra's checksums leaving out its original", False, lambda r: write_sums(bts(r), ["extra.json"]), "does not list original.mkv", []),
    ("an extra's original missing", False, lambda r: os.remove(x_original(bts(r))), "an original extra.json names is not here", []),
    ("an extra's original changed after it was written", False, lambda r: open(x_original(featurette(r)), "ab").write(b"x"), "original.mkv: does not match its checksum", ["--check-checksums"]),
    ("a package file of an extra its checksums do not list", False, lambda r: open(os.path.join(featurette(r), "hls", "v0", "seg-0001.m4s"), "wb").write(b"x"), "does not list hls/v0/seg-0001.m4s", []),
    ("an extra's checksums listing a file that is not there", False, lambda r: os.remove(os.path.join(featurette(r), "subs", "0.vtt")), "lists subs/0.vtt, which is not a file of this extra", []),
    ("an extra's checksums listing its package record", False, lambda r: relist(featurette(r), listing(featurette(r)) + ["package.json"]), "lists package.json, which holds the hash of this file", []),
    ("an extra's checksums listing the marker above them", False, lambda r: relist(featurette(r), listing(featurette(r)) + [".complete"]), "lists .complete, which is written after it", []),
    ("an extra's package record changed after it completed", False, lambda r: edit_raw(pkg(featurette(r)), lambda d: d.update(packagedBy="someone else")), "does not name this package.json", []),
    ("an extra's marker that is not a hash", False, lambda r: open(os.path.join(featurette(r), ".complete"), "w").write("packager example\n"), "the head of the chain that covers this extra", []),
    ("an extra's package without its marker", False, lambda r: os.remove(os.path.join(featurette(r), ".complete")), "package.json exists exactly when .complete does", []),
    ("an extra's marker without its package", False, lambda r: os.remove(pkg(featurette(r))), "package.json exists exactly when .complete does", []),
    ("an extra with neither an original nor a package", False, nothing_kept, "holds neither an original nor a package", []),
    ("an extra that never finished is a note", True, lambda r: os.remove(sums(bts(r))), "an extra that never finished", []),
    ("an extra whose package never finished is a note", True, unfinished_extra_package, "an extra whose package never finished", []),

    # ---- an extra's package is a version's, and carries no trailers
    ("an extra's package canonical while it keeps its original", False, lambda r: edit(pkg(featurette(r)), lambda d: d.update(role="canonical")), "role must be 'canonical' exactly when the extra keeps no original", []),
    ("an extra's package listing trailers", False, lambda r: edit(pkg(featurette(r)), lambda d: d.update(trailers=[{"id": "t0", "source": "packager", "durationMs": 1000, "manifestPath": "hls/master.m3u8"}])), "an extra's package lists no trailers", []),
    ("an extra's rendition folder missing", False, lambda r: (shutil.rmtree(os.path.join(featurette(r), "hls", "a0")), rechecksum_extra(featurette(r))), "rendition dir hls/a0 missing", ["--check-media"]),
    ("an extra's checksums total that is not its files'", False, lambda r: edit(pkg(featurette(r)), lambda d: d["checksums"].update(bytes=d["checksums"]["bytes"] - 1)), "the record says", ["--check-media"]),

    # ---- a season is a series' to give
    ("a season on a movie's extra", False, lambda r: edit(xjson(featurette(r)), lambda d: d.update(seasonNumber=1)), "only a series' extra belongs to a season", []),
    ("an extra in a season the series does not list", False, lambda r: edit(xjson(bts(r)), lambda d: d.update(seasonNumber=3)), "season 3, which the series' metadata.json does not list", []),

    # ---- how a viewer sees the extras is the projection's
    ("a decision about an extra that does not exist", False, lambda r: x_decision(r, NOWHERE, {"hidden": True}), "library.extras names", []),
    ("a decision about another item's extra", False, lambda r: x_decision(r, os.path.basename(bts(r)), {"order": 2}), "library.extras names", []),
    ("a decision about an extra the format does not model", False, lambda r: x_decision(r, os.path.basename(featurette(r)), {"pinned": True}), "'pinned' was unexpected", []),
    ("a decision about an extra that decides nothing", False, lambda r: x_decision(r, os.path.basename(featurette(r)), {}), "should be non-empty", []),
    ("decisions about extras on an episode", False, lambda r: edit(meta(episode(r, 1)), lambda d: d["library"].update(extras={NOWHERE: {"hidden": True}})), "must not have extras", []),

    # ---- an extra retired by an event: its folder may be gone, and one still there is ignored
    ("an extra-removed event without the extra it removes", False, lambda r: retire(movie(r), None), "'extraId' is a required property", []),
    ("an extraId on an event about an original", False, lambda r: edit(deletion(r), lambda d: d.update(extraId=NOWHERE)), "must not have extraId", []),
    ("an extra-removed event in an episode", False, lambda r: retire(episode(r, 1), NOWHERE), "an episode has no extras, so none can be removed", []),
    ("a removed extra's folder still on storage is ignored, and noted for the sweep", True, resurrect_extra, "the folder of an extra an extra-removed event removed", ["--check-checksums"]),
    ("the projection deciding about a removed extra", False, lambda r: x_decision(r, retired(r), {"hidden": True}), "which is a removed extra", []),
    ("a note about an extra that is not there", False, lambda r: note(r, extraId=NOWHERE), f"extraId {NOWHERE} names no extra folder under extras/", []),
    ("a note about an extra that was removed", False, lambda r: note(r, extraId=retired(r)), "and a removed extra is not one", []),
    ("a note about an extra", True, lambda r: note(r, extraId=os.path.basename(featurette(r))), "OK", []),

    # ---- what an extra may also be
    ("an extra kept only as its package", True, package_only, "OK", ["--check-checksums"]),
    ("an extra kept only as its package, with the original it was made from", True, packaged_from, "OK", ["--check-checksums"]),
    ("what a package was made from, on an extra that keeps its original", False, lambda r: edit(xjson(featurette(r)), lambda d: d.update(packagedFrom=list(d["originals"]))), "and this one keeps its originals: originals describes them", []),
    ("what a package was made from, on an extra with no package", False, lambda r: (nothing_kept(r), edit(xjson(bts(r)), lambda d: d.update(packagedFrom=[{"name": "original.mkv", "sizeBytes": 1, "fixity": {"qh1": "sha256:" + "0" * 64}}]))), "packagedFrom says what the package was made from, but this extra has no package", []),
    ("what a package was made from, without its fixity", False, lambda r: (packaged_from(r), edit(xjson(featurette(r)), lambda d: d["packagedFrom"][0].pop("fixity"))), "'fixity' is a required property", []),
    ("what a package was made from, named with a folder", False, lambda r: (packaged_from(r), edit(xjson(featurette(r)), lambda d: d["packagedFrom"][0].update(name="extras/a.mkv"))), "$.packagedFrom[0].name: 'extras/a.mkv' does not match", []),
    ("an empty list of what a package was made from", False, lambda r: (package_only(r), edit(xjson(featurette(r)), lambda d: d.update(packagedFrom=[]))), "$.packagedFrom: [] should be non-empty", []),
    ("an extra nothing probed", True, lambda r: edit(xjson(featurette(r)), lambda d: [d.pop(k) for k in ("container", "streams", "fidelity", "essence", "probe")]), "OK", ["--check-checksums"]),
    ("a series' extra of no particular season", True, lambda r: edit(xjson(bts(r)), lambda d: d.pop("seasonNumber")), "OK", []),
    ("an item whose database decided nothing about its extras", True, lambda r: edit(meta(movie(r)), lambda d: d["library"].pop("extras")), "OK", []),
    ("operating-system files in extra folders", True, lambda r: [open(os.path.join(x, ".DS_Store"), "w").write("x") for x in
                                                               (os.path.join(movie(r), "extras"), featurette(r), os.path.join(featurette(r), "hls"), bts(r))], "OK", ["--check-checksums"]),

    # ---- the package as the packager writes it now: 5.1 companions, its HLS layout, subtitles made from sidecars
    ("a package with a 5.1 companion and its HLS layout", True, lambda r: (with_surround(kept(r)), hls_layout(kept(r))), "OK", ["--check-checksums"]),
    ("a 5.1 companion whose folder is missing", False, lambda r: (with_surround(kept(r)), shutil.rmtree(os.path.join(kept(r), "hls", "a9")), rechecksum(kept(r))), "rendition dir hls/a9 missing", ["--check-media"]),
    ("a 5.1 companion with the id of a stereo rendition", False, lambda r: with_surround(kept(r), id="a0", dir="hls/a0"), "audio rendition ids are not unique", []),
    ("two default 5.1 companions", False, lambda r: (with_surround(kept(r)), edit(pkg(kept(r)), lambda d: d["renditions"]["audioSurround"].append(dict(d["renditions"]["audioSurround"][0], id="a8")))), "more than one 5.1 companion is default", []),
    ("a 5.1 companion that does not say what it is for", False, lambda r: (with_surround(kept(r)), edit(pkg(kept(r)), lambda d: d["renditions"]["audioSurround"][0].pop("purpose"))), "'purpose' is a required property", []),
    ("a 5.1 companion whose purpose is only assumed commentary", False, lambda r: (with_surround(kept(r)), edit(pkg(kept(r)), lambda d: d["renditions"]["audioSurround"][0].update(purpose="commentary"))), "audio a9 purpose commentary cannot be assumed", []),
    ("a video range HLS does not name", False, lambda r: (hls_layout(kept(r)), edit(pkg(kept(r)), lambda d: d["renditions"]["video"][0].update(videoRange="HDR"))), "'HDR' is not one of ['SDR', 'PQ', 'HLG']", []),
    ("a peak bitrate below nothing", False, lambda r: (hls_layout(kept(r)), edit(pkg(kept(r)), lambda d: d["renditions"]["video"][0].update(peakBitrateBps=-1))), "-1 is less than the minimum of 0", []),
    ("an HLS layout without its master playlist", False, lambda r: (hls_layout(kept(r)), os.remove(os.path.join(kept(r), "hls", "master.m3u8")), rechecksum(kept(r))), "master playlist hls/master.m3u8 missing", ["--check-media"]),
    ("an HLS layout cut into segments of no length", False, lambda r: hls_layout(kept(r), segmentSeconds=0), "0 is less than the minimum of 1", []),
    ("an HLS layout that does not say its subtitle group", False, lambda r: (hls_layout(kept(r)), edit(pkg(kept(r)), lambda d: d["hls"].pop("subtitleGroup"))), "'subtitleGroup' is a required property", []),
    ("an audio group the HLS layout does not name", False, lambda r: (with_surround(kept(r)), hls_layout(kept(r), audioGroups=["audio"])), "a9 is in group audio-surround, which hls.audioGroups does not name", []),
    ("a subtitle group no subtitle is in", False, lambda r: hls_layout(kept(r), subtitleGroup="subs"), "hls.subtitleGroup names subs, but no subtitle has an HLS rendition", []),
    ("a subtitle with its HLS rendition", True, subtitle_hls, "OK", ["--check-checksums"]),
    ("a subtitle's HLS rendition missing", False, lambda r: subtitle_hls(r, made=False), "the HLS rendition hls/s1 of subtitle sub1 is missing", ["--check-media"]),
    ("a subtitle made from a sidecar its source keeps", True, from_sidecar, "OK", ["--check-checksums"]),
    ("a subtitle made from a sidecar its source does not list", False, lambda r: from_sidecar(r, listed=False), "does not list among its sidecars", []),
    ("a subtitle made from a sidecar of a source the version was not made from", False, lambda r: from_sidecar(r, path=f"sources/{NOWHERE}/x.srt"), "which is no sidecar of a source this version was made from", []),
    ("a subtitle made from a sidecar outside the item", False, lambda r: from_sidecar(r, path="../x.srt"), "$.subtitles[3].fromSidecar: '../x.srt' does not match", []),
    ("an extra's subtitle made from a sidecar", False, lambda r: edit(pkg(featurette(r)), lambda d: d["subtitles"][0].update(fromSidecar="sources/x/y.srt")), "but an extra has no source record", []),

    # ---- no record names a file as it arrived, and no file in the record is named so
    ("a version taken in before anything packaged it, its record and its original alone", True, taken_in, "OK", ["--check-checksums"]),
    ("a source naming its original as it arrived", False, lambda r: edit(movie_source(r), lambda d: d["file"].update(name="Example Film (2012).mkv")),
     "file.name 'Example Film (2012).mkv' is a name the original arrived under", []),
    ("a version and its sources naming their originals as they arrived", False, parts_as_they_arrived,
     "originalFiles names 'Example Film - Part 1.mkv', which is not a name the library gives an original", ["--check-media"]),
    ("and its sources naming them so", False, parts_as_they_arrived,
     "file.name 'Example Film - Part 2.mkv' is a name the original arrived under", []),
    ("a source saying where its original came from", False,
     lambda r: edit(movie_source(r), lambda d: d.update(origin={"libraryPath": "Example Film (2012)/Example Film (2012).mkv"})),
     "origin names where the original came from", []),
    ("a source keeping the container's title", False, lambda r: edit(movie_source(r), lambda d: d["container"].update(title="Example.Film.2012")),
     "keeps the container's title tag", []),
    ("a source keeping the container's title among its tags, in any case", False,
     lambda r: edit(movie_source(r), lambda d: d["container"]["tags"].update(TITLE="Example.Film.2012")), "keeps the container's title tag", []),
    ("a copy of a subtitle file under the name it came with", False, lambda r: from_sidecar(r, name="Example Show - S01E01.de.srt"),
     "is not the copy of a subtitle file under the name the library gives it", []),
    ("a copy of a subtitle file naming the file it was copied from", False, lambda r: from_sidecar(r, original_name="Example Show - S01E01.de.srt"),
     "names the file it was copied from (originalName)", []),
    ("a copy of the .nfo that came with an original", False, kept_nfo, "sidecar sources/", []),
    ("a probe naming the path it read", False, lambda r: probe_says(r, lambda d: d["format"].update(filename="/media/Example Film (2012).mkv")),
     "format.filename '/media/Example Film (2012).mkv' is not the name the library gives the original", []),
    ("a probe keeping the title tag", False, lambda r: probe_says(r, lambda d: d["format"].setdefault("tags", {}).update(Title="Example.Film.2012")),
     "keeps the container's title tag (format.tags.title)", []),
    ("an extra keeping its original under the name it arrived with", False, extra_as_it_arrived,
     "originalFiles names 'Example Show - Behind the Scenes.mkv'", ["--check-checksums"]),
    ("what a package was made from, named as it arrived", False,
     lambda r: (packaged_from(r), edit(xjson(featurette(r)), lambda d: d["packagedFrom"][0].update(name="On Location.mkv"))),
     "packagedFrom names 'On Location.mkv'", []),
    ("an extra keeping the container's title", False, lambda r: edit(xjson(featurette(r)), lambda d: d["container"].update(title="On.Location")),
     "keeps the container's title tag", []),

    # ---- one file, several episodes: the holder keeps it, and the episodes it covers name the holder
    ("a file that covers two episodes: the holder keeps it, the other names the holder and plays its version", True,
     third_on_one_file, "OK", ["--check-checksums"]),
    ("a covered episode the database chose no version for", True, lambda r: third_on_one_file(r, primaryVersionId=None), "OK", []),
    ("a covered episode labelling its holder's version", True,
     lambda r: third_on_one_file(r, versionLabels={os.path.basename(primary(episode(r, 2))): "Extended"}), "OK", []),
    ("a covered episode that keeps a source of its own", False,
     lambda r: shutil.copytree(os.path.dirname(episode_source(r, 2)), os.path.join(third_on_one_file(r), "sources",
                                                                                  os.path.basename(os.path.dirname(episode_source(r, 2))))),
     "a covered episode keeps no source of its own: the file that covers it is its holder's", []),
    ("a covered episode that keeps a version of its own", False,
     lambda r: shutil.copytree(primary(episode(r, 2)), os.path.join(third_on_one_file(r), "versions",
                                                                    os.path.basename(primary(episode(r, 2))))),
     "a covered episode keeps no version of its own", []),
    ("a covered episode naming itself", False, lambda r: (lambda d: edit(meta(d), lambda m: m["library"].update(
        coveredBy=os.path.basename(d))))(third_on_one_file(r)), "library.coveredBy names this episode itself", []),
    ("a covered episode naming no episode of its series", False, lambda r: third_on_one_file(r, coveredBy=NOWHERE),
     f"library.coveredBy names {NOWHERE}, which is no episode of this series", []),
    ("a covered episode whose holder is covered itself", False,
     lambda r: (third_on_one_file(r), edit(meta(episode(r, 2)), lambda m: m["library"].update(
         coveredBy=os.path.basename(episode(r, 1))))), "which is covered by", []),
    ("a covered episode before its holder", False,
     lambda r: (lambda h: new_episode(r, 5, "Earlier", covered_by=os.path.basename(h)))(new_episode(r, 6, "Later")),
     "a file's holder is the first episode it covers, and the others follow it in its season", []),
    ("a covered episode of another season than its holder", False,
     lambda r: (edit(meta(series(r)), lambda d: d["series"]["seasons"].append(dict(d["series"]["seasons"][0], number=2))),
                new_episode(r, 1, "Gale", season=2, covered_by=os.path.basename(episode(r, 2)))),
     "a file's holder is the first episode it covers, and the others follow it in its season", []),
    ("a covered episode no source of its holder covers", False,
     lambda r: (third_on_one_file(r), covers_of(r, [])), "but no source of", []),
    ("a covered episode whose holder's file has no source recorded yet is a note", True,
     lambda r: (lambda h: new_episode(r, 8, "Downwind", covered_by=os.path.basename(h)))(new_episode(r, 7, "Upwind", end=8)),
     "whose file has no source recorded yet", []),
    ("a covered episode playing no version of its holder", False, lambda r: third_on_one_file(r, primaryVersionId=NOWHERE),
     f"library.primaryVersionId {NOWHERE} names no version folder of its holder", []),
    ("a covered episode playing a version of its holder that was removed", False,
     lambda r: third_on_one_file(r, primaryVersionId=removed_from_holder(r)), "that was removed", []),
    ("a covered episode playing a version of its holder made from a source that does not cover it", False,
     lambda r: third_on_one_file(r, primaryVersionId=second_file_of_holder(r)),
     "made from no source that covers this episode", ["--check-checksums"]),
    ("a covered episode labelling a version that is not its holder's", False,
     lambda r: third_on_one_file(r, versionLabels={NOWHERE: "Extended"}), f"no version folder of its holder", []),
    ("a covered episode numbering where its file ends", False,
     lambda r: (third_on_one_file(r), numbering_of(r, 3, episodeEnd=4)), "only the holder, whose file it is", []),
    ("a coveredBy that is no id", False, lambda r: third_on_one_file(r, coveredBy="S01E02"), "$.library.coveredBy", []),
    ("a movie covered by another item's file", False,
     lambda r: edit(meta(movie(r)), lambda d: d["library"].update(coveredBy=NOWHERE)), "must not have coveredBy here", []),
    ("a movie's file covering episodes", False, lambda r: edit(movie_source(r), lambda d: d.update(covers=[NOWHERE])),
     "a movie's file holds none", []),
    ("a source whose covers does not begin with its holder", False,
     lambda r: (third_on_one_file(r), covers_of(r, [3, 2])), "covers begins with", []),
    ("a source covering an episode twice", False, lambda r: (third_on_one_file(r), covers_of(r, [2, 3, 3])),
     "more than once", []),
    ("a source covering episodes out of their order", False, lambda r: (third_on_one_file(r), covers_of(r, [2, 3, 1])),
     "out of episode order", []),
    ("a source covering an episode the series has no folder of is a note", True,
     lambda r: (third_on_one_file(r), covers_of(r, [2, 3, NOWHERE])), "which has no episode folder in this series", []),
    ("a source covering an episode the database no longer counts as covered is a note", True,
     lambda r: (third_on_one_file(r, coveredBy=None, primaryVersionId=None)), "whose projection does not name this episode", []),
    ("the holder's numbering ending short of the last episode its file covers", False,
     lambda r: (third_on_one_file(r), numbering_of(r, 2, episodeEnd=2)), "but the last episode its file covers", []),
    ("the holder's numbering ending nowhere", False, lambda r: (third_on_one_file(r), numbering_of(r, 2, episodeEnd=None)),
     "episodeEnd is null, but the last episode its file covers", []),
    ("the holder's place in another ordering ending short of the last episode its file covers", False,
     lambda r: edit(meta(episode(r, 2)), lambda d: d["library"]["numbering"]["dvd"].update(episodeEnd=1)),
     "library.numbering.dvd.episodeEnd is 1, but the last episode its file covers", []),
    ("an episode's numbering ending where no covered episode explains it is a note", True,
     lambda r: numbering_of(r, 4, episodeEnd=5), "and no episode names this one as the holder of its file", []),

    # ---- valid variations
    ("operating-system files in shared folders", True, lambda r: [open(os.path.join(x, ".DS_Store"), "w").write("x") for x in
                                                                  (movie(r), os.path.join(movie(r), "metadata"), os.path.join(r, "movies"), kept(r), os.path.join(series(r), "episodes"))], "OK", ["--check-media"]),
    ("an item that has not been packaged yet", True, lambda r: (
        shutil.rmtree(os.path.join(movie(r), "versions")), shutil.rmtree(os.path.join(movie(r), "events")),
        edit(meta(movie(r)), lambda d: d["library"].update(primaryVersionId=None, versionLabels={}))), "OK", ["--check-media"]),
    ("a season listed with no episodes on storage", True, lambda r: edit(meta(series(r)), lambda d: d["series"]["seasons"].append(
        {"number": 2, "tmdbSeason": None, "name": "Season 2", "overview": None, "airDate": None, "episodeCountReference": 8})), "OK", []),
    ("a note with no subject", True, note, "OK", []),
    ("an original with no audio", True, silent, "OK", ["--check-checksums"]),
    ("a deletion accepting less than the gate", True, lambda r: edit(deletion(r), lambda d: d.update(accepted=["surround"])), "OK", []),
    ("a deletion that gave up nothing", True, lambda r: edit(deletion(r), lambda d: d.update(accepted=[])), "OK", []),
    ("a removed version whose folder is still on storage", True, resurrect, "OK", ["--check-checksums"]),
    ("an item whose database decided nothing about its storage", True, lambda r: edit(meta(movie(r)), lambda d: d.pop("library")), "OK", []),
]


def main():
    """Every case, or with arguments only the cases whose name contains one of them."""
    wanted = sys.argv[1:]
    cases = [c for c in CASES if not wanted or any(w in c[0] for w in wanted)]
    failures = 0
    for name, expect_ok, change, phrase, extra, *absent in cases:
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "library")
            shutil.copytree(EXAMPLES, root)
            change(root)
            run = subprocess.run([sys.executable, VALIDATOR, *extra, root], capture_output=True, text=True)
            out = run.stdout + run.stderr
            ok = run.returncode == 0
            # a phrase after the arguments is one the output must not hold
            good = ok == expect_ok and phrase in out and not any(a in out for a in absent) \
                and "Traceback" not in out and "checked:" in out
            print(f"{'pass' if good else 'FAIL'}  {'accepts' if expect_ok else 'rejects'}: {name}")
            if not good:
                failures += 1
                print("      " + "\n      ".join(out.strip().splitlines()[-6:]))
    print(f"{len(cases) - failures}/{len(cases)} cases behave as expected")
    sys.exit(1 if failures or not cases else 0)


if __name__ == "__main__":
    main()
