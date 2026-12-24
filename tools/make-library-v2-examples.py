#!/usr/bin/env python3
"""Regenerate library/v2/examples: a neutral sample library in the v2 record layout.

The database is the working copy; this tree is the record that can rebuild it. The fixtures show
every record the format has and the shapes a reader most needs to see:

  movies/  one movie in two versions. The first is package-only — its original was deleted, so
           version.json still names the file, the folder no longer holds it, and an
           events/<timestamp>-original-deleted.json record says what was accepted as lost. The
           second keeps its original, in two parts, next to its package, and carries a quality
           ladder. Beside them, in extras/, a featurette kept as its original and a package of its
           own, which the projection puts first and labels, and the trailer videos[] links to,
           downloaded, whose origin names that link. It was first kept as its original alone and
           packaged later, as a new extra folder: an extra-removed event retired the old one. And a
           deleted scene the platform took in: only its package is kept, and packagedFrom says what
           it was made from.
  series/  one series with a season and four episodes. The first episode keeps its original and
           carries forced, full and SDH subtitles and a commentary track. The second is the
           platform's: established with its original beside its first package, re-packaged into a
           new folder that keeps none — the original stays where it was — as the packager writes a
           package now, with a 5.1 companion, its HLS layout and a subtitle made from the copy its
           source keeps of a subtitle file that came with the original; its picture carries closed
           captions, so the deletion gate keeps the original in the first folder. Its file
           holds the third episode too, a double episode never split: the source covers both, the
           second first, and the third has no file of its own — its folder is its record and its
           projection, with its own title, overview and still, which names the second as the holder
           of its file and plays the second's version, and the second's numbering ends where the
           third sits, in each ordering. The fourth was taken in before anything packaged it: its
           version holds its original alone. Beside the episodes, a behind-the-scenes extra of
           season 1, kept only as its original, which the projection says nothing about.
  people/  the three people the items credit: the movie's director, with only what is known about
           him; the series' creator, a fictional person who wrote some of it too — two credits of
           one person, the writer's jobs joined in the source's own words; and the series' lead, a
           fictional person with every field a person record has, credited with the character she
           plays and how many episodes she is in — her primary portrait one a person picked, beside
           the one the reference source has.

No file is named as it arrived, and no record names one so: every original is original.<ext>, or
original-<n>.<ext> for a part, wherever it is kept or described, the copy of a subtitle file
subtitle-<n>.<lang>[.forced][.sdh].<ext>, and a probe names its file as the library does and keeps
no title tag.

Every projection says which state of its database row it reflects (databaseUpdatedAt) and the
reference ids the item has now (externalIds), and the two
that were taken from the reference source — the movie and the lead — say when and how fresh that is
(sources). Each image says where its bytes came from, and the one a reader shows for its kind is
primary: the movie's poster, the series' poster and its season's, each person's portrait. Images
are named by the hash of their own content. Every folder written once carries the
checksums.sha256 written with it — the item's over item.json, each source's over its record, probe
and sidecars, each event's over event.json, each extra's over extra.json and every file beside it —
and each version and packaged extra closes its chain: checksums over the record and the package,
package.json with their hash, .complete with the hash of package.json.
Originals and images are small placeholders and rendition folders are empty; hashes, sizes and
checksums are computed, never typed. The tree passes validate-library-v2.py --check-checksums.
"""
import base64, datetime, hashlib, json, os, shutil, uuid

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "v2", "examples")
NS = uuid.uuid5(uuid.NAMESPACE_URL, "https://zaentrum.github.io/schemas/library/v2/examples")

CREATED = "2026-09-18T09:00:00Z"      # the item entered the library
TAKEN = "2026-09-18T09:05:00Z"        # an original was taken in
VERSIONED = "2026-09-18T09:20:00Z"    # a version was established
PACKAGED = "2026-09-18T11:30:00Z"     # a package completed
REPACKAGED = "2026-09-19T13:00:00Z"   # a second package was made in a new version folder
SUPERSEDED = "2026-09-19T13:05:00Z"   # the package it replaces was recorded as superseded
DELETED = "2026-09-20T08:15:00Z"      # an original was deleted
REMOVED = "2026-09-20T09:30:00Z"      # a version was removed from the item
TMDB_FETCHED = "2026-09-20T11:50:00Z"  # the database last fetched the movie and the lead from TMDB
TMDB_CHANGED = "2026-09-16"            # the day TMDB last reported a change to them, before that fetch
ROW_UPDATED = "2026-09-20T11:55:00Z"   # the database rows were last modified: the state every projection reflects
PROJECTED = "2026-09-20T12:00:00Z"    # the database was projected into metadata.json
EXTRA_TAKEN = "2026-09-19T08:00:00Z"  # bonus material was taken in beside its movie or series
EXTRA_PACKAGED = "2026-09-19T08:40:00Z"  # and the featurette's package completed
TRAILER_FETCHED = "2026-09-19T07:30:00Z"  # the trailer link was downloaded
TRAILER_PACKAGED = "2026-09-19T10:00:00Z"  # and the trailer taken in with a package of its own
TRAILER_RETIRED = "2026-09-19T10:05:00Z"   # the extra that had kept it as its original alone, retired
TAKEN_IN = "2026-09-20T07:00:00Z"          # an original taken into its version folder before anything packaged it
SCENE_TAKEN = "2026-09-19T09:00:00Z"       # a deleted scene taken in by the platform: only its package is kept

# A fixed 1x1 JPEG and a fixed 1x1 transparent PNG, as bytes rather than generated, so the fixture
# hashes do not depend on the library build that happens to run the generator.
JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQEASABIAAD/2wBDAP//////////////////////////////////////////////////////////////////"
    "////////////////////wgALCAABAAEBAREA/8QAFBABAAAAAAAAAAAAAAAAAAAAAP/aAAgBAQABPxA=")
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4nGNgAAIAAAUAAXpeqz8AAAAASUVORK5CYII=")


def jpeg(label):
    """The 1x1 JPEG with a comment segment, so two placeholder images are two different files.
    Images are named by their content hash, and identical bytes would be one file under two kinds."""
    payload = label.encode()
    com = b"\xff\xfe" + (len(payload) + 2).to_bytes(2, "big") + payload
    return JPEG[:2] + com + JPEG[2:]


def uid(*parts):
    return str(uuid.uuid5(NS, ":".join(parts)))


def sha(b):
    return "sha256:" + hashlib.sha256(b).hexdigest()


def qh1(data):
    return sha(data[:65536] + (data[-65536:] if len(data) > 65536 else b"") + len(data).to_bytes(8, "big"))


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not isinstance(data, bytes):
        data = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()
    with open(path, "wb") as f:
        f.write(data)
    return data


def keep(path):
    """An empty rendition folder, kept in git by a .keep file."""
    write(os.path.join(path, ".keep"), b"")


def sums(folder, names):
    """folder/checksums.sha256 over exactly names, in sha256sum -c format, written with them."""
    lines = [f"{hashlib.sha256(open(os.path.join(folder, n), 'rb').read()).hexdigest()}  {n}" for n in sorted(names)]
    return write(os.path.join(folder, "checksums.sha256"), ("\n".join(lines) + "\n").encode())


def item_record(item_dir, doc):
    """item.json and the checksums written with it."""
    write(os.path.join(item_dir, "item.json"), doc)
    sums(item_dir, ["item.json"])


# ---------------------------------------------------------------- metadata images
def image(item_dir, kind, data, ctype, folder="metadata", primary=None, source="manual", ref=None,
          fetched=PROJECTED, **extra):
    """Write <folder>/<content hash>.<ext> and return the entry that names it: metadata/ for an
    item, the person's own folder for a person. primary marks the image a reader shows for its kind;
    the origin says where the bytes came from — a person, unless source names another — and ref is
    that source's own name for them."""
    ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[ctype]
    digest = hashlib.sha256(data).hexdigest()
    name = f"{digest}.{ext}"
    write(os.path.join(item_dir, folder, name), data)
    entry = {"kind": kind, **({"primary": primary} if primary is not None else {}), "file": name,
             "sha256": "sha256:" + digest, "contentType": ctype, "sizeBytes": len(data), "width": 1, "height": 1,
             "language": None, "sourceUrl": None, "fetchedAt": fetched,
             "origin": {"source": source, **({"ref": ref} if ref else {}), "fetchedAt": fetched}}
    entry.update(extra)
    return entry


def credit(person, name, role, job=None, character=None, order=0, episodeCount=None):
    """One credit of a projection: the person by id, the name recorded for this title, the role token
    and the source's own words for the job, with every field a credit has, null where the source says
    nothing."""
    return {"personId": uid("person", person), "name": name, "role": role, "job": job, "character": character,
            "order": order, "episodeCount": episodeCount, "tmdbPerson": None}


# ---------------------------------------------------------------- streams of an original
def essence(**kw):
    base = {"maxAudioChannels": 2, "surround": False, "losslessAudio": False, "objectAudio": False,
            "maxVideoHeight": 1080, "videoBitDepth": 8, "hdr10Metadata": False, "dolbyVision": False,
            "stereo3d": False, "interlaced": False, "audioLanguages": ["en"], "subtitleLanguages": [],
            "subtitleTracks": 0, "imageSubtitles": False, "styledSubtitles": False, "fonts": False,
            "chapters": False, "commentaryTracks": 0, "commentarySubtitles": 0, "audioDescriptionTracks": 0,
            "sdhSubtitleLanguages": [], "forcedSubtitleLanguages": [], "closedCaptions": False}
    base.update(kw)
    return base


def caption_read(duration_s, captions=True, counted=False):
    """The caption read of a picture by the plan (library/v2/caption-windows.json), over the span its probe gives
    (0 to duration_s): its start, then 10, 30, 50, 70 and 90 % of it, each but the start at most 30 s short of its
    end, 48 frames at 24 a second from each place, a keyframe every 2 s (its gop); the span it measured, the
    probe's; counted, with the interlaced and repeating frames of each window, none."""
    plan = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "library", "v2",
                                       "caption-windows.json")))
    places = [0.0] + [min(f * duration_s, duration_s - plan["tailS"]) for f in plan["at"]]
    return {"windows": [{"at": f, "start": round(p, 3), "end": round(p + 2.0, 3), "frames": 48, "captions": captions,
                         **({"interlacedFrames": 0, "repeatFrames": 0} if counted else {})}
                        for f, p in zip([0.0, *plan["at"]], places)],
            "span": {"start": 0.0, "end": duration_s}, "gop": 2.0}


def whole_sha256(file):
    """The sha256 of every byte of an original the sample doesn't hold, by its qh1 (file, a source record's file block):
    made up, and the same wherever its bytes were read."""
    return sha(("every byte of " + file["fixity"]["qh1"]).encode())


def packet_scan(duration_s, codec, file, chapters=0, streams=()):
    """A scan of every packet of a picture of duration_s seconds at 24 a second that found no caption signature and no
    HDR10+, as a deletion asks for it (the plan's scan), of the file a source record describes (file, its file block), which
    holds so many chapters and, of the subtitles among streams, the events their records say; its picture and its sounds start with it, and no codec put
    samples in front of one."""
    subtitles = [{"index": st["index"], "events": st["events"]} for st in streams if st["type"] == "subtitle"]
    starts = [{"index": st["index"], "at": 0.0, "priming": 0.0} for st in streams if st["type"] in ("video", "audio")]
    return {"form": 5, "codec": codec, "complete": True, "packets": int(duration_s * 24),
            "span": {"start": 0.0, "end": duration_s}, "captions": False, "hdr10plus": False,
            "sizeBytes": file["sizeBytes"], "qh1": file["fixity"]["qh1"], "sha256": whole_sha256(file),
            "endsAt": file["sizeBytes"], "chapters": chapters,
            "firstFrame": {"primaries": None, "transfer": None, "matrix": None, "sideData": []}, "subtitles": subtitles, "starts": starts}


def frames_scan(duration_s, file):
    """The scan of a package whose original, duration_s seconds at 24 a second, was read through to its last packet and
    has no fields: every value the deletion gate asks for of a proof (package.schema.json, scan), its read-through
    (verified) of the file it names (file, a source record's file block) and of its picture, H.264 at stream 0, among
    them."""
    packets = int(duration_s * 24)
    return {"found": "progressive", "done": "none", "judgedBy": "pictures", "fieldOrder": "progressive", "order": None,
            "orderBy": None, "orderSeen": False, "frameRate": "24/1", "filter": None,
            "idet": {"frames": 1000, "tff": 0, "bff": 0, "progressive": 968, "undetermined": 32, "repeatedTop": 0,
                     "repeatedBottom": 0, "matchedCombed": 0, "matchedDetermined": 968, "matchedRun": 0,
                     "cadenceBlocks": 0, "otherBlocks": 198, "blindBlocks": 2,
                     "windows": {"film": 0, "video": 0, "whole": 5, "unsure": 0, "detail": 0}},
            "verified": {"form": 1, "streamIndex": 0, "codec": "h264", "sizeBytes": file["sizeBytes"],
                         "qh1": file["fixity"]["qh1"], "sha256": whole_sha256(file), "ok": True, "complete": True, "why": None, "sampleDone": "none",
                         "sampleFound": "progressive", "packets": packets, "leading": 0, "frames": packets,
                         "determined": packets * 96 // 100, "interlacedFrames": 0, "chunksInFields": 0, "otherOrder": 0,
                         "matchedUnsure": 0, "seen": 0, "blindRun": 21, "combedOut": 3, "combedOutRun": 1, "repeats": 1,
                         "offCadence": packets // 5, "droppedDistinct": 0, "uncertainCycles": 0}}


def picture_read(duration_s, captions=True, counted=False):
    """A record's picture's keys of its caption read (caption_read): captionWindows, captionSpan, captionGop."""
    read = caption_read(duration_s, captions, counted)
    return {"captionWindows": read["windows"], "captionSpan": read["span"], "captionGop": read["gop"]}


# The HDR10 static metadata of the sample's HDR pictures, as ffprobe gives it: P3 primaries, 1000 nits.
MASTERING = {"red_x": "34000/50000", "red_y": "16000/50000", "green_x": "13250/50000", "green_y": "34500/50000",
             "blue_x": "7500/50000", "blue_y": "3000/50000", "white_point_x": "15635/50000",
             "white_point_y": "16450/50000", "min_luminance": "50/10000", "max_luminance": "10000000/10000"}
LIGHT = {"max_content": 1000, "max_average": 400}


def video(index, codec, w, h, depth=8, hdr="sdr"):
    return {"index": index, "type": "video", "codec": codec, "language": None, "languageRaw": None, "title": None,
            "dispositions": {"default": True}, "profile": "Main" if depth == 8 else "Main 10", "level": None,
            "bitDepth": depth, "pixelFormat": "yuv420p" if depth == 8 else "yuv420p10le", "width": w, "height": h,
            "sampleAspectRatio": "1:1", "displayAspectRatio": None, "frameRate": "24/1", "fieldOrder": "progressive",
            "bitrate": None,
            "colour": {"primaries": "bt709" if hdr == "sdr" else "bt2020",
                       "transfer": "bt709" if hdr == "sdr" else "smpte2084", "matrix": None, "range": "tv"},
            "hdr": {"format": hdr, "masteringDisplay": None if hdr == "sdr" else dict(MASTERING),
                    "contentLightLevel": None if hdr == "sdr" else dict(LIGHT), "dolbyVision": None},
            "stereo3d": None, "closedCaptions": False, "encoder": None}


def audio(index, codec, channels, layout, title=None, commentary=False):
    return {"index": index, "type": "audio", "codec": codec, "language": "en", "languageRaw": "eng", "title": title,
            "dispositions": {"default": index == 1, "commentary": commentary}, "profile": None, "channels": channels,
            "channelLayout": layout, "sampleRate": 48000, "bitDepth": None, "bitrate": None, "lossless": False,
            "objectAudio": "none", "titleClaim": None, "encoder": None,
            "purpose": "commentary" if commentary else "main",
            "purposeFrom": "disposition" if commentary else "assumed", "variant": None}


def subtitle(index, title, forced=False, sdh=False, events=900):
    purpose = "forced" if forced else "sdh" if sdh else "dialogue"
    return {"index": index, "type": "subtitle", "codec": "subrip", "language": "en", "languageRaw": "eng",
            "title": title, "dispositions": {"default": False, "forced": forced, "hearingImpaired": sdh},
            "form": "text", "styled": False, "variant": None, "events": 40 if forced else events,
            "purpose": purpose, "purposeFrom": "disposition" if (forced or sdh) else "assumed"}


def probe_stream(st):
    """A minimal ffprobe stream carrying the same flags and title the stream record claims."""
    d = st.get("dispositions") or {}
    raw = {"default": int(bool(d.get("default"))), "forced": int(bool(d.get("forced"))),
           "comment": int(bool(d.get("commentary"))), "hearing_impaired": int(bool(d.get("hearingImpaired"))),
           "visual_impaired": int(bool(d.get("visualImpaired")))}
    tags = {k: v for k, v in (("language", st.get("languageRaw")), ("title", st.get("title"))) if v}
    if st.get("events") is not None:
        tags["NUMBER_OF_FRAMES"] = str(st["events"])
    out = {"index": st["index"], "codec_type": st["type"], "codec_name": st.get("codec"), "disposition": raw, "tags": tags}
    if st["type"] == "audio":
        out.update(channels=st["channels"], start_time="0.000000")
    if st["type"] == "video":
        out.update(width=st.get("width"), height=st.get("height"), start_time="0.000000",
                   avg_frame_rate=st.get("frameRate") or "24/1", r_frame_rate=st.get("frameRate") or "24/1",
                   pix_fmt=st["pixelFormat"], sample_aspect_ratio=st["sampleAspectRatio"],
                   color_transfer=st["colour"]["transfer"], color_primaries=st["colour"]["primaries"])
        if st["hdr"]["masteringDisplay"]:
            out["side_data_list"] = [{"side_data_type": "Mastering display metadata", **st["hdr"]["masteringDisplay"]},
                                     {"side_data_type": "Content light level metadata", **st["hdr"]["contentLightLevel"]}]
        if st.get("fieldOrder") is not None:
            out["field_order"] = st["fieldOrder"]
    return out


# ---------------------------------------------------------------- the records
def source(item_dir, sid, name, streams, chapters, src_essence, duration_ms, quality="1080p", medium="disc",
           fingerprint="h264/high/8bit/sdr/1920x800", size=6300000000, part=None, naming=None, edition=None,
           folder_edition=None):
    """The record of sources/<sid>/source.json, with the probe written beside it; the record itself is
    written by finish_source, once nothing about it changes any more. It never says where the bytes are
    or whether they still exist — that is the version's record and the events — nor where they came
    from: name is the one the library gives the file, and what the name it arrived under and its
    folder claimed is in labels, an edition among them."""
    probe = {"format": {"filename": name, "format_name": "matroska,webm", "start_time": "0.000000",
                        "duration": str(duration_ms / 1000), "nb_streams": len(streams), "nb_programs": 0},
             "streams": [probe_stream(x) for x in streams],
             "chapters": [{"start_time": str(c["startMs"] / 1000), "end_time": str(c["endMs"] / 1000),
                           "tags": {"title": c["title"]}} for c in chapters]}
    probe_bytes = write(os.path.join(item_dir, "sources", sid, "ffprobe.json"), probe)
    record = {
        "schema": "zaentrum.library.source/2", "sourceId": sid, "takenAt": TAKEN, "takenBy": "analyzer example",
        "file": {"name": name, "kind": "stream-container", "sizeBytes": size, "mtime": CREATED,
                 "fixity": {"qh1": sha(sid.encode())}, "part": part},
        **({"naming": naming} if naming else {}),
        "labels": {"quality": quality, "medium": medium, "resolution": quality, "edition": edition,
                   "folderEdition": folder_edition},
        "container": {"format": "matroska,webm", "durationMs": duration_ms, "bitrate": None, "title": None,
                      "muxingApp": None, "writingApp": None, "creationTime": None, "tags": {}},
        "offList": [],
        "fidelity": {"class": "original", "fingerprint": fingerprint, "evidence": []},
        "streams": streams, "sidecars": [], "covers": [], "essence": src_essence,
        "probe": {"tool": "ffprobe", "version": "ffprobe version 7.1", "at": TAKEN, "file": f"sources/{sid}/ffprobe.json",
                  "sha256": sha(probe_bytes), "note": None},
    }
    return record


def finish_source(item_dir, record):
    """sources/<sid>/source.json, and the checksums written with it over the record and the probe and
    sidecars beside it: the folder is complete and never touched again."""
    folder = os.path.join(item_dir, "sources", record["sourceId"])
    write(os.path.join(folder, "source.json"), record)
    sums(folder, ["source.json"] + [os.path.basename(record["probe"]["file"])] * bool(record["probe"]["file"])
         + [os.path.basename(s["file"]) for s in record["sidecars"]])
    return record


def place_original(vdir, record, what):
    """Put a placeholder for the original in the version folder, under the name the library gives it,
    and correct the source record's size and fixity to the bytes that are actually there. what says
    which original it stands for, so no two placeholders are the same bytes."""
    name = record["file"]["name"]
    data = write(os.path.join(vdir, name), b"placeholder for the original of " + what.encode() + b"\n")
    record["file"]["sizeBytes"], record["file"]["fixity"] = len(data), {"qh1": qh1(data)}
    return name


def trickplay_files(folder, duration_ms):
    """A VTT with one cue per 10 s, pointing into 10x10 sprite sheets, and the sheets it names."""
    thumbs = duration_ms // 10000
    stamp = lambda ms: f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"
    lines = ["WEBVTT", ""]
    for i in range(thumbs):
        start, end = i * 10000, min((i + 1) * 10000, duration_ms)
        lines += [f"{stamp(start)} --> {stamp(end)}",
                  f"sprite-{i // 100:04d}.jpg#xywh={i % 100 % 10 * 320},{i % 100 // 10 * 180},320,180", ""]
    write(os.path.join(folder, "trickplay", "thumbnails.vtt"), ("\n".join(lines)).encode())
    for sheet in range((thumbs + 99) // 100):
        write(os.path.join(folder, "trickplay", f"sprite-{sheet:04d}.jpg"), JPEG)


TRICKPLAY = {"vttPath": "trickplay/thumbnails.vtt", "spritePattern": "trickplay/sprite-%04d.jpg",
             "intervalSec": 10, "thumbWidth": 320, "thumbHeight": 180, "gridCols": 10, "gridRows": 10}
PACKAGE_DIRS = ("hls", "subs", "trickplay", "trailers")
EXTRA_DIRS = ("hls", "subs", "trickplay")


def checksums(vdir, record="version.json", originals=(), folders=PACKAGE_DIRS):
    """checksums.sha256 over the record and the package files of a version or an extra folder, and
    the record for it. A version's original is not listed — its source record holds its fixity, and
    it may be deleted later — but an extra's is: an extra is written whole and keeps it. Nothing above
    this file in the chain is listed."""
    files = [record, *originals]
    for d in folders:
        for root, dirs, names in os.walk(os.path.join(vdir, d)):
            dirs.sort()
            files += [os.path.relpath(os.path.join(root, n), vdir) for n in sorted(names)]
    data = sums(vdir, files)
    return {"file": "checksums.sha256", "algorithm": "sha256", "sha256": sha(data), "files": len(files),
            "bytes": sum(os.path.getsize(os.path.join(vdir, rel)) for rel in files)}


def renditions(width, height, hdr, source_channels, ladder=False):
    rungs = [(width, height, 8000000)] + ([(width * 2 // 3, height * 2 // 3, 3000000)] if ladder else [])
    profile = "2.4" if hdr else "1.6"  # Main 10, or Main
    return {
        "video": [{"id": f"v{i}", "dir": f"hls/v{i}", "codec": f"hev1.{profile}.L{120 if i == 0 else 93}.B0",
                   "width": w, "height": h, "bitrateBps": br, "hdr": hdr, "frameRate": "24/1", "segments": 10,
                   "targetDuration": 6, "dynamicRange": "hdr10" if hdr else "sdr", "sourceStreamIndex": 0}
                  for i, (w, h, br) in enumerate(rungs)],
        "audio": [{"id": "a0", "dir": "hls/a0", "codec": "mp4a.40.2", "language": "eng", "title": "", "default": True,
                   "channels": 2, "bitrateBps": 192000, "segments": 15, "visible": True, "sourceStreamIndex": 1,
                   "sourceChannels": source_channels, "purpose": "main", "purposeFrom": "assumed",
                   "variant": None, "original": True}],
    }


def version_record(vdir, vid, edition, presentation, runtime_ms, source_ids, original_files,
                   chapters=(), chapters_from=None, segments=(), completeness="complete", measured=None,
                   created=VERSIONED):
    record = {
        "schema": "zaentrum.library.version/2", "versionId": vid, "createdAt": created,
        "createdBy": "analyzer example", "edition": edition, "presentation": presentation,
        "runtimeMs": runtime_ms, "chapters": list(chapters), "chaptersFrom": chapters_from,
        "segments": list(segments),
        "completeness": {"status": completeness, "evidence": list(measured or [])},
        "sourceIds": list(source_ids), "originalFiles": list(original_files),
    }
    write(os.path.join(vdir, "version.json"), record)
    return record


def package_record(vdir, pid, role, duration_ms, ren, pkg_essence, losses, size_bytes,
                   subtitles=(), recipe=None, created=PACKAGED, record="version.json", originals=(),
                   folders=PACKAGE_DIRS, hls=None, scan=None, source_ids=()):
    """The record and the package files must already be written: the checksums cover them. Closes
    the chain: checksums, then package.json with their hash, then .complete with package.json's. Every rendition says
    where it starts and that it lasts to the end, and every video one its range, what encoded it and how many pictures it
    has, 24 a second, which the deletion gate asks for; how many cues a subtitle has is said where it is made."""
    for v in ren["video"]:
        v.setdefault("videoRange", "PQ" if v["hdr"] else "SDR")
        v.setdefault("encoder", "hevc_nvenc")
        v["pictures"] = duration_ms * 24 // 1000
    for r in ren["video"] + ren["audio"] + ren.get("audioSurround", []):
        r.update(durationMs=duration_ms, startMs=0)
    doc = {
        "schema": "zaentrum.library.package/2", "packageId": pid, "createdAt": created,
        "packagedBy": "packager example", "state": "complete", "role": role, "durationMs": duration_ms,
        **({"sourceIds": list(source_ids)} if source_ids else {}),
        "recipe": recipe or {"video": "hevc re-encode", "audio": "aac-lc 2ch 192k", "subtitles": None},
        "renditions": ren, "subtitles": list(subtitles), "trickplay": dict(TRICKPLAY), **({"hls": hls} if hls else {}),
        "trailers": [], **({"scan": scan} if scan else {}),
        "sizeBytes": size_bytes, "peakBandwidthBps": 8192000,
        "fidelity": {"lossless": not losses, "losses": list(losses),
                     "droppedSourceStreams": sorted({l["sourceStreamIndex"] for l in losses
                                                     if l["kind"].endswith("-dropped") and l["sourceStreamIndex"] is not None})},
        "essence": dict(pkg_essence, **({"scan": scan["done"]} if scan else {})),
        "checksums": checksums(vdir, record, originals, folders),
    }
    data = write(os.path.join(vdir, "package.json"), doc)
    write(os.path.join(vdir, ".complete"), (sha(data) + "\n").encode())
    return doc


def event(item_dir, at, kind, by="librarian example", **fields):
    """events/<stamp>-<eventId8>-<kind>/event.json and the checksums written with it."""
    record = {"schema": "zaentrum.library.event/2", "eventId": uid("event", at, kind), "at": at,
              "by": by, "kind": kind, **fields}
    stamp = at.replace("-", "").replace(":", "")
    folder = os.path.join(item_dir, "events", f"{stamp}-{record['eventId'][:8]}-{kind}")
    write(os.path.join(folder, "event.json"), record)
    sums(folder, ["event.json"])
    return record


def extra(item_dir, xid, kind, title, runtime_ms, streams, src_essence, fingerprint,
          localized=None, season=None, package=None, origin=None, created=EXTRA_TAKEN, kept=True):
    """extras/<xid>/: extra.json and its original beside it, under the name the library gives it, as
    the probe found it, and with package a package of its own. An extra is written whole, in one
    step: the checksums over extra.json and every file beside it come last — the completion signal of
    an extra that keeps only its original — or, for a packaged one, the chain closes over them.
    package(xdir, record) writes the package files and closes the chain. Not kept, the original
    waited outside the library, as the platform keeps an extra's, and the folder holds the package
    alone and says what it was made from."""
    xdir = os.path.join(item_dir, "extras", xid)
    original = "original.mkv"
    data = b"placeholder for the original of the " + kind.encode() + b" " + title.encode() + b"\n"
    if kept:
        write(os.path.join(xdir, original), data)
    record = {
        "schema": "zaentrum.library.extra/2", "extraId": xid, "createdAt": created, "createdBy": "ingest example",
        "kind": kind, "title": title, "localizedTitles": dict(localized or {}), "language": "en",
        "runtimeMs": runtime_ms, **({"seasonNumber": season} if season is not None else {}),
        "originalFiles": [original] if kept else [],
        # what a source record says of its file, said here of each original: there is no source record
        "originals": [{"name": original, "sizeBytes": len(data),
                       "fixity": {"qh1": qh1(data), "sha256": sha(data), "sha256At": created}}] if kept else [],
        **({} if kept else {"packagedFrom": [{"name": original, "sizeBytes": len(data), "fixity": {"qh1": qh1(data)}}]}),
        **({"origin": origin} if origin else {}),
        "container": {"format": "matroska,webm", "durationMs": runtime_ms, "bitrate": None, "title": None,
                      "muxingApp": None, "writingApp": None, "creationTime": None, "tags": {}},
        "streams": streams, "fidelity": {"class": "original", "fingerprint": fingerprint, "evidence": []},
        "essence": src_essence, "probe": {"tool": "ffprobe", "version": None, "at": created, "note": None},
    }
    write(os.path.join(xdir, "extra.json"), record)
    if package is None:
        sums(xdir, ["extra.json", original])
    else:
        package(xdir, record)
    return record


# ---------------------------------------------------------------- the sample library
def movie():
    """Tears of Steel, in two versions: a theatrical cut whose original was deleted, and a
    director's cut split across two files that still keeps both next to its package. A third
    version was removed from the item altogether, and only the event that says so is left."""
    mid = uid("movie", "tears-of-steel")
    mdir = os.path.join(ROOT, "movies", mid[:2], mid)
    item_record(mdir, {
        "schema": "zaentrum.library.item/2", "itemId": mid, "type": "movie", "title": "Tears of Steel",
        "externalIds": {"tmdbMovie": "133701", "imdb": "tt2285752"},
        "createdAt": CREATED, "createdBy": "ingest example",
        "provenance": {"migratedFrom": "legacy-catalog", "legacyItemId": uid("legacy", "tears-of-steel"),
                       "migratedAt": CREATED, "legacyCreatedBy": "catalog import"},
    })

    chapters = [{"startMs": 0, "endMs": 300000, "title": "Chapter 1"},
                {"startMs": 300000, "endMs": 734000, "title": "Chapter 2"}]
    credits_seg = [{"kind": "credits", "startMs": 690000, "endMs": 734000, "detector": "blackframe",
                    "confidence": 0.9, "label": None}]

    # --- version one: theatrical. Its original was deleted, so only the package is left on disk.
    v1, s1, p1 = uid(mid, "version", "theatrical"), uid(mid, "source", "theatrical"), uid(mid, "package", "theatrical")
    v1dir = os.path.join(mdir, "versions", v1)
    src1 = source(mdir, s1, "original.mkv",
                  [video(0, "h264", 1920, 800), audio(1, "ac3", 6, "5.1(side)"), subtitle(2, None)],
                  chapters, essence(maxAudioChannels=6, surround=True, chapters=True, maxVideoHeight=800,
                                    subtitleLanguages=["en"], subtitleTracks=1), 734000)
    finish_source(mdir, src1)
    version_record(v1dir, v1,
                   {"kind": "theatrical", "label": None, "decidedBy": "inferred", "decidedAt": VERSIONED,
                    "confidence": 0.6,
                    "evidence": [{"signal": "runtime", "value": {"measuredMs": 734000, "referenceMs": 720000},
                                  "weight": 0.6}]},
                   {"colour": "colour", "dynamicRange": "sdr", "stereo3d": "none", "aspectRatio": "12:5"},
                   734000, [s1], [src1["file"]["name"]], chapters, "original-file", credits_seg,
                   measured=[{"signal": "runtime", "value": {"measuredMs": 734000, "referenceMs": 720000},
                              "note": "runs past the reference runtime, so nothing is missing"}])
    ren1 = renditions(1920, 800, False, 6, ladder=True)
    for r in ren1["video"] + ren1["audio"]:
        keep(os.path.join(v1dir, r["dir"]))
    trickplay_files(v1dir, 734000)
    package_record(v1dir, p1, "derived", 734000, ren1, essence(maxVideoHeight=800),
                   [{"kind": "audio-downmix", "detail": "6ch -> 2ch (a0)", "sourceStreamIndex": 1},
                    {"kind": "subtitle-dropped", "detail": "1 of 1 source subtitle track(s) not packaged",
                     "sourceStreamIndex": 2}],
                   734000000,
                   recipe={"video": "hevc re-encode, 800p and 533p", "audio": "aac-lc 2ch 192k", "subtitles": None},
                   scan=frames_scan(734.0, src1["file"]))  # every frame of the original read through: it has no fields
    # The original is gone. What the package failed to carry stays computable from the records
    # beside it; what a person agreed to lose is only ever here.
    # Its record keeps no read of its closed captions; the catalog's read that allowed the deletion, window
    # by window, is the event's: every window decoded frames, and none shows captions; and a scan of every packet of
    # it, asked for because its deletion was considered, found no caption signature.
    event(mdir, DELETED, "original-deleted", sourceId=s1, versionId=v1, packageId=p1,
          reason="space on the archive volume",
          accepted=["surround", "maxAudioChannels", "audioChannels:1", "subtitleLanguages:en", "subtitleTracks",
                    "subtitleTrack:2"],
          captionsRead={**caption_read(734.0, captions=False, counted=True),
                        "sizeBytes": src1["file"]["sizeBytes"], "qh1": src1["file"]["fixity"]["qh1"],
                        "scan": packet_scan(734.0, src1["streams"][0]["codec"], src1["file"], len(chapters),
                                            src1["streams"]), "at": "2026-09-20T08:00:00Z"})

    # --- version two: the director's cut, in two files, both kept next to the package, each under the
    # name the library gives a part. What the names they arrived under and their folder claimed is in labels.
    v2, p2 = uid(mid, "version", "directors-cut"), uid(mid, "package", "directors-cut")
    v2dir = os.path.join(mdir, "versions", v2)
    parts = []
    for index in (1, 2):
        sid = uid(mid, "source", "directors-cut", str(index))
        src = source(mdir, sid, f"original-{index}.mkv",
                     [video(0, "h264", 1920, 800), audio(1, "ac3", 6, "5.1(side)")],
                     [], essence(maxAudioChannels=6, surround=True, maxVideoHeight=800), 406000,
                     medium="web", part={"index": index, "of": 2}, edition="directors-cut",
                     folder_edition="Director's Cut")
        parts.append((sid, place_original(v2dir, src, f"Tears of Steel, director's cut, part {index}")))
        finish_source(mdir, src)
    version_record(v2dir, v2,
                   {"kind": "directors-cut", "label": "Director's Cut", "decidedBy": "human", "decidedAt": VERSIONED,
                    "evidence": [{"signal": "folder-name", "value": "Director's Cut"}]},
                   {"colour": "colour", "dynamicRange": "sdr", "stereo3d": "none", "aspectRatio": "12:5"},
                   812000, [s for s, _ in parts], [f for _, f in parts])
    ren2 = renditions(1920, 800, False, 6)
    for r in ren2["video"] + ren2["audio"]:
        keep(os.path.join(v2dir, r["dir"]))
    trickplay_files(v2dir, 812000)
    package_record(v2dir, p2, "derived", 812000, ren2, essence(maxVideoHeight=800),
                   [{"kind": "audio-downmix", "detail": "6ch -> 2ch (a0)", "sourceStreamIndex": 1}],
                   812000000, source_ids=[s for s, _ in parts])

    # --- a version that was removed from the item: its folder is gone, this is the only trace.
    event(mdir, REMOVED, "version-removed", versionId=uid(mid, "version", "sdr-duplicate"),
          reason="an SDR duplicate of the theatrical cut, kept by mistake")

    # --- bonus material: a featurette, kept as its original and as a package of its own. Its
    # checksums list the original too, because an extra is written whole and keeps it.
    featurette = uid(mid, "extra", "on-location")

    def featurette_package(xdir, record):
        ren = renditions(1920, 800, False, 2)
        for r in ren["video"] + ren["audio"]:
            keep(os.path.join(xdir, r["dir"]))
        write(os.path.join(xdir, "subs", "0.vtt"), b"WEBVTT\n")
        trickplay_files(xdir, record["runtimeMs"])
        package_record(xdir, uid(mid, "package", "on-location"), "derived", record["runtimeMs"], ren,
                       essence(maxVideoHeight=800, subtitleLanguages=["en"], subtitleTracks=1), [], 150000000,
                       subtitles=[{"id": "sub0", "path": "subs/0.vtt", "language": "eng", "title": "",
                                   "default": False, "forced": False, "format": "webvtt", "visible": True,
                                   "sourceStreamIndex": 2, "purpose": "dialogue", "purposeFrom": "assumed",
                                   "variant": None, "cues": 120, "emptyCues": 0}],
                       recipe={"video": "hevc re-encode", "audio": "aac-lc 2ch 192k", "subtitles": "text -> webvtt"},
                       created=EXTRA_PACKAGED, record="extra.json", originals=record["originalFiles"],
                       folders=EXTRA_DIRS)

    extra(mdir, featurette, "featurette", "On Location in Amsterdam", 300000,
          [video(0, "h264", 1920, 800), audio(1, "aac", 2, "stereo"), subtitle(2, None, events=120)],
          essence(maxVideoHeight=800, subtitleLanguages=["en"], subtitleTracks=1), "h264/high/8bit/sdr/1920x800",
          localized={"de": "Drehort Amsterdam", "nl": "Op locatie in Amsterdam"}, package=featurette_package)

    # --- the trailer metadata.json lists as a link was downloaded too: a local file of its own is an
    # extra of kind trailer, whose origin names the link, so a rebuild gives the link its copy back.
    def trailer_package(xdir, record):
        ren = renditions(1920, 800, False, 2)
        for r in ren["video"] + ren["audio"]:
            keep(os.path.join(xdir, r["dir"]))
        trickplay_files(xdir, record["runtimeMs"])
        package_record(xdir, uid(mid, "package", "trailer"), "derived", record["runtimeMs"], ren,
                       essence(maxVideoHeight=800), [], 30000000, created=TRAILER_PACKAGED, record="extra.json",
                       originals=record["originalFiles"], folders=EXTRA_DIRS)

    extra(mdir, uid(mid, "extra", "trailer"), "trailer", "Trailer", 60000,
          [video(0, "h264", 1920, 800), audio(1, "aac", 2, "stereo")], essence(maxVideoHeight=800),
          "h264/high/8bit/sdr/1920x800", package=trailer_package, created=TRAILER_PACKAGED,
          origin={"kind": "link", "site": "example.org", "externalId": "tears-of-steel-trailer", "url": None,
                  "fetchedAt": TRAILER_FETCHED})
    # --- a deleted scene the platform took in: its original waited outside the library and was deleted
    # once the package was recorded, so the folder keeps the package alone, and packagedFrom says what
    # it was made from.
    def scene_package(xdir, record):
        ren = renditions(1920, 800, False, 2)
        for r in ren["video"] + ren["audio"]:
            keep(os.path.join(xdir, r["dir"]))
        trickplay_files(xdir, record["runtimeMs"])
        package_record(xdir, uid(mid, "package", "deleted-scene"), "canonical", record["runtimeMs"], ren,
                       essence(maxVideoHeight=800), [], 40000000, created=SCENE_TAKEN, record="extra.json",
                       folders=EXTRA_DIRS)

    extra(mdir, uid(mid, "extra", "deleted-scene"), "deleted-scene", "The Kiss", 90000,
          [video(0, "h264", 1920, 800), audio(1, "aac", 2, "stereo")], essence(maxVideoHeight=800),
          "h264/high/8bit/sdr/1920x800", package=scene_package, created=SCENE_TAKEN, kept=False)

    # The trailer was first kept as its original alone. An extra's checksums are written once, so it was
    # packaged into a new extra folder — the one above — and this event retired the old one, whose
    # folder is gone now: the event is all that is left of it.
    event(mdir, TRAILER_RETIRED, "extra-removed", extraId=uid(mid, "extra", "trailer", "original-only"),
          reason="packaged later: a new extra folder keeps the trailer and its package")

    write(os.path.join(mdir, "metadata.json"), {
        "schema": "zaentrum.library.metadata/2", "itemId": mid, "type": "movie",
        "asOf": PROJECTED, "projectedBy": "catalog example",
        # the row as it was last modified, and when its texts were last taken from the reference source
        "databaseUpdatedAt": ROW_UPDATED, "sources": {"tmdb": {"fetchedAt": TMDB_FETCHED, "changedAt": TMDB_CHANGED}},
        # the reference ids the database holds now, which item.json, written once, cannot follow
        "externalIds": {"tmdbMovie": "133701", "imdb": "tt2285752"},
        "titles": {"primary": "Tears of Steel", "original": "Tears of Steel", "sort": "tears of steel",
                   "qualifier": None,
                   "localized": {"en": {"title": "Tears of Steel", "sortTitle": "tears of steel", "tagline": None,
                                        "overview": "A group of warriors and scientists gather at the Oude Kerk in "
                                                    "Amsterdam to stage a crucial event from the past."}}},
        "releaseDate": "2012-09-26", "genres": ["Science Fiction"], "tags": [], "rating": None, "contentRating": None,
        "credits": [credit("ian-hubert", "Ian Hubert", "director", job="Director")],
        "collection": None,
        "library": {
            "primaryVersionId": v2,
            "versionLabels": {v2: "Director's Cut"},
            "match": {"status": "matched", "decidedBy": "tmdb", "decidedAt": PROJECTED, "confidence": 1.0,
                      "evidence": [{"signal": "tmdb", "value": "133701"}]},
            "reference": {"runtimeMs": 720000, "runtimeSource": "tmdb"},
            # How a viewer sees the extras is a decision, so it is projected rather than recorded:
            # the featurette is listed first, under a shorter label than the title it came with.
            "extras": {featurette: {"order": 1, "hidden": False, "label": "On Location"}},
        },
        # the poster is the one a reader shows; the logo was a file beside the original in the old
        # library, copied when the original was taken in
        "images": [image(mdir, "poster", jpeg("poster"), "image/jpeg", primary=True),
                   image(mdir, "backdrop", jpeg("backdrop"), "image/jpeg"),
                   image(mdir, "logo", PNG, "image/png", source="file", ref="movies/Tears of Steel (2012)/logo.png",
                         fetched=TAKEN, language="en")],
        "videos": [{"site": "example.org", "key": "tears-of-steel-trailer", "url": None, "name": "Trailer",
                    "kind": "trailer", "language": "en", "durationMs": 60000,
                    "publishedAt": "2012-09-26T00:00:00Z", "origin": "manual"}],
        "curation": {"metadataLocked": False, "lockedFields": [], "notes": None},
        "fieldOrigins": {"titles.primary": "tmdb", "releaseDate": "tmdb", "genres": "tmdb", "credits": "tmdb",
                         "images": "manual"},
    })


def episode_version(edir, vid, pid, sid, original, tracks, ladder, created_at, packaged_at, role, platform=None):
    """One version folder of an episode, with its package. platform, the copy of the subtitle file a
    German subtitle was made from, makes the package the platform writes now: the original's own HDR
    stream copied as the top rung, a 5.1 companion of the surround track in an audio group of its own,
    every rendition named as the master playlist names it, the HLS layout, and the subtitle made from
    the copy its source keeps."""
    vdir = os.path.join(edir, "versions", vid)
    version_record(vdir, vid,
                   {"kind": "unknown", "label": None, "decidedBy": "inferred", "decidedAt": created_at,
                    "evidence": []},
                   {"colour": "colour", "dynamicRange": "hdr10", "stereo3d": "none", "aspectRatio": "16:9"},
                   2700000, [sid], [original] if original else [],
                   segments=[{"kind": "intro", "startMs": 60000, "endMs": 120000, "detector": "chromaprint",
                              "confidence": 0.85, "label": None}],
                   created=created_at)
    ren = renditions(3840, 2160, True, 6, ladder=ladder)
    subs = []
    if tracks:
        # Characters speak an invented language in a few scenes: the forced track translates only
        # those lines; the full and SDH tracks are there to pick. Which one a viewer sees is up to
        # the player and the viewer's settings, so nothing here says it.
        ren["audio"].append({"id": "a1", "dir": "hls/a1", "codec": "mp4a.40.2", "language": "eng",
                             "title": "Commentary", "default": False, "channels": 2, "bitrateBps": 192000,
                             "segments": 15, "visible": True, "sourceStreamIndex": 2, "sourceChannels": 2,
                             "purpose": "commentary", "purposeFrom": "disposition", "variant": None, "original": None})
        subs = [{"id": "sub0", "path": "subs/0.vtt", "language": "eng", "title": "Forced", "default": False,
                 "forced": True, "format": "webvtt", "visible": True, "sourceStreamIndex": 3, "purpose": "forced",
                 "purposeFrom": "disposition", "variant": None},
                {"id": "sub1", "path": "subs/1.vtt", "language": "eng", "title": "", "default": False,
                 "forced": False, "format": "webvtt", "visible": True, "sourceStreamIndex": 4, "purpose": "dialogue",
                 "purposeFrom": "assumed", "variant": None},
                {"id": "sub2", "path": "subs/2.vtt", "language": "eng", "title": "SDH", "default": False,
                 "forced": False, "format": "webvtt", "visible": True, "sourceStreamIndex": 5, "purpose": "sdh",
                 "purposeFrom": "disposition", "variant": None}]
        for s in subs:  # as many as its stream has events; the file itself is a placeholder, as the segments are
            s.update(cues=subtitle(s["sourceStreamIndex"], None, forced=s["forced"])["events"], emptyCues=0)
        for i in range(3):
            write(os.path.join(vdir, "subs", f"{i}.vtt"), b"WEBVTT\n")
    losses = [{"kind": "audio-downmix", "detail": "6ch -> 2ch (a0)", "sourceStreamIndex": 1},
              {"kind": "audio-codec", "detail": "eac3 -> mp4a.40.2", "sourceStreamIndex": 1}]
    pkg_essence = essence(maxVideoHeight=2160, videoBitDepth=10, **tracks)
    recipe = {"video": "hevc re-encode", "audio": "aac-lc 2ch 192k", "subtitles": "text -> webvtt" if tracks else None}
    hls = None
    if platform:
        # both rungs are HEVC in PQ: the init segment of each carries the original's HDR10 static
        # metadata, the encode's too; and the stream of each the original's closed captions, the copy's
        # as they were, the encode's as its encoder wrote them, read at the times of the source's windows,
        # its timeline the original's
        for v, (label, encoder) in zip(ren["video"], (("source", "copy"), ("1440p", "hevc_nvenc"))):
            v.update(peakBitrateBps=v["bitrateBps"] * 2, videoRange="PQ", label=label, encoder=encoder,
                     hdr10Metadata=True, closedCaptions=True, captionWindows=caption_read(2700.0)["windows"],
                     timestampOffset=0.0)
        ren["audio"][0].update(group="audio", name="English")
        ren["audioSurround"] = [{"id": "a1", "dir": "hls/a1", "codec": "ec-3", "language": "eng", "title": "",
                                 "default": True, "channels": 6, "bitrateBps": 640000, "segments": 15, "visible": True,
                                 "sourceStreamIndex": 1, "sourceChannels": 6, "purpose": "main",
                                 "purposeFrom": "assumed", "variant": None, "original": True,
                                 "group": "audio-surround", "name": "English 5.1"}]
        subs = [{"id": "sub0", "path": "subs/0.vtt", "language": "ger", "title": "Deutsch", "default": False,
                 "forced": False, "format": "webvtt", "visible": True, "purpose": "dialogue", "purposeFrom": "assumed",
                 "variant": None, "cues": 640, "emptyCues": 0, "name": "Deutsch", "hls": "hls/s0",
                 "fromSidecar": f"sources/{sid}/{platform}"}]
        write(os.path.join(vdir, "subs", "0.vtt"), b"WEBVTT\n")
        keep(os.path.join(vdir, "hls", "s0"))
        write(os.path.join(vdir, "hls", "master.m3u8"),
              b"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=8192000\nv0/playlist.m3u8\n")
        hls = {"master": "hls/master.m3u8", "segmentSeconds": 6, "audioGroups": ["audio", "audio-surround"],
               "subtitleGroup": "subs"}
        # the surround track and the HDR10 metadata of the copied stream are carried: only the codec is lost
        losses = [{"kind": "audio-codec", "detail": "eac3 -> aac/eac3", "sourceStreamIndex": 1}]
        pkg_essence = essence(maxAudioChannels=6, surround=True, maxVideoHeight=2160, videoBitDepth=10,
                              hdr10Metadata=True, subtitleLanguages=["de"], subtitleTracks=1, closedCaptions=True)
        recipe = {"video": "hevc copy, and a 1440p encode", "audio": "aac-lc 2ch 192k, and the 5.1 track copied",
                  "subtitles": "sidecar srt -> webvtt"}
    for r in ren["video"] + ren["audio"] + ren.get("audioSurround", []):
        keep(os.path.join(vdir, r["dir"]))
    trickplay_files(vdir, 2700000)
    package_record(vdir, pid, role, 2700000, ren, pkg_essence, losses, 2700000000, subtitles=subs,
                   created=packaged_at, recipe=recipe, hls=hls)


def episode_media(edir, eid, number, kind, covers=()):
    """One original of an episode and the versions made from it. kind says how the original came and
    stayed: kept beside its package; the platform's, established with its original and re-packaged, the
    original kept in the first folder for the closed captions its picture carries; or taken in before
    anything packaged it. covers are the episodes after this one
    its file holds too, so that its source covers them, this episode first, and its name numbers the
    range. Returns the version that plays when the viewer does not choose."""
    sid = uid(eid, "source")
    streams = [video(0, "hevc", 3840, 2160, 10, "hdr10"), audio(1, "eac3", 6, "5.1")]
    tracks = {}
    if kind == "kept":
        streams += [audio(2, "aac", 2, "stereo", title="Commentary", commentary=True),
                    subtitle(3, "Forced", forced=True), subtitle(4, None), subtitle(5, "SDH", sdh=True)]
        tracks = {"commentaryTracks": 1, "subtitleLanguages": ["en"], "subtitleTracks": 3,
                  "sdhSubtitleLanguages": ["en"], "forcedSubtitleLanguages": ["en"]}
    last = number + len(covers) if covers else None
    token = f"S01E{number:02d}" + (f"-{last:02d}" if last else "")
    src = source(edir, sid, "original.mkv",
                 streams, [], essence(maxAudioChannels=6, surround=True, maxVideoHeight=2160, videoBitDepth=10,
                                      hdr10Metadata=True, **tracks),
                 2700000, "2160p", "web", "hevc/main10/10bit/hdr10/3840x2160",
                 naming={"scheme": "unknown", "seasonNumber": 1, "episodeNumber": number,
                         "episodeEnd": last, "raw": token})
    # one file, several episodes: the holder's source lists them all, the holder first
    src["covers"] = [eid, *covers] if covers else []

    def sidecar(language, forced=False, sdh=False):
        """The copy the source folder keeps of the subtitle file that came with the original, under the
        name the library gives it, as source.json lists it."""
        name = f"subtitle-1.{language}{'.forced' if forced else ''}{'.sdh' if sdh else ''}.srt"
        data = write(os.path.join(edir, "sources", sid, name), b"1\n00:00:01,000 --> 00:00:02,000\nHallo\n"
                     if language == "de" else b"1\n00:00:01,000 --> 00:00:02,000\n[wind howling]\n")
        src["sidecars"].append({"file": f"sources/{sid}/{name}", "kind": "subtitle", "format": "srt",
                                "language": language, "forced": forced, "hearingImpaired": sdh,
                                "purpose": "forced" if forced else "sdh" if sdh else "dialogue",
                                "sizeBytes": len(data), "sha256": sha(data)})
        return name

    if kind == "kept":
        # one version, with the original beside its package
        primary = uid(eid, "version")
        original = place_original(os.path.join(edir, "versions", primary), src, f"Example Show, {token}")
        finish_source(edir, src)
        episode_version(edir, primary, uid(eid, "package"), sid, original, tracks, False,
                        VERSIONED, PACKAGED, "derived")
    elif kind == "platform":
        # the platform's: the version was established with its original beside its first package, so that
        # package is derived. It was re-packaged into a new folder, which keeps no original — the original
        # stays in the version that holds it — so the new package is canonical, and an event says which
        # one took over. A German subtitle file came with the original: the source folder keeps a copy of
        # it, and the second package made a subtitle of it. Its picture carries closed captions, an A53
        # cc_data with each picture as broadcast sends them, which its caption windows showed (the probe
        # beside the record says nothing of them): the deletion gate keeps an original that has them, so it
        # stays in the first folder, though the platform deletes an original once its package is recorded.
        copy = sidecar("de")
        src["streams"][0].update(closedCaptions=True, **picture_read(2700.0, counted=True))
        src["essence"].update(closedCaptions=True, closedCaptionsKnown=True)
        old, old_pkg = uid(eid, "version", "first"), uid(eid, "package", "first")
        primary, new_pkg = uid(eid, "version", "repackaged"), uid(eid, "package", "repackaged")
        original = place_original(os.path.join(edir, "versions", old), src, f"Example Show, {token}")
        finish_source(edir, src)
        episode_version(edir, old, old_pkg, sid, original, tracks, False, VERSIONED, PACKAGED, "derived")
        episode_version(edir, primary, new_pkg, sid, None, tracks, True, REPACKAGED, REPACKAGED, "canonical",
                        platform=copy)
        event(edir, SUPERSEDED, "package-superseded", by="packager example", versionId=old,
              packageId=old_pkg, supersededBy={"versionId": primary, "packageId": new_pkg},
              reason="re-packaged with a second rung")
    else:
        # taken in before anything packaged it: the version is its record and its original alone — no
        # package, no checksums, no .complete — until its first package is added to it. An English SDH
        # subtitle file came with the original, and the source folder keeps a copy of it.
        sidecar("en", sdh=True)
        primary = uid(eid, "version")
        vdir = os.path.join(edir, "versions", primary)
        original = place_original(vdir, src, f"Example Show, {token}")
        finish_source(edir, src)
        version_record(vdir, primary,
                       {"kind": "unknown", "label": None, "decidedBy": "inferred", "decidedAt": TAKEN_IN, "evidence": []},
                       {"colour": "colour", "dynamicRange": "hdr10", "stereo3d": "none", "aspectRatio": "16:9"},
                       2700000, [sid], [original], created=TAKEN_IN)
    return primary


def episode_item(sdir, series_id, eid, number, title, overview, numbering, kind, covers=(), holder=None):
    """One episode folder: identity, projection, one original and the versions made from it, as kind says
    (episode_media) — or, when kind is covered, none of them. A covered episode has no file of its own:
    the holder's holds it, and holder is (the holder's id, the version it plays), the decisions the
    projection names. Its folder is its record and its projection alone, with a title, an overview and
    a still of its own. Returns the version that plays when the viewer does not choose."""
    edir = os.path.join(sdir, "episodes", eid)
    item_record(edir, {
        "schema": "zaentrum.library.item/2", "itemId": eid, "type": "episode", "title": title,
        "externalIds": {}, "createdAt": CREATED, "createdBy": "ingest example",
        "seriesId": series_id, "seasonNumber": 1, "episodeNumber": number, "episodeCode": f"S01E{number:02d}",
    })
    primary = holder[1] if kind == "covered" else episode_media(edir, eid, number, kind, covers)
    aired = datetime.date(2024, 1, 9) + datetime.timedelta(days=7 * number)
    write(os.path.join(edir, "metadata.json"), {
        "schema": "zaentrum.library.metadata/2", "itemId": eid, "type": "episode",
        "asOf": PROJECTED, "projectedBy": "catalog example", "databaseUpdatedAt": ROW_UPDATED, "externalIds": {},
        "titles": {"primary": title, "original": None, "sort": title.lower(), "qualifier": None,
                   "localized": {"en": {"title": title, "sortTitle": title.lower(), "tagline": None,
                                        "overview": overview}}},
        "genres": [], "tags": [], "rating": None, "credits": [],
        "episode": {"airDate": aired.isoformat()},
        "library": {
            "primaryVersionId": primary,
            **({"coveredBy": holder[0]} if kind == "covered" else {}),
            "match": {"status": "unmatched", "decidedBy": "inferred", "decidedAt": PROJECTED,
                      "confidence": 0.2, "evidence": [{"signal": "filename", "value": f"S01E{number:02d}"}]},
            "reference": {"runtimeMs": 2700000, "runtimeSource": "manual"},
            "numbering": numbering,
        },
        "images": [image(edir, "still", jpeg(f"still s01e{number:02d}"), "image/jpeg")],
        "curation": {"metadataLocked": False, "lockedFields": [], "notes": None},
        "fieldOrigins": {"titles.primary": "manual", "episode.airDate": "manual", "images": "manual"},
    })
    return primary


def series():
    """Example Show: one season, four episodes, in two orderings — aired, and a disc ordering that
    runs the double episode first, the second and the third, then the first. Nothing lists the
    episodes: the folders are the list, and each episode records its own place in each ordering."""
    sid = uid("series", "example-show-us")
    sdir = os.path.join(ROOT, "series", sid[:2], sid)
    ep1, ep2, ep3, ep4 = uid(sid, "S01E01"), uid(sid, "S01E02"), uid(sid, "S01E03"), uid(sid, "S01E04")
    item_record(sdir, {
        "schema": "zaentrum.library.item/2", "itemId": sid, "type": "series", "title": "Example Show",
        "externalIds": {}, "createdAt": CREATED, "createdBy": "ingest example",
    })
    write(os.path.join(sdir, "metadata.json"), {
        "schema": "zaentrum.library.metadata/2", "itemId": sid, "type": "series",
        "asOf": PROJECTED, "projectedBy": "catalog example", "databaseUpdatedAt": ROW_UPDATED, "externalIds": {},
        "titles": {"primary": "Example Show", "original": None, "sort": "example show", "qualifier": "US",
                   "localized": {"en": {"title": "Example Show", "sortTitle": "example show", "tagline": None,
                                        "overview": "A fictional series used to illustrate the library layout."}}},
        "genres": ["Drama"], "tags": [], "rating": None, "contentRating": None,
        # A credit is one person in one role, listed by role in the order a reader shows them: the
        # lead, with the character she plays and how many episodes she is in; the creator, of whom
        # the source says nothing more; and the same person as a writer, two jobs in one credit.
        "credits": [credit("mara-example", "Mara Example", "actor", character="Captain Example", episodeCount=8),
                    credit("noor-example", "Noor Example", "creator"),
                    credit("noor-example", "Noor Example", "writer", job="Story, Teleplay", episodeCount=3)],
        "series": {"status": "returning", "firstAirDate": "2024-01-10", "lastAirDate": "2024-03-06",
                   "network": None,
                   "seasons": [{"number": 1, "tmdbSeason": None, "name": "Season 1",
                                "overview": "The first season.", "airDate": "2024-01-10",
                                "episodeCountReference": 8}]},
        "library": {
            "match": {"status": "unmatched", "decidedBy": "inferred", "decidedAt": PROJECTED,
                      "confidence": 0.2,
                      "evidence": [{"signal": "folder-name", "value": "Example Show (US)"}]},
            # The decision is which ordering a viewer sees; the orderings themselves are the
            # episodes' own numbering, so adding an episode never rewrites this file's list of them.
            "defaultOrdering": "aired",
        },
        # one primary poster for the series itself, and one for its season, which stands for the season
        "images": [image(sdir, "poster", jpeg("series poster"), "image/jpeg", primary=True, season=None),
                   image(sdir, "poster", jpeg("season 1 poster"), "image/jpeg", primary=True, season=1)],
        "curation": {"metadataLocked": False, "lockedFields": [], "notes": None},
        "fieldOrigins": {"titles.primary": "manual", "titles.qualifier": "filename", "series": "manual",
                         "credits": "manual", "images": "manual"},
    })
    # Bonus material of the series sits in the series' own folder, never in an episode's, and may
    # name the season it belongs to. This one keeps only its original, so its checksums, written
    # last, are what say it is finished; the projection decides nothing about it, so it is shown in
    # the order the extras were taken in.
    extra(sdir, uid(sid, "extra", "behind-the-scenes", "season-1"), "behind-the-scenes",
          "Behind the Scenes of Season 1", 1260000,
          [video(0, "h264", 1920, 1080), audio(1, "aac", 2, "stereo")], essence(maxVideoHeight=1080),
          "h264/high/8bit/sdr/1920x1080", season=1)
    episode_item(sdir, sid, ep1, 1, "Pilot", "The first episode.",
                 {"aired": {"season": 1, "episode": 1, "episodeEnd": None},
                  "dvd": {"season": 1, "episode": 3, "episodeEnd": None}}, kind="kept")
    # A double episode, one file never split: the second episode holds it and its place ends where the
    # third's is, in each ordering; the third has a folder of its own and nothing in it but its record
    # and its projection, which names the second as the holder of its file and plays the second's version.
    crosswind = episode_item(sdir, sid, ep2, 2, "Crosswind", "The second episode, and the third on one file.",
                             {"aired": {"season": 1, "episode": 2, "episodeEnd": 3},
                              "dvd": {"season": 1, "episode": 1, "episodeEnd": 2}}, kind="platform", covers=(ep3,))
    episode_item(sdir, sid, ep3, 3, "Headwind", "The third episode, the second half of the second's file.",
                 {"aired": {"season": 1, "episode": 3, "episodeEnd": None},
                  "dvd": {"season": 1, "episode": 2, "episodeEnd": None}}, kind="covered", holder=(ep2, crosswind))
    episode_item(sdir, sid, ep4, 4, "Tailwind", "The fourth episode.",
                 {"aired": {"season": 1, "episode": 4, "episodeEnd": None},
                  "dvd": {"season": 1, "episode": 4, "episodeEnd": None}}, kind="taken in")


def person(pid, portraits=(), **fields):
    """people/<aa>/<personId>/person.json and the images beside it: a projection, like metadata.json.
    Nothing lists the person's credits — those are the items' own credits, by personId. The first
    portrait is the primary one, and a person picked it; portraits adds more, each a (label, origin)."""
    pdir = os.path.join(ROOT, "people", pid[:2], pid)
    images = [image(pdir, "profile", jpeg(f"profile {fields['name']}"), "image/jpeg", folder="", primary=True)] + \
             [image(pdir, "profile", jpeg(label), "image/jpeg", folder="", **origin) for label, origin in portraits]
    doc = {"schema": "zaentrum.library.person/2", "personId": pid, "asOf": PROJECTED, "projectedBy": "catalog example",
           "databaseUpdatedAt": ROW_UPDATED, **({"sources": fields.pop("sources")} if "sources" in fields else {}),
           "name": fields.pop("name"), "sortName": None, "alsoKnownAs": [], "birthDate": None, "deathDate": None,
           "birthPlace": None, "knownForDepartment": None, "biography": {}, "externalIds": {}, "images": images,
           "curation": {"metadataLocked": False, "lockedFields": [], "notes": None},
           "fieldOrigins": {"name": "manual", "images": "manual"}}
    doc.update(fields)
    write(os.path.join(pdir, "person.json"), doc)


def people():
    """The people the items credit. The director is a real person, so his record holds only what is
    known about him and no reference id is made up; the series' creator is fictional, one record for
    the two credits she has; the series' lead is fictional and fills every field a person record has,
    a biography in two languages and a person's lock among them, and when the example database last
    took her from the reference source. Their reference ids stay empty all the same: a made-up one
    would be some real person's."""
    person(uid("person", "ian-hubert"), name="Ian Hubert", sortName="Hubert, Ian",
           biography={"en": "Director of the open movie Tears of Steel (2012)."},
           fieldOrigins={"name": "manual", "sortName": "manual", "biography": "manual", "images": "manual"})
    person(uid("person", "noor-example"), name="Noor Example", sortName="Example, Noor", knownForDepartment="Writing",
           biography={"en": "A fictional writer who created Example Show and wrote three of its episodes."},
           fieldOrigins={"name": "manual", "sortName": "manual", "knownForDepartment": "manual", "biography": "manual",
                         "images": "manual"})
    # Her primary portrait is one a person picked; the reference source's own is kept beside it, so a
    # refresh can tell the source replacing its portrait from the person's choice, which it leaves be.
    person(uid("person", "mara-example"), name="Mara Example", sortName="Example, Mara",
           portraits=[("profile Mara Example, from the reference source",
                       {"source": "tmdb", "ref": "/example-profile-mara.jpg", "fetched": TMDB_FETCHED})],
           sources={"tmdb": {"fetchedAt": TMDB_FETCHED, "changedAt": TMDB_CHANGED}},
           alsoKnownAs=["M. Example"], birthDate="1985-04", birthPlace="Example City", knownForDepartment="Acting",
           biography={"en": "A fictional actor who plays the lead in Example Show.",
                      "de": "Eine erfundene Schauspielerin, die in Example Show die Hauptrolle spielt."},
           curation={"metadataLocked": False, "lockedFields": ["biography"], "notes": "biography written by hand"},
           fieldOrigins={"name": "manual", "sortName": "manual", "alsoKnownAs": "manual", "birthDate": "manual",
                         "birthPlace": "manual", "knownForDepartment": "tmdb", "biography": "manual",
                         "images": "manual"})


def main():
    if os.path.isdir(ROOT):
        shutil.rmtree(ROOT)
    movie()
    series()
    people()
    print("examples written to", os.path.normpath(ROOT))


if __name__ == "__main__":
    main()
