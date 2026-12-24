#!/usr/bin/env python3
"""Read a v2 library tree and produce the catalog contents it implies.

Usage:
  library-v2-rebuild.py LIBRARY [--out rows.json] [--compare CATALOG.json [--subset] [--arrivals-root DIR]]
                        [--shard aa] [--text-language LANG] [--ignore-fields a,b,c] [--leave-out FILE]

The database is the working copy and this tree is the record that can rebuild it. This reads the
records, applies the item's events in the order they happened, and writes the rows a catalog would
hold: the items and their texts, the images, the credits — each person's role, the job in the
source's own words, the character, the billing order and a series' episode count, under the names
the export gives them — the chapters and segments, one playback asset per package and one per
original that is still there, the subtitles the package carries — none of them a default, which is
behaviour (below) — and the people under people/ with their biographies, dates, reference ids and
portraits — which one is primary, and the path TMDB lists each under — and for every row the state
of the database row its projection reflects (modifiedAt, from databaseUpdatedAt) and when TMDB was
last asked (tmdbFetchedAt, tmdbChangedAt, from sources). It needs no network and no other service,
it can run against a copy, and running it twice gives the same answer.

The bonus material beside a movie or series becomes rows of its own, under extras in the rows
JSON: kind, title, language, runtime and season as extra.json recorded them, the order, hidden
flag and label the item's metadata.json decided, and the original and package to play, in the shape
an item's playback rows have, listed in the order a viewer sees them. Only a finished extra counts —
a packaged one by its .complete, one that keeps only its original by its checksums file. An extra
whose origin names a link that metadata.json's videos[] lists gives that link its localPath back:
the original it keeps. The catalog has no table for extras yet, so they are in the rows JSON only,
and --compare counts them without comparing them.

A file that holds several episodes is its holder's, and the rows say so the way the catalog does: an
episode another episode's source covers (source.json covers, the holder first) is covered by that
holder, its row's coveredBy the holder's id, and every other row's is null. The record restores the
link — the source is written once, and says what the file holds — and the covered episode's own
projection (library.coveredBy) only where the holder's file has no source recorded yet, so that no
record contradicts it. A covered episode has no playback rows of its own: it plays its holder's.

Applying events, earliest first:
  original-deleted    the originals it names are gone, so they are not playback assets any more,
                      and the version's package is the only copy of it — canonical whatever its
                      record says, with everything the package failed to carry permanently lost
  version-removed     the version is not part of the item: its folder is ignored altogether
  package-superseded  the package it names is not the one to use; the successor is
  extra-removed       the extra is not part of the item: its folder is ignored, and it has no row
  note                nothing

--compare reports both directions against a catalog export, and says which of three things each
difference about an item's existence is. Deleting an item is supposed to delete its folder; when a
writer missed that, the tree holds a record the database does not, and only the database's deletion
log (the export's top-level deletedItems: [{id, type, deletedAt, deletedBy}]) can say whether the
database lost the item or deleted it. An entry's type is the item's own — movie, series, episode — or
person, for a person the catalog deleted because no title credits them any more; an entry without a
type is an item's, as every entry of an export from before people were logged is, and one of a type
the format does not know proves nothing:

  orphan          on storage, not in the database, in the deletion log, and nothing in its folder
                  is newer than that deletion: the database deleted it, so the folder is safe to
                  remove (library-v2-sweep.py removes it). An episode whose series was deleted is an
                  orphan with it.
  lost            on storage and not in the database, but not in the log either — or in the log
                  while a record in the folder is newer than the deletion, because the id was
                  created again since: the database lost what the record still knows, restore it
  missing record  in the database, not on storage: the tree cannot restore it

"Nothing newer" is the newest moment any record in the folder states — item.json's createdAt and
migratedAt, metadata.json's asOf, the databaseUpdatedAt of the row it reflects and when its TMDB
data was fetched, every source's takenAt, version's and package's createdAt, event's at and extra's
createdAt, the episodes' too for a series — and a record that states none counts with its file's
modification time. An id that is both in the log and in the database is present: the item that
exists wins. deletedItems null (a catalog that keeps no log yet) or absent means there is no log, and
then nothing can be called deleted: every item only on storage is lost.

People are compared too. The database's people are the export's top-level people list when it
carries one, and otherwise everyone its items credit, by personId and name — all a catalog without
person records knows — and only the fields the export carries are compared: every field of the
people list there is, and of each portrait its bytes by their hash, kind, type, size, dimensions,
whether it is primary, the path TMDB lists it under and when it was fetched. A person only on
storage is an orphan when the deletion log names them as a person and nothing in their folder is
newer than that deletion — person.json's asOf, its databaseUpdatedAt and TMDB fetchedAt, each image's
fetchedAt, and the modification time of a file that states none — and an item record on storage that
still credits them is a note: its projection is stale, and the sweep keeps the person's folder until
no item record credits them. Otherwise a person only on storage is lost when an item on storage that
is lost, or that the database holds, credits them, and unreferenced — kept, not counted, and never
swept — when nothing the database holds credits them; so is one an untyped entry of an older export
names. A person the database holds is present, whatever the log says, and one it holds and the tree
does not is a missing record; with --subset only when an item on storage credits them.

Every row both sides hold is then judged by how fresh its projection is. A projection says which
state of its database row it reflects — databaseUpdatedAt, the row's modifiedAt when it was
projected — so against the export's modifiedAt, to the second, an item or a person is one of:

  stale projection  the row was modified after the state the projection reflects: the database
                    changed since. It is fixed by projecting again — library-v2-from-catalog.py
                    --projections-only does, touching no record — never by editing the file.
  projection ahead  the projection reflects a later state than the export holds: an export older
                    than the tree, or a database restored from before it.

A projection that does not say which state it reflects — one written before 2026-10-02 (f) — is
counted as of unknown freshness, and one whose row the export gives no modifiedAt is not judged.

Field by field it then reports where the rows both sides hold disagree, and marks the rows whose
projection is stale. It exits non-zero for a lost item or person, a missing record, a projection that
is stale or ahead and a field that disagrees — never for an orphan, an unreferenced person or an
unknown freshness alone — so it can gate a migration. An item row's tmdbFetchedAt and tmdbChangedAt,
and its coveredBy, and an image row's dimensions, primary flag and TMDB path, are compared where the
export carries them: an export from before them — from before the catalog linked covered episodes,
for coveredBy — makes no tree that has them differ. So are a credit's job,
character, billing order and episode count; a credit is matched by its person and role, so one whose
name or job changed is that credit changed, and namesakes in one role stay apart. An image row is
matched by its bytes and its kind, because one file can be several kinds — a backdrop that is the
poster is two rows, both given back — so an image of a kind the tree lacks is missing. A tree from
before credits were general is compared in every field the export carries: where the database knows
a value the tree lacks, the difference reads storage None — the database knowing more, which
projecting again fixes — and a value the database does not know either is no difference.

Fields that cannot agree by construction are ignored by default (--ignore-fields):
  id     a database key, not a fact about the item
  path   the bytes moved into the version folder, so the database's old paths are stale
  hash   never filled by either side
Ignoring modifiedAt leaves the freshness of every projection unjudged.
A trailer link's localPath is compared only for whether there is one, for the same reason: a
downloaded trailer moved into its extra's folder, under the name the library gives an original, so
whether the link has a local copy can be compared, and neither where it lives nor the name it came
with.

An item's chapters and segments are the database's as its projection holds them (metadata.json
marks), which follow every change of them; a projection written before it held them leaves the marks
of the version that plays, the ones it was made with. A text is compared as a record keeps it: on one
line where it is a line (a title, a name, a label, a chapter's title), without the whitespace around
it, none when nothing is left — the writers of records keep it so — so " Chapter 1" and "Chapter 1"
are one text, and an empty trailer title is none.

A person's tmdbFetchedAt and tmdbChangedAt are never compared either: when the catalog last asked its
source about a person, and the day of the change it last saw there, move every time it asks, and a
person no value of whom changed is not projected again — the row's modifiedAt does not move. A
database rebuilt from the tree asks again sooner, and has lost nothing.

A subtitle row's isDefault is never compared, whatever --ignore-fields says, and the rebuild writes
it false: which subtitle a viewer gets is behaviour — the player's rule, or a default a person
chose and the database keeps — which no record holds; a package's default is only what its playlist
says. A database rebuilt from the tree has lost the defaults people chose.

A subtitle attached to a title after its package completed — a file in the subs/ of the version it
was attached to, named by its bytes, attached-<sha256>.<language>[.forced][.sdh].vtt, which no
record lists — is a subtitle row of its own, rebuilt from what its name and its folder say: its
language, cased as a BCP 47 tag is (zh-Hans, pt-BR), its format, webvtt, whether it is for deaf and
hard-of-hearing viewers (isSdh), the version it follows (versionId) and its hash (sha256), and never
the default. A title whose file was taken in before anything packaged it has its subtitles attached
to that version, which has no package, and their rows are rebuilt the same way while no package of
the title plays: once one does, the catalog's attached subtitles are that version's, or carried over
to it. What no record holds is the catalog's alone, and the row leaves it empty: how it was
made (origin: source, provider, transcribed, translated or converted in the catalog, null here), the
label it was given, who attached it and when (attachedBy, attachedAt). A database rebuilt from the
tree tells an attached subtitle by its versionId and sha256, and has lost the rest. Every other
subtitle row says what the catalog says of a title's own: isSdh false, and none of the others.
--compare compares the attached rows apart, as attachedSubtitles — an export's row is one when its
file is named and placed as one, or it has an origin — matched by the version and the file's name,
in their format and language and, where the export carries them, isSdh, versionId and sha256; never
in what no record holds. The other subtitle rows are compared as they were, the fields the catalog
gained with attached subtitles only where the export carries them.

A styled subtitle's row says the script its package keeps beside the subtitle's file, as
katalog-manager keeps it (its migration 053): styledPath and styledFormat (ass), none of every other
subtitle row, and of a script whose path leaves the package. An item row's fontAssets are the fonts of
the package that plays, in their order: each by the name-based id katalog-manager gives it — of the
title, the version and its place — with its versionId, path, format (none for bytes that are none of
the formats), the names a script asks for it by, its place (ordinal, from 0) and the attachment it was
taken from (sourceStreamIndex); a font whose path leaves the package keeps its place empty. --compare
compares them only where the export carries them, the script's path only where paths are compared —
ignoring path ignores styledPath — and a font by its place.

--subset reports the rows only the database has without counting them, for a tree that was built
from part of a catalog.

--shard aa reads one shard of the tree — movies/aa/ and series/aa/, with their episodes, and the
people their items credit — which is what an export of that shard holds (psql -v shard=aa): a
catalog too large for one export is compared shard by shard.

The arrivals are not the record. A file waits there — in <root>/.work/incoming on the platform — until
the first record of its title is made: an original until its version folder takes it in, a subtitle
file that came with it until the original is deleted, an extra's original until its package is
recorded. The export's rows of the files there are no rows the tree can give back: --arrivals-root
names that folder, and the asset and subtitle rows of files under it are not compared. Neither is
ever the row of an original that was retired (kind original). An original in its version folder is
the record, and its row is compared. A subtitle the package made from a sidecar is the catalog's row
of that sidecar while the original is there — the row at the arrivals, not compared — and the
rebuild gives it no row of its own until an event deletes the original, from whichever version folder
kept it; then it is a row of the package's subtitle in the sidecar's language, and a sidecar nothing
was made from is a row of the copy its source folder keeps.
"""
import argparse, base64, datetime, glob, hashlib, json, os, re, sys, uuid

NS = uuid.uuid5(uuid.NAMESPACE_URL, "https://zaentrum.github.io/schemas/library")
OS_ARTEFACTS = re.compile(r"^(\.DS_Store|\._.*|Thumbs\.db|desktop\.ini|@eaDir|\.@__thumb|#recycle|\.AppleDouble)$")
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


# ==== the deletion gate, shared ====
# From here to the end of this block the text is the same, byte for byte, in tools/libv2_records.py,
# tools/validate-library-v2.py and tools/library-v2-rebuild.py: every reader computes the gate with it, and
# test-library-v2-tools.py holds the three copies equal. It needs nothing but the modules json and re.
#
# A picture's closed captions are read in windows, by ONE plan for every reader: library/v2/caption-windows.json,
# whose bytes are CAPTION_PLAN_JSON here, held to the file by test-library-v2-tools.py and to its pinned sha256
# by every repository that vendors it. It is data the code checks itself against, not configuration: nothing
# reads it at run time from a path a setting could change. The plan's span is what the gate knows without
# reading (plan_of: the stored probe's picture start_time + duration); the start, then 10, 30, 50, 70 and 90 %
# of it, each but the start at most CAPTION_TAIL_S short of its end (plan_places), CAPTION_PACKETS packets
# each, at least CAPTION_MIN_FRAMES of them decoded (half, and 24 at least), each starting at its place by
# the plan's slack (window_lands: max(10 s, gop + 0.5 s), up to 30 s before it where no keyframe lies between,
# of a gop of 0 within the tolerance alone). A read whose span is not the plan's within the tolerance
# (caption_tolerance: a frame step and 0.5 s) tells nothing. Where two places lie closer than a window reaches (plan_short), the picture is read
# whole (a window that says so, whole, and counts its packets), and tells none only where every packet of it
# was decoded (windows_tell_none). Windows are samples: they never tell none alone. None is told only where a scan
# of every packet of the picture (the plan's scan: captionScan of a record, scan of a deletion's captionsRead),
# asked for when a deletion is considered, tells none beside them (read_tells_none); a read without one is not known.
CAPTION_PLAN_JSON = r'''{
  "schema": "zaentrum.library.caption-windows/2",
  "note": "The plan every reader of an original's closed captions reads its windows by, and the data it checks itself against: not configuration. tools/libv2_records.py carries these bytes in its code and its tests hold them to this file; every other reader vendors this file, pinned by its sha256, and a copy that differs fails its build. No installation edits it, and nothing reads it from a path a setting could change.",
  "start": true,
  "at": [0.1, 0.3, 0.5, 0.7, 0.9],
  "minRate": 1,
  "endTolerance": {"frameSteps": 1, "s": 0.5, "words": "frameStep + 0.5: one frame step of the picture plus 0.5 s, the same on every side: both the start and the end of a read's measured span, and both the first frame and the end of a whole read, lie within it of the plan's span"},
  "tailS": 30,
  "packets": 48,
  "minFrames": 24,
  "packetsShare": 0.5,
  "gopPackets": 1200,
  "placeSlack": {"s": 10, "gopPlus": 0.5, "backS": 30, "words": "a window's first frame lies within max(10 s, gop + 0.5 s) of its place, before or after it; or up to backS before it where the packets from its seek show no keyframe between its first frame and its place (keyframeBefore); of a gop of 0 a window counts only at its own place, within endTolerance"},
  "shortReach": {"packets": 48, "gop": true, "s": 0.5, "words": "packets x frameStep + gop + 0.5"},
  "wholeLeadingMax": 16,
  "again": {"gop": true, "words": "a window that decoded fewer frames than it needs (packetsShare, minFrames) is read once more, packets and the packets of a gop (gop / frameStep) from the same place, the start's from the file's first packet: in a transport stream a seek lands between two keyframes, and a decoder gives nothing before the next. What the second read decoded is the window where it is more; it counts by the same rules"},
  "soundTail": {"maxS": 10, "frameSteps": 1, "words": "where the stored probe is Matroska and gives the picture no duration, its picture may end up to maxS before the file: where every tag of the picture that starts DURATION is a time h:mm:ss.f, the longest of them is where it ends, that is more than endTolerance and at most maxS before the file's end, and a sound's own such tag ends within endTolerance of the file's end. The scan of its packets then ends within frameSteps of that tag, to a millisecond, not within endTolerance: a tag that is short would else let a package be short by as much again. Any other picture ends where the file does, and is held where it doesn't; so is one that runs on past such a tag, or starts late in a file whose tags count from its own start"},
  "bounds": {"threads": 1, "addressSpaceMiB": 1280, "cpuS": 600, "timeoutS": 180},
  "scan": {
    "form": 5,
    "codecs": {"h264": "sei", "hevc": "sei", "av1": "t35", "mpeg1video": "userData", "mpeg2video": "userData"},
    "signatures": {"t35": ["b500314741393403", "b500314741393404", "b500314741393405"], "sei": ["b500314741393403", "b500314741393404", "b500314741393405", "04..b5002f03"], "userData": ["000001b24741393403", "000001b2434301f8", "000001b20301", "000001b20381", "000001b20502", "000001b2bb02", "000001b29902", "000001b24741393404", "000001b24741393405", "000001b20209", "000001b20602", "000001b273522106"]},
    "hdr10plus": ["b5003c000104"],
    "firstFrame": [48, 480],
    "bounds": {"threads": 1, "addressSpaceMiB": 1280, "cpuS": 7200, "stallS": 120, "timeoutS": 21600},
    "words": {
      "read": "every packet of the picture, none decoded, from the file's first to its last - those before the first keyframe and those an MP4's edit list hides among them - searched for the signatures of its codec's kind (codecs), across the packets' borders too. A signature is bytes in hex, two digits a byte, and .. is one byte of any value. t35, A53 cc_data in an ITU-T T.35 message (country b5, provider 0031, GA94, type 3) as AV1 carries it, and beside it the two other kinds of line 21 data GA94 carries, additional EIA-608 data (type 4) and luma PAM data (type 5); sei, the same as H.264 and HEVC carry it, prefix or suffix, and DirecTV's message (country b5, provider 002f, type 3) behind its SEI payload type 04 and its size of one byte: the message's four bytes alone would be met by chance in every few GB, the five fixed ones in about one file in eleven of 100 GB, which is kept then without need; userData, A53, DVD, SCTE-20 and Dish Network (05 02) captions in an MPEG-1 or MPEG-2 picture's user data, every form a release of ffmpeg's decoder reads - an older one not the last, so a decoded window may show none of it -, and the forms it does not: the two ReplayTV recorders write (bb 02, 99 02), GA94 of types 4 and 5, and what other readers of captions know, Divicom's (02 09), DirecTV's (06 02) and a GXF file's line 21 packets (73 52 21 06). A picture of a codec that is not in codecs is not scanned, and is not known. The same packets, of every codec, are searched for HDR10+ (hdr10plus): SMPTE ST 2094-40 in an ITU-T T.35 message, country b5, provider 003c, code 0001, application 04. A scan of form 1 did not look for it, nor hash the file; one of form 2 said where what it read ends (endsAt) without a look at what lies among a Matroska file's attachments and cues, and one of form 3 without one at its tracks, its chapters and its tags' binaries, at what lies among an MP4's tables and at where they say its samples are, and at an AVI's index; one of form 4 did not say when its picture and its sounds start",
      "record": "{form, codec, complete, packets, span, captions, hdr10plus, sizeBytes, qh1, sha256, endsAt, chapters, firstFrame, subtitles, starts}: form, this form's number; codec, the codec the picture was read as; captions, whether a packet carries a signature, true being enough on its own however far the scan came; complete, whether it was read to its end without an error, a line on stderr or a bound hit, the file the same after it as before; packets and span, of a complete scan, how many packets it read and their first presentation time to the last one's end; sizeBytes and qh1, required of a complete scan, the size and the qh1 (sha256(first 64 KiB || last 64 KiB || uint64be(size)), as a source record's file.fixity writes it) of the file it read, both taken from the open file it read, before the first packet and again after the last, never from a path before or after: what binds the scan to the file; hdr10plus and sha256, required of a complete scan from form 2 on, whether a packet carries the signature of HDR10+, and the sha256 of every byte of the file, read from the same open file after the packets and before the last look at it: a qh1 is of the file's two ends alone; endsAt, where what the packets are of ends in the file, in bytes from its start, the file's size where nothing else is in it: a Matroska file's one segment, an MP4's one movie, each byte of whose data its tracks' tables name, counted once, an AVI's chunks, each with at most 64 KiB in parts no reader looks at (free boxes, void elements, junk, data no table names, what stands among an MP4's tables or behind their entries, a Matroska tag's binary, what is no entry of an AVI's index) and 1 MiB of metadata around the tables, a Matroska file with 1 MiB of cues at most and as many attached files and tracks as the probe lists, what lies beside those among its attachments being in a part no reader looks at; zeros, read as such, hold nothing and count for none, up to 16 MiB of them in a Matroska file's voids before its first cluster, room kept for an index, or behind an MP4's last box where its tables name no more than its data holds and nothing in it says that a part of it lies there; a transport stream's packets to the last byte, with at most 64 KiB of streams the probe does not list; left out where that can't be told; chapters, of a Matroska file, how many it holds, those of every edition, those in a chapter and those behind its clusters counted: a probe lists fewer of them, and the version's record keeps those the probe lists, so another number is a loss of its own (chapters), and so is none given; firstFrame, {primaries, transfer, matrix, sideData}, what the first decoded frame of the picture says of its light, its colours by ffprobe's names, null each where it says none, and the types of its side data: the frame of the first of as many packets as firstFrame's first number, or as its second where those give none, read from the same open file; subtitles, required of a complete scan from form 5 on, [{index, events}], one for each subtitle stream of the file, none where it has none: events, how many of its packets hold a line or a picture, counted in the second reader's read of the packets, null where they don't tell it (a transport stream's, one for a part of a picture; teletext, its pages over and over); and starts, required of one from form 5 on too, [{index, at, priming}], one for the picture and one for each sound of the file: at, when it starts, in seconds on the file's own timeline, to a thousandth: the picture at the presentation time of its first keyframe, a sound at that of its first packet; its decoding time where the container keeps no other (an AVI); null where no packet tells it; priming, how long the samples are that the sound's codec put in front of it, in seconds, to a thousandth, never counted in at: of a Matroska file the probe's initial_padding over its sample_rate, of an MP4 the first packet's skip_samples times the stream's time_base, the whole fraction, as they count in the track's timescale and not in the sample_rate, null where that is no fraction above 0, 0 of any other container, which has no word for them, and of the picture, null where that can't be told. One release of ffprobe takes them off a sound's start and another doesn't, but these are the same in all; the gate asks a package to be in step by both. at is taken from that same read of the packets, which passes over an MP4's edit lists, so of an MP4 from one more read of the first packets of each, as those lists have them: of pictures they hide, the first one behind them that is shown, null where more packets follow than were read and fewer than wholeLeadingMax of those read lie behind it. A probe reads the first few MB of a file alone, and may give a stream whose first packet lies behind them the start of another: no start_time of it says where a sound starts (soundStart). A probe may give the colours a container writes, and a stream may say others, or have HDR10 metadata no container lists: the wider range of the two counts; what one of them leaves open, naming no transfer but a sign of another range than SDR, is not known, unless the other names PQ or HLG; a transfer on no list in either, or PQ in one and HLG in the other, is not known whatever else is said; and a scan that doesn't say it leaves the range unknown (videoRange). The windows of a read name the file they were read of the same way, sizeBytes and qh1 beside them (a record's captionSizeBytes and captionQh1), taken from the open file before the first window and again after the last, and each counts its interlaced frames (interlacedFrames): windows that name no file, or leave a count out, tell nothing, and those of another file than the record's hold the original, whatever the scan beside them says. A source record keeps a scan only where it is complete or captions is true, and one of an older form whose captions is false counts as no scan",
      "none": "a scan tells none only where it can be read whole as record says, with no key but its own, its sizeBytes and its qh1 are both the source record's (file.sizeBytes, file.fixity.qh1; a record without either is one no scan speaks for), its sha256 is the record's where that gives one (file.fixity.sha256), its endsAt is its sizeBytes, its form is this one, its codec is in codecs and is the stored probe's picture's, it is complete, captions is false, packets is at least the number of pictures the container says it holds (the most any count of the stored probe's picture says, nb_frames or a tag that starts NUMBER_OF_FRAMES, each in digits alone; none given holds nothing, one that can't be read tells no none), packets x frameStep >= end - start - endTolerance, and both ends of its span lie within endTolerance of the plan's, the end within a frame step where the picture's own tag gave the plan's (soundTail)",
      "notSeen": "a scan that tells none tells it of these signatures and of nothing else. Closed captions it does not see, and no decoded window does either unless its decoder exports them: a T.35 message of another country, provider or identifier than those above, DirecTV's of 255 bytes or more, or one in an SEI message of another payload type (a user data unregistered one, type 5, among them); user data of an MPEG-1 or MPEG-2 picture that begins otherwise; captions in the picture itself, line 21 in its first lines or text burnt in; data a container keeps beside a packet and not in it (a Matroska block's additions); a part of the file its demuxer does not hand on (samples of a second description), but for what endsAt says; and anything in a stream that is encrypted. Streams of captions of their own, and heights that keep line 21, are the closed lists' to say. Nor does hdr10plus see what a container keeps beside a packet, or another maker's metadata of a scene's light, but what the first frame has of it. firstFrame is that one frame alone: a picture whose range or metadata change behind it says no more than its beginning",
      "when": "only when a deletion of the original is considered, never for every analysis: it reads every byte of the original. A read without a scan is one of windows alone, and is not read again to be safe: it is not known"
    }
  },
  "words": {
    "picture": "the stored probe's film: its one video stream that is no cover by the closed lists' rule, a cover being all of these - marked as an attachment (the attached_pic disposition as the number 1 or true, or both a filename and a mimetype tag, never one alone), of a cover's codec (mjpeg, png, bmp; its mimetype, where it has one, image/*, and never in the codec's stead), of at most one frame by every count it is given (nb_frames, a tag that starts NUMBER_OF_FRAMES), each in digits alone - a count that is there but can't be read is no cover's - and of no length of its own (no tag that starts DURATION) -, wherever a cover lies; any other video stream may be the picture: where none is, or two could each be it, there is no plan",
    "end": "the stored probe's picture start_time + duration; the format's start_time where the picture gives none; where it gives no duration, the record's container.durationMs, and the format's duration only where the record gives none; but for a Matroska file whose sound runs on after the picture, the end its own tag gives the picture (soundTail)",
    "frameStep": "one over the stored probe's picture avg_frame_rate, or its r_frame_rate only where avg_frame_rate is exactly the text 0/0, each a ratio num/den of digits alone (no space, sign or point): what the gate can know without reading; an avg_frame_rate that is missing or no such ratio gives no plan, with no fallback to r_frame_rate, and so does a stated rate below minRate frames a second (0/1 among them); without a plan the read is not known; no reader measures a frame step of its own, which the gate could not check",
    "wholeComplete": "packets - leading <= frames <= packets: leading the stream's own leading pictures, the packets before its first keyframe in decode order and the first gop's packets timed before that keyframe, at most wholeLeadingMax; a decoder that outputs the leading pictures too is complete as well; a read that gives no leading is not complete; every picture it decoded has a time; and its packets at frameStep cover the plan's span within endTolerance (packets x frameStep >= end - start - endTolerance)"
  },
  "rule": "The picture is the stored probe's film by the closed lists' cover rule (picture); where two streams could each be it there is no plan. The plan's span is what the gate knows without reading: from the stored probe's picture start_time (the format's where the picture gives none) to that plus its duration (where the picture gives none, the record's container.durationMs, and the format's duration only where the record gives none; of a Matroska file whose sound runs on, the end its tag gives the picture, soundTail); frameStep is one over the stored probe's picture avg_frame_rate, or its r_frame_rate only where avg_frame_rate is exactly 0/0 (frameStep); where avg_frame_rate is missing or no ratio, or the probe states a rate below minRate frames a second, there is no plan, and the read is not known. A number that is NaN or Infinity is no number stated. A read places six windows on it: the start, at the start itself, never capped by the tail; then each of at, at start + at x (end - start), at most tailS short of the end and never before the start - never half the span or any other share of it. A reader measures the end of the picture's last video packet, and the first frame of its start: a read whose measured span does not lie with both its start and its end within endTolerance of the plan's start and end fails, and tells nothing; it reports its span beside the file's length (duration), and a validator holds the span a read reports to its record's plan within endTolerance. gop is the longest run between two keyframes among the picture's first gopPackets packets, at frameStep, and 0 where they list fewer than two keyframes; a read reports it, and one whose gop is above gopPackets x frameStep is not known. Each window decodes packets packets from the keyframe its seek lands on, once more and further where they gave too few frames (again), and counts only where it decoded at least packetsShare of them and at least minFrames frames, and its first frame lies at its place by placeSlack. The six tell none only where all six are such windows, one at each place, none shows captions, and their spans, in the order of their places, are disjoint and rise: a file whose gop is 0 never tells none of windows that overlap or don't start at their own places. Where two of the places lie closer than shortReach (packets x frameStep + gop + 0.5 s), as on a span too short for six disjoint windows at most tailS short of its end, the read is the whole picture, every packet decoded: one window at 0, whole: true, with its frames, its packets and its leading pictures (leading) counted. It stands for the six, and tells none only where it is complete by wholeComplete - it decoded every packet but the stream's own leading pictures, the packets before its first keyframe in decode order and the first gop's packets timed before that keyframe, at most wholeLeadingMax, or those too -, none shows captions, and its first frame and its end lie within endTolerance of the plan's start and end. A record tells the two apart by their shape: six windows, or one whole window alone; a picture whose places lie closer than shortReach tells none by a whole read alone, and a whole read of a picture long enough for six windows is accepted too: it is the stronger proof. Every read, a window's, the keyframe listings, the end's and the short picture's whole read alike, runs under the same bounds, on every side: threads decoding threads, addressSpaceMiB of address space, cpuS of CPU time and timeoutS seconds of wall time for each read; a bound that is hit means not known, never none. The scan of every packet (scan) is not bound by these: it has bounds of its own. Windows are samples, and any decoded read shows only what its decoder exports: captions that lie only between two windows, before the first keyframe, after the last window or in an SEI the decoder does not export are not seen. So windows, or a whole read, that show captions are enough to say them, and never say none alone: none is told, of any codec, only where the read tells none as above and a scan of every packet of the picture tells none too (scan, none). Any other read is not known, and the original is kept."
}
'''
CAPTION_PLAN = json.loads(CAPTION_PLAN_JSON)
CAPTION_PACKETS = CAPTION_PLAN["packets"]
CAPTION_WINDOWS = (0.0, *CAPTION_PLAN["at"]) if CAPTION_PLAN["start"] else tuple(CAPTION_PLAN["at"])
CAPTION_TAIL_S = float(CAPTION_PLAN["tailS"])
CAPTION_GOP_PACKETS = CAPTION_PLAN["gopPackets"]
CAPTION_MIN_FRAMES = max(CAPTION_PLAN["minFrames"], -(-CAPTION_PACKETS * CAPTION_PLAN["packetsShare"] // 1))
CAPTION_BOUNDS = CAPTION_PLAN["bounds"]
CAPTION_SCAN = CAPTION_PLAN["scan"]
# The closed lists of how closed captions and fields are carried, kept the same as the analyzer's, by its
# names: the containers (CONTAINERS, ffprobe's format_name); the codecs of the film's picture (VIDEO_CODECS),
# of them those whose packets carry A53 the decoder does not export (SCANNED_CODECS: HEVC's suffix SEI); one
# film, beside attached pictures (an image the container marks as an attached file, of no length of its own:
# COVER_CODECS); streams of captions of their own (CAPTION_CODECS, CAPTION_TAGS); the subtitle streams
# (SUBTITLE_CODECS) and data streams (DATA_CODECS, DATA_TAGS) that carry none; audio and attachments of any
# kind; and no picture of an analog capture's height, whose blanking lines keep line 21 (VBI_HEIGHTS). A file
# with anything off them is one whose captions and fields can't be told (off_list, in the analyzer's offList
# names: container:flv, stream:data:bin_data, video-streams:2, codec:vc1, picture:vbi-lines), and the gate
# keeps it.
CONTAINERS = ("matroska,webm", "mov,mp4,m4a,3gp,3g2,mj2", "mpegts", "mpeg", "avi")
VIDEO_CODECS = ("h264", "hevc", "mpeg1video", "mpeg2video", "av1")
SCANNED_CODECS = ("hevc",)
COVER_CODECS = ("mjpeg", "png", "bmp")
CAPTION_CODECS = ("eia_608",)
CAPTION_TAGS = ("c608", "c708")
SUBTITLE_CODECS = ("subrip", "srt", "ass", "ssa", "webvtt", "mov_text", "text", "microdvd", "hdmv_pgs_subtitle",
                   "dvd_subtitle", "dvb_subtitle", "dvb_teletext")
DATA_CODECS = ("scte_35", "timed_id3", "epg")
DATA_TAGS = ("tmcd",)
# And an MP4's chapter track (chapter_track), by this rule, the same words in the analyzer, the record logic and
# the check made before an original is retired: a data stream is the file's chapter track, and on the list, only where all of these hold in
# the stored probe: the container is the MP4 family (mov,mp4,m4a,3gp,3g2,mj2); the stream is codec_type data,
# codec_name bin_data, codec_tag_string text; the file has chapters; the stream's sample count (nb_frames)
# equals the number of chapters; and it is the file's only such stream. A probe that lacks the tag or the
# count leaves it off the list. A package loses no chapters by it: they come from the catalog's marks, the
# build hands them to the packager, and the version keeps them.
CHAPTER_CONTAINER = "mov,mp4,m4a,3gp,3g2,mj2"
CHAPTER_CODEC, CHAPTER_TAG = "bin_data", "text"
VBI_HEIGHTS = (486, 512, 608)
# The one word, of a picture's field order (ffprobe's field_order) and of a scan's found, that says a picture
# is whole frames, as it is written. Every other — tt, bb, tb, bt, unknown, a word not known here, the same
# word written otherwise, and no field order at all, which is how ffprobe's JSON gives an unknown one — says
# it may be in fields.
WHOLE_FRAMES = "progressive"
# What an original carries that a package can fail to carry, in the terms an original-deleted event accepts.
# 'chapters' is not here (the version keeps the marks, not the file); 'closedCaptions' and 'interlaced' are
# the gate's own rules, which no event accepts (deletion_gate).
LOSS_FLAGS = ("surround", "losslessAudio", "objectAudio", "hdr10Metadata", "dolbyVision", "stereo3d",
              "imageSubtitles", "styledSubtitles", "fonts", "closedCaptions")
LOSS_COUNTS = ("maxAudioChannels", "maxVideoHeight", "videoBitDepth", "subtitleTracks",
               "commentaryTracks", "commentarySubtitles", "audioDescriptionTracks")
LOSS_LANGUAGES = ("audioLanguages", "subtitleLanguages", "sdhSubtitleLanguages", "forcedSubtitleLanguages")


# The largest count the gate reads: a signed 64-bit whole number's, as every reader in every language holds one.
GATE_COUNT_MAX = (1 << 63) - 1


def gate_dict(v):
    """v where it is an object, else an empty one: what a record gives in another shape says nothing."""
    return v if isinstance(v, dict) else {}


def gate_list(v):
    """v where it is a list, else an empty one."""
    return v if isinstance(v, list) else []


def gate_number(v):
    """v where it is a finite number (no boolean, no text, no NaN or infinity, no whole number too large for a
    float), as a float, else None: not stated."""
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return None
    try:
        v = float(v)
    except OverflowError:
        return None
    return v if v == v and abs(v) != float("inf") else None


def gate_digits(v):
    """A count as a probe states it - a whole number from 0 to GATE_COUNT_MAX, or the same written in digits
    alone - as an int, else None: "1e3", " 900", "+900", "0x384", "1_0", 9.0 and ["900"] are no counts."""
    try:
        return gate_count(int(v) if isinstance(v, str) and re.fullmatch(r"[0-9]+", v) else v)
    except ValueError:  # more digits than Python reads as a number
        return None


def gate_mark(v):
    """Whether a disposition marks a stream: the number 1 or true, nothing else ("1", "0" or 2 are no mark)."""
    return v is True or type(v) is int and v == 1


def gate_count(v, top=None):
    """v where it is a whole number from 0 to GATE_COUNT_MAX (to top, where given), else None."""
    if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= (GATE_COUNT_MAX if top is None else top):
        return None
    return v


def window_of(w):
    """One entry of a picture's or a read's caption windows as every reader reads it: (window, sound). sound: it
    is a window — an object whose at is a number from 0 to 1, start and end numbers, end not before start,
    frames a whole number from 0, captions a boolean (null too, of one that decoded no frame; never true of
    one), and interlacedFrames and repeatFrames, where it gives them, whole numbers from 0 to frames; a read of
    the whole picture (whole true) at 0, its packets (packets) a whole number from frames, its leading pictures
    (leading), where it gives them, a whole number from 0 to wholeLeadingMax; keyframeBefore, where
    it gives it, a boolean (the packets from its seek show no keyframe between its first frame and its place).
    window: the window as
    a record keeps it; of an entry that is no window, a failed one (frames 0, captions false, at its fraction
    where it has one), never left out."""
    d = w if isinstance(w, dict) else {}
    at, start, end = gate_number(d.get("at")), gate_number(d.get("start")), gate_number(d.get("end"))
    frames, captions = gate_count(d.get("frames")), d.get("captions")
    counts = {k: d[k] for k in ("interlacedFrames", "repeatFrames") if k in d}
    whole = {k: d[k] for k in ("whole", "packets", "leading") if k in d}
    keyed = {"keyframeBefore": True} if d.get("keyframeBefore") is True else {}
    sound = (isinstance(w, dict) and at is not None and 0 <= at <= 1 and start is not None and end is not None
             and end >= start and frames is not None
             and (isinstance(captions, bool) and not (frames == 0 and captions) or captions is None and frames == 0)
             and all(gate_count(v, frames) is not None for v in counts.values())
             and ("keyframeBefore" not in d or isinstance(d["keyframeBefore"], bool))
             and (not whole or whole.get("whole") is True and at == 0 and gate_count(whole.get("packets")) is not None
                  and whole["packets"] >= frames
                  and ("leading" not in whole or gate_count(whole["leading"], CAPTION_PLAN["wholeLeadingMax"]) is not None)))
    if not sound:
        a = at if at is not None and 0 <= at <= 1 else 0.0
        p = start if start is not None else 0.0
        return {"at": round(a, 3), "start": round(p, 3), "end": round(p, 3), "frames": 0, "captions": False}, False
    return ({"at": round(at, 3), "start": round(start, 3), "end": round(end, 3), "frames": frames,
             "captions": captions is True, **counts, **whole, **keyed}, True)


def caption_windows_of(windows):
    """The caption windows a manifest, a reading or a record gives, as a record keeps them (window_of), in their
    order, every entry: one that is no window is a failed one. None for anything that is no list."""
    return [window_of(w)[0] for w in windows] if isinstance(windows, list) else None


def windows_show(windows):
    """Whether a window of windows (as given) is one that decoded frames and shows captions."""
    return isinstance(windows, list) and any(s and w["captions"] for w, s in map(window_of, windows))


def gate_seconds(v):
    """A time or a length as ffprobe gives one ('12.345000') or a record keeps one (a number), as seconds, or
    None."""
    if isinstance(v, bool):
        return None
    try:
        t = float(v)
    except (TypeError, ValueError, OverflowError):
        return None
    return t if t == t and abs(t) != float("inf") else None


def frame_step_of(stream):
    """One over the frame rate of a probe's picture stream (the plan's frameStep), in seconds: its avg_frame_rate,
    or its r_frame_rate only where avg_frame_rate is exactly "0/0", each a ratio 'num/den' of digits alone (no
    space, sign or point). None - no plan - where the rate it takes is no such ratio, or below minRate frames a
    second (one a second, 0/1 among them: a slower one would stretch the tolerance past any window). An
    avg_frame_rate that is missing or no ratio gives none, and so does a slow one: r_frame_rate stands in for
    "0/0" alone."""
    ratio = lambda v: re.fullmatch(r"([0-9]+)/([0-9]+)", v) if isinstance(v, str) else None
    avg = gate_dict(stream).get("avg_frame_rate")
    m = ratio(gate_dict(stream).get("r_frame_rate")) if avg == "0/0" else ratio(avg)
    try:
        num, den = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        step = den / num if num > 0 and den > 0 else None
    except (ValueError, OverflowError):  # digits past what a number holds, or a step too large for a float
        return None
    return step if step is not None and 0 < step <= 1 / CAPTION_PLAN["minRate"] else None


def sha256_told(told, key="sha256"):
    """The sha256 a record names by key, None where it gives none that can be one."""
    value = gate_dict(told).get(key)
    return value if isinstance(value, str) and re.fullmatch(r"sha256:[0-9a-f]{64}", value) else None


def file_told(read):
    """(size, qh1) of the file a scan or a read-through read ({sizeBytes, qh1}), each None where it gives none a file
    can have."""
    return gate_count(gate_dict(read).get("sizeBytes")), sha256_told(read, "qh1")


def file_recorded(file):
    """(size, qh1) of the file block of a source record (file: {sizeBytes, fixity: {qh1}}), each None where it gives none
    a file can have. A qh1 anywhere else in it is none: a source record's fixity says it."""
    return gate_count(gate_dict(file).get("sizeBytes")), sha256_told(gate_dict(file).get("fixity"), "qh1")


def frame_counts(st):
    """Every count of its frames a probe's stream is given - nb_frames, a tag that starts NUMBER_OF_FRAMES, in any
    case -, each a whole number in digits alone (gate_digits), None where one is there but can't be read."""
    return ([gate_digits(st["nb_frames"])] if "nb_frames" in st else []) \
        + [gate_digits(v) for k, v in gate_dict(st.get("tags")).items() if str(k).lower().startswith("number_of_frames")]


def plan_of(probe, duration_ms=None, file=None):
    """The plan's span of the picture of a stored probe, as the gate knows it without reading: {start, end, told, step,
    codec, index, file, sha256, pictures}, told whether its own tag gave the end (picture_ends), codec its picture's
    codec_name, index its stream's, file the size and the qh1 of the
    record's file (its file block, file: file_recorded), sha256 what its fixity gives for one, in a list, empty where
    it gives none, and pictures how many pictures the container says it holds - the
    most any of its counts says (frame_counts), 0 where it gives none, None where one of them can't be read -, what a
    scan of its packets (scan_tells_none) and a read-through of its frames (frames_proven) are held to; start its picture's start_time (the format's where the picture gives none), end that plus its duration -
    where the picture gives none, the record's container.durationMs (duration_ms), and the format's duration
    only where the record gives none; or the end its own tag gives it, where the sound of a Matroska file runs on after
    it (picture_ends) -, step its frame step (frame_step_of); its picture the probe's film
    (film_of). None where the probe is no probe, has no film or more than one, or gives no start, length or
    frame rate: where the probe states no rate there is no plan,
    and no reader measures one of its own, which the gate could not check."""
    if not isinstance(probe, dict) or not isinstance(probe.get("streams"), list):
        return None
    fmt = gate_dict(probe.get("format"))
    picture = film_of(probe)
    if picture is None:
        return None
    start = gate_seconds(picture.get("start_time"))
    if start is None:
        start = gate_seconds(fmt.get("start_time"))
    length = gate_seconds(picture.get("duration"))
    if length is None or length <= 0:
        ms = gate_number(duration_ms)
        length = ms / 1000 if ms is not None and ms > 0 else gate_seconds(fmt.get("duration"))
    step = frame_step_of(picture)
    if start is None or length is None or length <= 0 or step is None:
        return None
    end = start + length
    told = picture_ends(probe, picture, end, step)
    counts = frame_counts(picture)
    return {"start": start, "end": end if told is None else told, "told": told is not None, "step": step,
            "codec": picture.get("codec_name"), "index": gate_count(picture.get("index")), "file": file_recorded(file),
            "sha256": [v for k, v in gate_dict(gate_dict(file).get("fixity")).items() if k == "sha256"],
            "pictures": None if None in counts else max(counts, default=0)}


def tag_end(st):
    """The end Matroska's tags give a stream of a probe, in seconds from the start of the file: the longest of its tags
    that start DURATION, each a time h:mm:ss.f as a text; None where it has none, or one that is no such time."""
    ends = []
    for k, v in gate_dict(st.get("tags")).items():
        if str(k).upper().startswith("DURATION"):
            m = re.fullmatch(r"([0-9]{1,6}):([0-5][0-9]):([0-5][0-9](?:\.[0-9]{1,12})?)", v) if isinstance(v, str) else None
            ends.append(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else None)
    return None if None in ends else max(ends, default=None)


def picture_ends(probe, picture, end, step):
    """Where the picture of a Matroska file ends whose sound runs on after it, in seconds, or None where that isn't told
    and the picture ends where the file does (end, seconds; the plan's soundTail): Matroska gives a stream no
    duration, so the file's is all a probe says of it but for a tag. The picture has no duration of its own, its tags
    say that it ends before the file, by more than the tolerance (caption_tolerance: within it the file's end does as
    well, and a tag that is short would be one more tolerance a package may lack) and by soundTail's maxS at most, and a
    sound's own tag says that it is the sound that ends there, within the tolerance. That the picture does end where the
    tag says, the reads of the file bear out: the scan of every packet ends within one frame step of it
    (scan_tells_none), the read-through of every frame and the windows are held to the plan's end, and a file cut off, or
    one with a hole in it, holds less than its tags say."""
    if gate_dict(probe.get("format")).get("format_name") != CONTAINERS[0] or gate_seconds(picture.get("duration")) is not None:
        return None
    told, slack = tag_end(picture), caption_tolerance({"step": step})
    if told is None or told <= 0 or not slack < end - told <= CAPTION_PLAN["soundTail"]["maxS"]:
        return None
    sounds = [tag_end(x) for x in probe["streams"] if isinstance(x, dict) and x.get("codec_type") == "audio"]
    return told if any(x is not None and abs(x - end) <= slack for x in sounds) else None


def film_of(probe):
    """The film of a probe: its one video stream that is no cover by the closed lists' rule (attached_picture:
    the attachment marks, an image, no length of its own), wherever a cover lies among its streams; None where
    there is none, or where two streams could each be it."""
    films = [x for x in gate_list(gate_dict(probe).get("streams")) if isinstance(x, dict)
             and x.get("codec_type") == "video" and not attached_picture(x)]
    return films[0] if len(films) == 1 else None


def caption_tolerance(plan):
    """How far a read's span may lie from the plan's, at either end, and a window's first frame after its place:
    the plan's endTolerance, a frame step and 0.5 s."""
    t = CAPTION_PLAN["endTolerance"]
    return t["frameSteps"] * plan["step"] + t["s"]


def window_lands(start, place, gop, plan, keyed=False):
    """Whether a window whose first frame is at start lies at its place (seconds) by the plan's slack
    (placeSlack): within max(10 s, gop + 0.5 s) of it, before or after; or up to 30 s before it where the packets
    from its seek show no keyframe between its first frame and its place (keyed, its keyframeBefore). Of a gop
    of 0 - fewer than two keyframes listed - only at its own place, within the tolerance (caption_tolerance)."""
    if not gop:
        return abs(start - place) <= caption_tolerance(plan)
    slack = CAPTION_PLAN["placeSlack"]
    return abs(start - place) <= max(slack["s"], gop + slack["gopPlus"]) \
        or keyed is True and place - slack["backS"] <= start <= place


def plan_places(plan):
    """Where the plan's windows lie on the plan's span (plan_of), in seconds, one for each of CAPTION_WINDOWS:
    the start at the start itself, never capped by the tail; each other at start + at x (end - start), at most
    CAPTION_TAIL_S short of the end and never before the start."""
    start, end = plan["start"], plan["end"]
    return [start if at == 0 else max(start, min(start + at * (end - start), end - CAPTION_TAIL_S))
            for at in CAPTION_WINDOWS]


def plan_short(plan, gop):
    """Whether the plan's windows can't be read on frames of their own: two of its places (plan_places) lie
    closer than a window reaches, its packets at the frame step from a keyframe up to gop before its place, and
    0.5 s (the plan's shortReach). Such a picture is read whole."""
    r = CAPTION_PLAN["shortReach"]
    reach = r["packets"] * plan["step"] + (gop if r["gop"] else 0.0) + r["s"]
    places = sorted(plan_places(plan))
    return any(b - a < reach for a, b in zip(places, places[1:]))


def frames_complete(read):
    """Whether a read that decoded frames of a stream's packets decoded all of it, by the plan (wholeComplete), the one
    range every read of a whole picture is held to, a caption read's and a read-through's of its fields alike: at least
    every packet but the stream's own leading pictures (leading: the packets before its first keyframe in decode order
    and the first gop's packets timed before it, at most wholeLeadingMax) and no more than its packets - a decoder that
    outputs the leading pictures too is complete as well. One that gives no leading is not complete."""
    frames, packets = gate_count(read.get("frames")), gate_count(read.get("packets"))
    leading = gate_count(read.get("leading"), CAPTION_PLAN["wholeLeadingMax"])
    return None not in (frames, packets, leading) and frames > 0 and packets - leading <= frames <= packets


def whole_complete(w):
    """Whether a read of the whole picture (a window as window_of keeps it) is complete by the plan (frames_complete)."""
    return frames_complete(w)


def caption_read_of(picture):
    """A record's picture's caption read, as read_tells_none reads one: its windows (captionWindows), the span
    the read measured (captionSpan), the gop it found (captionGop), the file its windows were read of
    (captionSizeBytes, captionQh1) and the scan of its packets (captionScan)."""
    picture = gate_dict(picture)
    return {"windows": picture.get("captionWindows"), "span": picture.get("captionSpan"), "gop": picture.get("captionGop"),
            "sizeBytes": picture.get("captionSizeBytes"), "qh1": picture.get("captionQh1"), "scan": picture.get("captionScan")}


def windows_tell_none(read, plan):
    """Whether the windows of a read (a record's picture's, caption_read_of, or a deletion's captionsRead: {windows,
    span, gop}) show no closed captions, all of them read - what a read needs to tell none, and not enough alone:
    windows are samples (read_tells_none) -, by the plan (CAPTION_PLAN) over the plan's span the gate
    knows (plan_of): every entry of its windows is a window and none shows captions; the span it measured is the
    plan's within the tolerance at either end (caption_tolerance); its gop a number from 0 (0 where it gives
    none) to the run CAPTION_GOP_PACKETS packets take at the frame step; and its windows are the plan's six - one at each of CAPTION_WINDOWS, each of at least
    CAPTION_MIN_FRAMES frames (half its CAPTION_PACKETS packets, and 24 at least), its first frame at its place
    (plan_places) by the plan's slack (window_lands), their spans, in the order of their places, disjoint
    and rising, of a picture whose places are not too close (plan_short) -, or the one read of the whole picture
    that is complete (whole_complete: every packet decoded but the stream's own leading pictures), of packets
    enough at the frame step to cover the plan's span within the tolerance, over that span within the tolerance.
    Anything else - no plan, a failed or malformed window, one too few (a read of five, without the start), one
    of fewer frames than that, elsewhere than its place, two on the same frames, six of a picture too
    short for them, a span that is not the plan's, a whole read that missed a packet or gives no leading - is not
    known: of a gop of 0 none that overlap or don't start at their places."""
    if plan is None or not isinstance(read, dict):
        return False
    windows = read.get("windows")
    if not isinstance(windows, list) or not windows:
        return False
    checked = [window_of(w) for w in windows]
    if not all(s for _, s in checked):
        return False
    ws = sorted((w for w, _ in checked), key=lambda w: w["at"])
    if any(w["captions"] for w in ws):
        return False
    tol = caption_tolerance(plan)
    span = gate_dict(read.get("span"))
    first, last = gate_number(span.get("start")), gate_number(span.get("end"))
    if first is None or last is None or abs(first - plan["start"]) > tol or abs(last - plan["end"]) > tol:
        return False
    gop = 0.0 if read.get("gop") is None else gate_number(read.get("gop"))
    if gop is None or gop < 0 or gop > CAPTION_GOP_PACKETS * plan["step"]:
        return False
    if any(w.get("whole") for w in ws):
        w = ws[0]
        return (len(ws) == 1 and whole_complete(w) and w["packets"] * plan["step"] >= plan["end"] - plan["start"] - tol
                and abs(w["start"] - plan["start"]) <= tol and abs(w["end"] - plan["end"]) <= tol)
    if plan_short(plan, gop) or len(ws) != len(CAPTION_WINDOWS):
        return False
    for w, at, place in zip(ws, CAPTION_WINDOWS, plan_places(plan)):
        if abs(w["at"] - at) > 1e-3 or w["frames"] < CAPTION_MIN_FRAMES \
                or not window_lands(w["start"], place, gop, plan, w.get("keyframeBefore")):
            return False
    return all(b["start"] >= a["end"] and b["start"] > a["start"] for a, b in zip(ws, ws[1:]))


def windows_tell(read, plan):
    """Whether the windows of a read (windows_tell_none's) count for the gate: they tell none by the plan
    (windows_tell_none), name the file they were read of, by its size and its qh1 (sizeBytes, qh1: file_told), both
    the record's (the plan's file), and count the interlaced frames of each of them (interlacedFrames; 0 is a count).
    Windows that name no file, as every one read before 2026-12-23, tell nothing: what they show none of may be another
    file's. Nor do windows one of which leaves the count out: its frames may be fields, and it doesn't say."""
    return windows_tell_none(read, plan) and None not in plan["file"] and file_told(read) == plan["file"] \
        and all("interlacedFrames" in w for w in read["windows"])


# What a scan of every packet says, and nothing else: one that says more is one the gate doesn't know how to read.
SCAN_KEYS = ("form", "codec", "complete", "packets", "span", "captions", "hdr10plus", "sizeBytes", "qh1", "sha256", "endsAt", "chapters", "firstFrame", "subtitles", "starts")
FRAME_WORDS = ("primaries", "transfer", "matrix")  # beside sideData: what a scan's firstFrame says, and nothing else


def frame_told(frame):
    """Whether what a scan says of its first frame (firstFrame) can be read: its three colours, a text or null each, and the types of its
    side data, a list of texts."""
    return isinstance(frame, dict) and set(frame) == {*FRAME_WORDS, "sideData"} and all(frame[k] is None or isinstance(frame[k], str) for k in FRAME_WORDS) \
        and isinstance(frame["sideData"], list) and all(isinstance(x, str) for x in frame["sideData"])


def events_told(subtitles):
    """Whether what a scan says of the subtitle streams of its file (subtitles) can be read: a list of {index, events}, each stream once,
    events how many of its packets hold a line or a picture, null where its container doesn't tell."""
    return isinstance(subtitles, list) and all(isinstance(x, dict) and set(x) == {"index", "events"} and gate_count(x["index"]) is not None and (
        x["events"] is None or gate_count(x["events"]) is not None) for x in subtitles) and len({x["index"] for x in subtitles}) == len(subtitles)


def times_told(starts):
    """Whether what a scan says of when the picture and the sounds of its file start (starts) can be read: a list of {index, at, priming}, each
    stream once, at a number of seconds and priming one from 0, how long the samples are its codec put in front, each null where nothing tells it."""
    return isinstance(starts, list) and all(isinstance(x, dict) and set(x) == {"index", "at", "priming"} and gate_count(x["index"]) is not None
                                            and all(x[k] is None or gate_number(x[k]) is not None for k in ("at", "priming"))
                                            and (x["priming"] is None or x["priming"] >= 0) for x in starts) \
        and len({x["index"] for x in starts}) == len(starts)


def scan_of(scan):
    """A scan of every packet of a picture (the plan's scan: a record's captionScan, or scan of a deletion's
    captionsRead) where it can be read as one, else None: an object of SCAN_KEYS alone whose form is a whole number
    from 1, codec a text, complete and captions booleans and, where it is complete, packets a whole number from 0,
    span {start, end}, numbers, end not before start, sizeBytes and qh1 those of the file it read (file_told), and from
    form 2 on hdr10plus a boolean and sha256 that of the whole file (sha256_told), and from form 5 on subtitles and
    starts; endsAt and chapters, where they are given, each a whole number from 0, and firstFrame, subtitles and starts,
    too, ones that can be read (frame_told, events_told, times_told)."""
    if not isinstance(scan, dict) or not gate_count(scan.get("form")) or not isinstance(scan.get("codec"), str) \
            or not isinstance(scan.get("complete"), bool) or not isinstance(scan.get("captions"), bool) \
            or any(k not in SCAN_KEYS for k in scan) or any(k in scan and gate_count(scan[k]) is None for k in ("endsAt", "chapters")) \
            or "firstFrame" in scan and not frame_told(scan["firstFrame"]) or "subtitles" in scan and not events_told(scan["subtitles"]) \
            or "starts" in scan and not times_told(scan["starts"]):
        return None
    if scan["complete"]:
        span = gate_dict(scan.get("span"))
        start, end = gate_number(span.get("start")), gate_number(span.get("end"))
        if gate_count(scan.get("packets")) is None or start is None or end is None or end < start \
                or None in file_told(scan) or scan["form"] >= 2 and not (
                    isinstance(scan.get("hdr10plus"), bool) and sha256_told(scan)) or scan["form"] >= 5 and not ("subtitles" in scan and "starts" in scan):
            return None
    return scan


def scan_shows(scan):
    """Whether a scan (as given, whatever else of it can be read) says a packet carries a caption signature: enough
    on its own, however far it came."""
    return isinstance(scan, dict) and scan.get("captions") is True


def scan_tells_none(scan, plan):
    """Whether a scan tells that no packet of its picture carries a caption signature, by the plan (its scan, none)
    over the plan's span the gate knows (plan_of): it can be read as one (scan_of), is of the plan's form, read the
    file the record describes - the size and the qh1 it took of the file it read are both the record's, and so is its
    sha256 where the record gives one -, and nothing of that file lies past what it read or beside it (endsAt, contents_end,
    is the file's size: a film put behind the first is in no packet of it), was read as the codec the stored probe gives its picture, one whose signature the plan knows (codecs), to its end
    (complete), found none, and its own counts bear the end out: as many packets at least as the container says it
    holds pictures (the plan's pictures), and enough at the frame step to cover the plan's span, and a span that is the
    plan's, within the tolerance at either end (caption_tolerance). No scan, one
    cut short, of another form or of a codec the plan knows no signature of is not known."""
    scan = scan_of(scan)
    if plan is None or scan is None or scan["complete"] is not True or scan["captions"] is not False \
            or scan["form"] != CAPTION_SCAN["form"] or scan["codec"] not in CAPTION_SCAN["codecs"] \
            or scan["codec"] != plan["codec"] or None in plan["file"] or file_told(scan) != plan["file"] \
            or any(x != sha256_told(scan) for x in plan["sha256"]) or gate_count(scan.get("endsAt")) != plan["file"][0] \
            or plan["pictures"] is None or scan["packets"] < plan["pictures"]:
        return False
    tol = caption_tolerance(plan)
    # an end the picture's own tag gave is not the file's: every packet read has to end there, but for its rounding
    at_end = CAPTION_PLAN["soundTail"]["frameSteps"] * plan["step"] + 0.001 if plan["told"] else tol
    return (scan["packets"] * plan["step"] >= plan["end"] - plan["start"] - tol
            and abs(scan["span"]["start"] - plan["start"]) <= tol and abs(scan["span"]["end"] - plan["end"]) <= at_end)


def scan_outdated(scan):
    """Whether a scan is one of an older form than the plan's (its scan, form) that found none: it looked for less than
    the plan does now, so it is read as no scan at all, and a new read may say what it could not. One that found a
    signature found it, whatever its form, and one of a newer form is not this reader's to put aside."""
    scan = scan_of(scan)
    return scan is not None and scan["form"] < CAPTION_SCAN["form"] and scan["captions"] is False


def read_shows(read):
    """Whether a read (a record's picture's, caption_read_of, or a deletion's captionsRead) shows closed captions: a
    window of it does (windows_show), or its scan (scan_shows)."""
    return isinstance(read, dict) and (windows_show(read.get("windows")) or scan_shows(read.get("scan")))


def read_tells_none(read, plan):
    """Whether a read tells that its picture carries no closed captions, the one answer by which the gate may let an
    original go: its windows show none, all of them read, of the record's own file (windows_tell), AND a scan of every
    packet of the picture tells none (scan_tells_none). Windows alone, six or the whole picture decoded, are not known."""
    return windows_tell(read, plan) and scan_tells_none(read.get("scan"), plan)


def read_unclear(read, plan):
    """Whether a read was made and does not say clearly that its picture carries no closed captions: it is no
    object, its windows don't tell none of the record's file (windows_tell), or it carries a scan, null too, that doesn't
    (scan_tells_none: one cut short, of another file, codec or form, too short). One of windows alone that tell none
    says less, not otherwise, and so does one whose scan counts as none (scan_outdated)."""
    return not isinstance(read, dict) or not windows_tell(read, plan) \
        or "scan" in read and not scan_outdated(read["scan"]) and not scan_tells_none(read["scan"], plan)


def windows_count_fields(windows):
    """Whether windows (as given) put their picture in fields: a window counted interlaced frames, or says a
    count it can't be read for (no whole number from 0 to its frames, or one of an entry that is no window);
    one that is no list, of a read that has no windows, too."""
    if not isinstance(windows, list):
        return True
    for w in windows:
        if not isinstance(w, dict):
            continue
        frames = gate_count(w.get("frames"))
        for key in ("interlacedFrames", "repeatFrames"):
            if key in w and gate_count(w[key], frames) is None:
                return True
        if gate_count(w.get("interlacedFrames"), frames):
            return True
    return False


def picture_of(streams):
    """The picture of a record's streams: its first video stream that is no attached picture, or None."""
    return next((x for x in gate_list(streams) if isinstance(x, dict) and x.get("type") == "video"
                 and not gate_dict(x.get("dispositions")).get("attachedPic")), None)


def captions_known(streams, off, plan):
    """Whether a source's essence knows its closed captions, of its record's streams, what of its file is off
    the closed lists (off) and the plan's span of its stored probe (plan_of): a stream that is closed captions
    of its own, or its picture's caption signature, says them; or its picture's caption windows, or the scan of its
    packets, show them (read_shows); or its picture's read tells none (read_tells_none: its windows and a scan of
    every packet of it, by the plan), of a file on the lists (off empty), of the codec its probe gives, and with no
    captionSignature that says otherwise. A record of windows alone, as every one written before record logic 12
    is, whatever its captionSignature false says, is not known."""
    picture = picture_of(streams) or {}
    if any(x.get("closedCaptions") is True for x in gate_list(streams) if isinstance(x, dict)
           and x.get("type") in ("subtitle", "data")) or picture.get("captionSignature") is True:
        return True
    read = caption_read_of(picture)
    if read_shows(read):
        return True
    return (read_tells_none(read, plan) and not off and picture.get("codec") == plan["codec"]
            and ("captionSignature" not in picture or picture["captionSignature"] is False))


def field_order_word(order):
    """A field order as in_fields reads it: as written, and unknown where none is given."""
    return order if isinstance(order, str) and order else "unknown"


def read_through(verified):
    """Whether a scan's read-through of the whole title (verified) bore out whole frames and read all of it: ok
    and complete true, and its counts adding up as a whole caption read's do (frames_complete): it decoded every packet
    of the stream but, at most, its leading pictures. One without leading (a scan from before that rule), or without
    packets, is never complete."""
    return isinstance(verified, dict) and verified.get("ok") is True and verified.get("complete") is True \
        and frames_complete(verified)


# What the values of a scan have to be for it to prove that an original has no fields (frames_proven), beside those that
# have to be 0. Each value's one meaning is written in library/v2/package.schema.json (scan), with these limits, and form
# is the number of those meanings: a writer that measures otherwise writes another. The schema says when a frame combs
# (verified); the limits are those the transcoder's own sample and read-through take, but for determinedShare and
# windowEdges, which are the gate's:
#   combedFrames, combedShare, combedRun  frames that comb, each alone, a misreading of fine detail: at most 2, or 0.2 %
#                      of the frames determined, never two in a row - woven fields come in runs;
#   repeatShare        frames one of whose fields is the one before's: at most 0.5 % of them; a pulldown repeats one in
#                      every 5 or 12;
#   blindRun           a stretch, not black, of which no frame was determined, so nobody judged it: under 50 frames;
#   determinedShare    of all frames, those determined: half at least - video of little motion, most of whose frames
#                      can't be told, looks whole in the few that can;
#   windows, windowFrames  the sample: five windows at most, of 200 frames each;
#   windowCombed       a window is whole where fewer than 10 of its frames comb, as they are and after the field matching:
#                      so in the whole sample at most 9 for each of the five windows do, 45, either way. The same holds
#                      of the frames that repeat a field: whole frames repeat none, but for a misreading here and there,
#                      a 3:2 pulldown repeats 80 in a window and the slowest, one field in every 12 frames, 16: fewer than
#                      10 are no pulldown. These caps are of the sample alone, whatever the length of the title: a share
#                      of a long one is more than its whole sample;
#   windowEdges        a window of the sample has a first and a last frame judged without a neighbour: so many frames
#                      a window may comb in the sample, or repeat a field, beyond what the read-through of them all saw.
FIELDS_PROOF = {"form": 1, "combedFrames": 2, "combedShare": 0.002, "combedRun": 1, "repeatShare": 0.005, "blindRun": 49,
                "determinedShare": 0.5, "windows": 5, "windowFrames": 200, "windowCombed": 9, "windowEdges": 2}
# How far two frame rates may lie apart and be one, as a share: 23.976 is 24000/1001, 24 is not.
RATE_SLACK = 1e-4
# The filters a picture of whole frames may have gone through: none (null), or the mark that its frames are whole, which
# changes no picture.
FIELDS_FILTERS = ("setfield=prog",)


def proof_values(scan):
    """What the values of a scan that found progressive say of whole frames, {name: True, False or None}: True, it is
    given and agrees, by the meaning and the limit package.schema.json gives it (FIELDS_PROOF); False, it is given and
    says otherwise, or can't be read; None, it isn't given, or is of another form of these meanings. A value that says
    nothing of fields where frames are whole (offCadence and the 3:2 blocks, of every such frame; matchedDetermined and
    matchedRun, which matchedCombed says enough of) is here only where it can't be what it is said to be: a block on a
    3:2 cadence repeats a field, so a sample has no more of those blocks than of the frames that repeat one. Which file
    and which stream were read, and how far, is frames_proven's to hold to the original."""
    v, i = gate_dict(scan.get("verified")), scan.get("idet")
    out = {}

    def word(name, doc, key, good):
        out[name] = None if doc.get(key) is None else doc[key] == good

    def none(name, doc, key, also=()):
        out[name] = None if key not in doc else doc[key] is None or doc[key] in also

    def count(name, good=lambda n: n == 0, doc=v):
        n = gate_count(doc.get(name))
        out[name] = None if name not in doc else n is not None and good(n)
        return n

    word("judgedBy", scan, "judgedBy", "pictures")
    word("fieldOrder", scan, "fieldOrder", WHOLE_FRAMES)
    none("order", scan, "order")
    none("orderBy", scan, "orderBy")
    out["orderSeen"] = None if scan.get("orderSeen") is None else scan["orderSeen"] is False
    none("filter", scan, "filter", FIELDS_FILTERS)
    out["form"] = None if gate_count(v.get("form")) != FIELDS_PROOF["form"] else True
    none("why", v, "why")
    word("sampleFound", v, "sampleFound", WHOLE_FRAMES)
    word("sampleDone", v, "sampleDone", scan.get("done"))
    frames = gate_count(v.get("frames")) or 0
    for name in ("chunksInFields", "otherOrder", "matchedUnsure", "droppedDistinct", "uncertainCycles", "seen",
                 "interlacedFrames"):
        count(name)
    count("blindRun", lambda n: n <= FIELDS_PROOF["blindRun"])
    repeats = count("repeats", lambda n: n <= FIELDS_PROOF["repeatShare"] * frames)
    seen = count("determined", lambda n: FIELDS_PROOF["determinedShare"] * frames <= n <= frames)
    few = max(FIELDS_PROOF["combedFrames"], FIELDS_PROOF["combedShare"] * (frames if seen is None else seen))
    combed = count("combedOut", lambda n: n <= min(few, frames))
    count("combedOutRun", lambda n: n <= FIELDS_PROOF["combedRun"] and (combed is None or (n == 0) == (combed == 0)))
    if "offCadence" in v and gate_count(v["offCadence"], frames // 5) is None:
        out["offCadence"] = False
    if i is None:
        out["idet"] = None if "idet" not in scan else False
        return out
    if not isinstance(i, dict):
        out["idet"] = False
        return out
    told = {k: gate_count(i.get(k)) for k in ("frames", "tff", "bff", "progressive", "undetermined", "repeatedTop",
                                              "repeatedBottom", "matchedCombed")}
    windows = gate_dict(i.get("windows"))
    kinds = {k: gate_count(windows.get(k)) for k in ("film", "video", "whole", "unsure", "detail")}
    if any(k in i and n is None for k, n in told.items()) or any(k in windows and n is None for k, n in kinds.items()) \
            or "windows" in i and not isinstance(i["windows"], dict) \
            or any(k in i and gate_count(i[k]) is None for k in ("matchedDetermined", "matchedRun", "cadenceBlocks",
                                                                 "otherBlocks", "blindBlocks")) \
            or any(kinds[k] for k in ("film", "video", "unsure", "detail")):
        out["idet"] = False
        return out
    edges = FIELDS_PROOF["windowEdges"] * (kinds["whole"] or 0)
    cap = FIELDS_PROOF["windows"] * FIELDS_PROOF["windowCombed"]
    again = (told["repeatedTop"] or 0) + (told["repeatedBottom"] or 0)
    more = (told["tff"] or 0) + (told["bff"] or 0) > min(cap, (few if combed is None else combed) + edges) \
        or again > min(cap, (FIELDS_PROOF["repeatShare"] * frames if repeats is None else repeats) + edges) \
        or (told["matchedCombed"] or 0) > cap or (gate_count(i.get("cadenceBlocks")) or 0) > again \
        or (told["frames"] or 0) > FIELDS_PROOF["windows"] * FIELDS_PROOF["windowFrames"] \
        or (kinds["whole"] or 0) > FIELDS_PROOF["windows"]
    if None in told.values() or None in kinds.values():
        out["idet"] = False if more else None
        return out
    out["idet"] = not more and kinds["whole"] > 0 and told["frames"] > 0 \
        and told["frames"] == told["tff"] + told["bff"] + told["progressive"] + told["undetermined"]
    return out


def scan_against(pkg):
    """Why the scan of the package record pkg, which lets its title's originals go by scan_holds, keeps them all the
    same, or None: one of its values says otherwise than that the title is whole frames, or can't be read
    (proof_values). A value that isn't given says nothing: such a scan is no proof (frames_proven), and holds nothing."""
    if not isinstance(pkg, dict) or not isinstance(pkg.get("scan"), dict) or scan_holds(pkg) is not None:
        return None
    against = [k for k, good in proof_values(pkg["scan"]).items() if good is False]
    return "the scan of a package of the title found progressive, and says otherwise itself: " + ", ".join(against) \
        if against else None


def scan_holds(pkg):
    """Why the scan of the package record pkg keeps its title's originals in fields, or None where the package has
    none, which proves nothing (frames_proven), or where it says no fields: one whose found is exactly progressive,
    whose read-through of the whole title is ok and complete (read_through), whose done is progressive or none,
    and whose own counts don't say otherwise: its read-through counted no chunk in fields (chunksInFields), and
    its examination (idet), where it gives one, no more top- and bottom-field pictures than whole frames. A record
    that is no object, a scan that is no object, any other found (unknown, blank, not text, a word not known here,
    progressive without its read-through, or with counts that say fields, or counts that can't be read) and any
    other done keep them."""
    if not isinstance(pkg, dict):
        return "a package record of the title can't be read"
    scan = pkg.get("scan")
    if scan is None:
        return None
    if not isinstance(scan, dict):
        return "the scan of a package of the title is no object"
    found, done, verified = scan.get("found"), scan.get("done"), scan.get("verified")
    if found != WHOLE_FRAMES:
        return f"the scan of a package of the title found {found!r}"
    if not read_through(verified):
        return "the scan of a package of the title found progressive without its whole title read through"
    if done not in ("progressive", "none"):
        return f"the scan of a package of the title says {done!r} was done"
    fields_seen = gate_count(verified.get("chunksInFields", 0))
    idet = scan.get("idet")
    if fields_seen is None or fields_seen > 0:
        return "the scan of a package of the title found progressive, but its read-through counted chunks in fields"
    if idet is not None:
        counts = {k: gate_count(idet.get(k, 0)) if isinstance(idet, dict) else None
                  for k in ("tff", "bff", "progressive")}
        if None in counts.values() or counts["tff"] + counts["bff"] > counts["progressive"]:
            return ("the scan of a package of the title found progressive, but its examination counted more fields "
                    "than frames")
    return None


def in_fields(sources, packages=(), probes=(), reads=()):
    """Why the originals of a version are in fields as the deletion gate reads it, widely, or None where nothing
    says so. sources are their source records, probes the probes kept of them (ffprobe.json), packages the
    package records of every version of the title, of other sources too, and reads the reads their deletion
    events carry (captionsRead). In fields: a record marked so (its essence's interlaced); a picture of a record,
    or a video stream of a probe that is no cover by the closed lists' rule (attached_picture), whose field
    order is not exactly progressive (tt, bb, tb, bt, unknown, a word written
    otherwise, none given, since ffprobe's JSON leaves an unknown one out); a caption window of a picture or of
    a read that counted interlaced frames, or a count that can't be read (windows_count_fields); a read that is
    no object or has no windows; or the scan of any package of the title that doesn't let it go (scan_holds).
    None is no proof that there are no fields: windows are samples, and a package without a scan says nothing; what
    proves it is asked beside this (frames_proven, held_since). No word of what a scan says was done lets an original go."""
    for s in sources:
        if not isinstance(s, dict):
            return "a source record of it can't be read"
        if gate_dict(s.get("essence")).get("interlaced") is True:
            return "its record is marked interlaced"
        for x in gate_list(s.get("streams")):
            if isinstance(x, dict) and x.get("type") == "video" and not gate_dict(x.get("dispositions")).get("attachedPic"):
                if field_order_word(x.get("fieldOrder")) != WHOLE_FRAMES:
                    return f"its record's field order is {field_order_word(x.get('fieldOrder'))!r}"
                if "captionWindows" in x and windows_count_fields(x.get("captionWindows")):
                    return "a caption window of its picture counted interlaced frames, or a count it can't be read for"
    for p in probes:
        for x in gate_list(gate_dict(p).get("streams")):
            if isinstance(x, dict) and x.get("codec_type") == "video" and not attached_picture(x):
                if field_order_word(x.get("field_order")) != WHOLE_FRAMES:
                    return f"its probe's field order is {field_order_word(x.get('field_order'))!r}"
    for r in reads:
        if not isinstance(r, dict) or windows_count_fields(r.get("windows")):
            return "the read its deletion carries counted interlaced frames, or can't be read"
    for pkg in packages:
        why = scan_holds(pkg)
        if why:
            return why
    return None


def caption_stream(s):
    """Whether the probe's stream s is closed captions of its own (CAPTION_CODECS, CAPTION_TAGS), whatever its
    kind."""
    return str(s.get("codec_name") or "").lower() in CAPTION_CODECS \
        or str(s.get("codec_tag_string") or "").lower() in CAPTION_TAGS


def attached_picture(st):
    """Whether a video stream of a probe is a cover, a still picture the container holds as an attached file, as the
    analyzer reads it - all of these: marked as one (the attached_pic disposition, the number 1 or true:
    gate_mark; or Matroska's filename and mimetype tags, both); an image of a cover's codec (COVER_CODECS: JPEG,
    PNG, BMP), its mimetype, where it has one, image/*, and without one the attached_pic disposition (an MP4
    cover); and of no length of its own: every count of its frames it is given (nb_frames, a tag that starts
    NUMBER_OF_FRAMES) a whole number in digits alone (gate_digits) and none above one - a count that is there but
    can't be read is no cover's -, and no tag that starts DURATION (the duration ffprobe gives a stream is the
    file's where the container gives none, so it is no mark). A stream of any other codec - a webp image among
    them - is a video stream, whatever its marks say. Tags are read without case; two keys that differ only by it
    and disagree are there, and make it no image, so no cover."""
    raw = gate_dict(st.get("tags"))
    tags = {str(k).lower(): v for k, v in raw.items()}
    clash = any(tags[str(k).lower()] != v for k, v in raw.items())
    pic = gate_mark(gate_dict(st.get("disposition")).get("attached_pic"))
    marked = pic or ("filename" in tags and "mimetype" in tags)
    mime = str(tags.get("mimetype") or "").strip().lower()
    image = not clash and st.get("codec_name") in COVER_CODECS \
        and (mime.startswith("image/") if "mimetype" in tags else pic)
    one_frame = all(n is not None and n <= 1 for n in frame_counts(st))
    length = any(k.startswith("duration") for k in tags)
    return marked and image and one_frame and not length


def chapter_stream(st):
    """codec_type data, codec_name bin_data, codec_tag_string text, each exactly so."""
    return isinstance(st, dict) and st.get("codec_type") == "data" and st.get("codec_name") == CHAPTER_CODEC \
        and st.get("codec_tag_string") == CHAPTER_TAG


def chapter_track(st, probe):
    """Whether a data stream of a probe is the file's chapter track, and on the list: only where all of these
    hold in the stored probe: the container is the MP4 family (mov,mp4,m4a,3gp,3g2,mj2); the stream is
    codec_type data, codec_name bin_data, codec_tag_string text; the file has chapters; the stream's sample
    count (nb_frames, in digits alone) equals the number of chapters; and it is the file's only such stream. A
    probe that lacks the tag or the count, or gives either otherwise (TEXT, " 3", "+3"), leaves it off the list."""
    fmt = gate_dict(probe.get("format"))
    marks = len(gate_list(probe.get("chapters")))
    counted = gate_digits(st.get("nb_frames")) == marks
    return fmt.get("format_name") == CHAPTER_CONTAINER and chapter_stream(st) and marks > 0 and counted \
        and sum(1 for x in gate_list(probe.get("streams")) if chapter_stream(x)) == 1


def probe_shape(probe):
    """Why the probe kept of a source (ffprobe.json) can't be read as one, or None: it is no object, its format
    is no object, or its streams no list of objects, or none."""
    if not isinstance(probe, dict):
        return "its probe can't be read"
    if not isinstance(probe.get("format"), dict) or not isinstance(probe.get("streams"), list) \
            or not probe["streams"] or not all(isinstance(x, dict) for x in probe["streams"]):
        return "its probe is no probe: no format, or no list of streams"
    return None


def off_list(probe):
    """What of the file a probe describes is off the closed lists of how captions and fields are carried, in the
    analyzer's offList names and in the order the probe gives them: its container (container:<format_name>),
    each stream (stream:<codec_type>:<codec, else its tag, else none>), the count of its films
    (video-streams:<n>), each film's codec (codec:<codec_name>), its picture (picture:vbi-lines). Empty for a
    file on them."""
    probe = gate_dict(probe)
    off, films = [], []
    name = str(gate_dict(probe.get("format")).get("format_name") or "none")
    if name not in CONTAINERS:
        off.append(f"container:{name}")
    for st in gate_list(probe.get("streams")):
        if not isinstance(st, dict):
            continue
        kind, codec = str(st.get("codec_type") or "none"), str(st.get("codec_name") or "none")
        tag = str(st.get("codec_tag_string") or "").lower()
        if codec == "unknown":
            codec = "none"
        what = codec if codec != "none" or not tag or tag.startswith("[") else tag
        if codec in CAPTION_CODECS or tag in CAPTION_TAGS:
            continue
        if kind == "video":
            if not attached_picture(st):
                films.append(st)
        elif kind in ("audio", "attachment") or (kind == "subtitle" and codec in SUBTITLE_CODECS) \
                or (kind == "data" and (codec in DATA_CODECS or tag in DATA_TAGS or chapter_track(st, probe))):
            continue
        else:
            off.append(f"stream:{kind}:{what}")
    if len(films) > 1:
        off.append(f"video-streams:{len(films)}")
    for st in films:
        codec = str(st.get("codec_name") or "none")
        if codec not in VIDEO_CODECS and f"codec:{codec}" not in off:
            off.append(f"codec:{codec}")
    if any(st.get("height") in VBI_HEIGHTS for st in films):
        off.append("picture:vbi-lines")
    return off


def record_off_list(record):
    """What of the file a source record describes is off the closed lists: its offList, where it keeps one (a
    list of words; one of another shape can't be read: off), else as its container and streams say it — a data
    stream's tag, which a record does not keep, is no tag, and a video stream an attached picture by its
    disposition alone —, of a record written before record logic 11."""
    record = gate_dict(record)
    if "offList" in record:
        off = record["offList"]
        return list(off) if isinstance(off, list) and all(isinstance(x, str) and x for x in off) \
            else ["offList:unreadable"]
    name = gate_dict(record.get("container")).get("format") or "none"
    off = [] if name in CONTAINERS else [f"container:{name}"]
    films = []
    for x in gate_list(record.get("streams")):
        if not isinstance(x, dict):
            off.append("stream:unreadable")
            continue
        kind, codec = x.get("type") or "none", x.get("codec") or "none"
        if codec == "unknown":
            codec = "none"
        if codec in CAPTION_CODECS or (kind in ("subtitle", "data") and x.get("closedCaptions")):
            continue
        if kind == "video":
            if not gate_dict(x.get("dispositions")).get("attachedPic"):
                films.append(x)
        elif kind in ("audio", "attachment") or (kind == "subtitle" and codec in SUBTITLE_CODECS) \
                or (kind == "data" and codec in DATA_CODECS):
            continue
        else:
            off.append(f"stream:{kind}:{codec}")
    if len(films) > 1:
        off.append(f"video-streams:{len(films)}")
    for x in films:
        if (x.get("codec") or "none") not in VIDEO_CODECS and f"codec:{x.get('codec') or 'none'}" not in off:
            off.append(f"codec:{x.get('codec') or 'none'}")
    if any(x.get("height") in VBI_HEIGHTS for x in films):
        off.append("picture:vbi-lines")
    return off


def says(v):
    """Whether a field that says a thing is there says so: it is given and is not none, false, 0 or empty."""
    return v not in (None, False, 0, "", "0", "false", "False") and v != [] and v != {}


def captions_said(sources, packages=(), probes=()):
    """Where a field of the records says there are closed captions, or None where none does: of a source record,
    closedCaptions of its essence or of any stream, a stream marked captions (its dispositions), and a caption signature,
    a window or a scan that shows them of any stream, a second picture's too; of a probe, closed_captions of any stream,
    a stream marked captions (its disposition) and side data named closed captions; of a package of the title, its
    essence's closedCaptions and any video rendition's, or a window of it that shows them. Whatever says there are none
    beside it, one of these is enough (gate_holds)."""
    for s in map(gate_dict, sources):
        if says(gate_dict(s.get("essence")).get("closedCaptions")):
            return "its record's essence says closed captions"
        for x in map(gate_dict, gate_list(s.get("streams"))):
            if says(x.get("closedCaptions")) or says(gate_dict(x.get("dispositions")).get("captions")) \
                    or says(x.get("captionSignature")) or read_shows(caption_read_of(x)):
                return "a stream of its record says closed captions"
    for p in map(gate_dict, probes):
        for x in map(gate_dict, gate_list(p.get("streams"))):
            if says(x.get("closed_captions")) or says(gate_dict(x.get("disposition")).get("captions")) \
                    or any("closed captions" in str(gate_dict(d).get("side_data_type")).lower()
                           for d in gate_list(x.get("side_data_list"))):
                return "a stream of its probe says closed captions"
    for k in map(gate_dict, packages):
        if says(gate_dict(k.get("essence")).get("closedCaptions")) or any(
                says(v.get("closedCaptions")) or windows_show(v.get("captionWindows"))
                for v in map(gate_dict, gate_list(gate_dict(k.get("renditions")).get("video")))):
            return "a package of the title says closed captions"
    return None


def probe_of_another(record, probe):
    """Why the probe kept beside a source record is not of the file the record describes, or None: it gives a size
    (format.size) that is not the record's (file.sizeBytes), or a container (format.format_name) where the record
    gives another (container.format). The plan's span, the film and its field order are the probe's word, so a probe
    of another file lets nothing go."""
    fmt, record = gate_dict(gate_dict(probe).get("format")), gate_dict(record)
    if "size" in fmt and (gate_digits(fmt["size"]) is None or gate_digits(fmt["size"]) != file_recorded(record.get("file"))[0]):
        return "its probe is of a file of another size than its record's"
    box = gate_dict(record.get("container"))
    if "format" in box and "format_name" in fmt and box["format"] != fmt["format_name"]:
        return "its probe is of a file of another container than its record's"
    return None


def windows_of_another(record):
    """Why the caption windows of a source record's picture are not of the file the record describes, or None: they name
    a file (captionSizeBytes, captionQh1, either of them) that is not the record's (file_told). Windows that name none
    are not said to be another's: they tell nothing (windows_tell)."""
    record = gate_dict(record)
    picture = picture_of(record.get("streams")) or {}
    if ("captionSizeBytes" in picture or "captionQh1" in picture) \
            and file_told(caption_read_of(picture)) != file_recorded(record.get("file")):
        return "the caption windows of its record's picture were read of another file than its record's"
    return None


def frames_proven(pkg, plan):
    """Whether the package record pkg proves that the picture of an original has no fields, over the plan's span of the
    original (plan_of) and its file: its scan says so (scan_holds: found and done, a read-through of the whole title,
    ok, complete, every packet but the leading pictures), every value of it that speaks of fields is given and agrees
    (proof_values), and its read-through (verified)
    - was of the very original: the size and the qh1 of the file it read (sizeBytes, qh1: file_told) are both the
      record's. A scan that names no file, as every one before 2026-12-23, may be of another original, or of a package;
      Its sha256 is that of every byte it read, and the record's where that gives one (that it is the caption scan's
      too, bytes_differ holds);
    - was of its picture: the index and the codec of the stream it read (streamIndex, codec) are the probe's film's;
    - read as many packets at least as the container says the original holds pictures, and as many at the frame step as the
      plan's span is long, within the tolerance (caption_tolerance): too few leave a part unread, and too many are not
      this original's;
    and the package has the original's frame rate (frameRate), as whole frames nothing was done to have. One value that
    is missing, null where a value is meant, or of another type, and there is no proof; so is a package without a scan."""
    if plan is None or None in plan["file"] or plan["pictures"] is None or plan["index"] is None or scan_holds(pkg) is not None:
        return False
    scan = gate_dict(pkg.get("scan"))
    verified = gate_dict(scan.get("verified"))
    packets, step = gate_count(verified.get("packets")), frame_step_of({"avg_frame_rate": scan.get("frameRate")})
    return (all(proof_values(scan).values()) and file_told(verified) == plan["file"]
            and sha256_told(verified) is not None and all(x == verified["sha256"] for x in plan["sha256"])
            and gate_count(verified.get("streamIndex")) == plan["index"] and verified.get("codec") == plan["codec"]
            and isinstance(plan["codec"], str) and step is not None and abs(step - plan["step"]) <= RATE_SLACK * plan["step"]
            and packets is not None and packets >= plan["pictures"]
            and abs(packets * plan["step"] - (plan["end"] - plan["start"])) <= caption_tolerance(plan))


def held_since(sources, packages=(), probes=()):
    """What holds an original since 2026-12-23 alone ({key: why}), beside what gate_holds held it for before: a probe
    (probe_of_another), or caption windows (windows_of_another), of another file than its record, for both keys; a field anywhere that says there are closed captions
    (captions_said); and, for interlaced, a scan of any package of the title that found progressive and says otherwise
    itself (scan_against), and that no package of the title proves the picture of each source to have no fields
    (frames_proven), windows being samples."""
    out = {}
    probes = list(probes)
    why = next(filter(None, map(scan_against, packages)), None)
    if why:
        out["interlaced"] = why
    for i, s in enumerate(sources):
        probe = probes[i] if i < len(probes) else None
        why = probe_of_another(s, probe) or windows_of_another(s)
        if why:
            out.setdefault("closedCaptions", why)
            out.setdefault("interlaced", why)
        s = gate_dict(s)
        plan = plan_of(probe, gate_dict(s.get("container")).get("durationMs"), s.get("file"))
        if not any(frames_proven(k, plan) for k in packages):
            out.setdefault("interlaced", "no scan of a package of the title read every frame of this very file and found "
                                         "it progressive")
    why = captions_said(sources, packages, probes)
    if why:
        out.setdefault("closedCaptions", why)
    return out


def gate_holds(sources, packages=(), probes=(), reads=()):
    """What the deletion gate keeps the originals of a version for that their essences may not say, read from
    their records, {key: why}. sources are their source records, one for each, or None where it can't be read;
    probes the probes kept of them, one for each, in their order, None where there is none or it can't be read
    (the plan's span of a record's picture is its probe's: plan_of); packages and
    reads as in_fields'. Both keys, closedCaptions and interlaced: no source; a record that can't be read, or
    whose streams are no list; a probe that can't be read as one (probe_shape); a probe that gives no one film
    (film_of), or whose film is not its record's picture; a record or a probe off the closed lists
    (record_off_list, off_list); a read that is no object or has no list of windows. interlaced: in
    fields (in_fields). closedCaptions: a stream of a record or a probe that is closed captions of its own
    (caption_stream), as of records written before they said so; a record's picture that says it carries them
    (a caption signature found, a scan or windows that show them), whatever its essence says; a captionSignature
    that is no boolean, or a scan - the record's, or a read's - that can't be read (scan_of); a record's picture of
    another codec than its probe's film; a scan the record keeps that doesn't tell none (scan_tells_none), whatever a
    deletion's read says, but one of an older form that found none, which counts as no scan (scan_outdated); an essence that says it
    knows its captions where its record's streams and its probe's plan don't bear that out (captions_known), as one
    of a record written before record logic 12 by its windows alone - but where those do tell none by the plan
    (windows_tell_none), it is the only source and every read given tells none over its plan (read_tells_none):
    the scan its record lacks is the read's, then, and so is the file its record's windows don't name. And, last, what
    holds it since 2026-12-23 alone (held_since): a probe or windows of another file, any field that says closed
    captions, whatever the rest says, and a picture no read-through of the very file proved to have no fields."""
    out = {}

    def both(why):
        out.setdefault("closedCaptions", why)
        out.setdefault("interlaced", why)

    if not sources:
        both("no source of it is known")
    for s in sources:
        if not isinstance(s, dict):
            both("a source record of it can't be read")
    good = [s for s in sources if isinstance(s, dict)]
    why = in_fields(good, packages, [p for p in probes if isinstance(p, dict)], reads)
    if why:
        out.setdefault("interlaced", why)
    probes = list(probes)
    probe_of = {id(s): probes[i] if i < len(probes) else None for i, s in enumerate(sources)}
    for s in good:
        streams = s.get("streams")
        if not isinstance(streams, list):
            both("its record's streams can't be read")
            streams = []
        if any(isinstance(x, dict) and x.get("type") in ("subtitle", "data")
               and (x.get("closedCaptions") or str(x.get("codec") or "").lower() in CAPTION_CODECS)
               for x in streams):
            out.setdefault("closedCaptions", "a stream of its record is closed captions of its own")
        picture = picture_of(streams) or {}
        if "captionSignature" in picture and not isinstance(picture["captionSignature"], bool):
            out.setdefault("closedCaptions", "its record's captionSignature of its picture is no boolean")
        if "captionScan" in picture and scan_of(picture["captionScan"]) is None:
            out.setdefault("closedCaptions", "its record's scan of its picture's packets can't be read")
        if picture.get("captionSignature") is True or read_shows(caption_read_of(picture)):
            out.setdefault("closedCaptions", "its record's picture carries closed captions")
        off = record_off_list(s)
        if off:
            both("off the closed lists: " + ", ".join(off))
        probe = probe_of.get(id(s))
        if probe_shape(probe) is None:
            film = film_of(probe)
            if film is None:
                both("its probe gives no one film: none, or two streams that could each be it")
            elif not picture or picture.get("index") != film.get("index"):
                both("its record's picture is not its probe's film")
            elif picture.get("codec") != film.get("codec_name"):
                out.setdefault("closedCaptions", f"its record's picture is {picture.get('codec')}, where its probe's "
                                                 f"film is {film.get('codec_name')}")
        essence = gate_dict(s.get("essence"))
        plan = plan_of(probe, gate_dict(s.get("container")).get("durationMs"), s.get("file"))
        scanned = len(sources) == 1 and bool(reads) and all(read_tells_none(r, plan) for r in reads) \
            and windows_tell_none(caption_read_of(picture), plan)
        if essence.get("closedCaptionsKnown") is True and not captions_known(streams, off, plan) and not scanned:
            out.setdefault("closedCaptions", "its essence says it knows its closed captions, which its record's "
                                             "streams don't bear out")
        if "captionScan" in picture and not scan_outdated(picture["captionScan"]) \
                and not scan_tells_none(picture["captionScan"], plan):
            out.setdefault("closedCaptions", "its record's scan of its picture's packets does not tell that there are "
                                             "no closed captions, whatever another read says")
    for p in probes:
        why = probe_shape(p)
        if why:
            both(why)
            continue
        if any(caption_stream(x) for x in p["streams"]):
            out.setdefault("closedCaptions", "a stream of its probe is closed captions of its own")
        off = off_list(p)
        if off:
            both("off the closed lists: " + ", ".join(off))
    for r in reads:
        if not isinstance(r, dict) or not isinstance(r.get("windows"), list):
            both("the read its deletion carries can't be read")
        elif "scan" in r and scan_of(r["scan"]) is None:
            out.setdefault("closedCaptions", "the scan of the read its deletion carries can't be read")
    for key, why in held_since(sources, packages, probes).items():
        out.setdefault(key, why)
    return out


def essence_as_read(essence, reads, plan):
    """The essence of a source as the reads its deletion events carry (captionsRead: {windows, span, gop, scan, at};
    one, or a list of them) tell it over the plan's span of its stored probe (plan_of), the worst deciding:
    where one of them shows captions, it carries them, known; where every one tells none (read_tells_none, by
    the plan: its windows and a scan of every packet), it knows its captions, carried where its record says so; where
    one is unclear (read_unclear), its captions are not known, whatever its record and the other reads say; where one
    counted interlaced frames, or a count of it can't be read, its picture is in fields. A read of windows alone that
    tell none says nothing more: the essence as its record says it. Whether the file is on the closed lists is its record's and its probe's to say
    (gate_holds), not a read's."""
    essence = gate_dict(essence)
    reads = [] if reads is None else list(reads) if isinstance(reads, (list, tuple)) else [reads]
    if not reads:
        return essence
    out = dict(essence)
    windows = [gate_dict(r).get("windows") for r in reads]
    if any(read_shows(r) for r in reads):
        out.update(closedCaptions=True, closedCaptionsKnown=True)
    elif all(read_tells_none(r, plan) for r in reads):
        out.update(closedCaptions=essence.get("closedCaptions") is not False, closedCaptionsKnown=True)
    elif any(read_unclear(r, plan) for r in reads):
        out.pop("closedCaptionsKnown", None)
    if any(windows_count_fields(w) for w in windows):
        out["interlaced"] = True
    return out


# ---- what the originals and the package carry, computed from their records: a stated essence is trusted nowhere
ISO639 = {
    "eng": "en", "ger": "de", "deu": "de", "fre": "fr", "fra": "fr", "ita": "it", "spa": "es", "jpn": "ja",
    "chi": "zh", "zho": "zh", "dut": "nl", "nld": "nl", "por": "pt", "rus": "ru", "pol": "pl", "cze": "cs",
    "ces": "cs", "ukr": "uk", "hin": "hi", "kor": "ko", "swe": "sv", "nor": "no", "nob": "nb", "dan": "da",
    "fin": "fi", "tur": "tr", "ara": "ar", "heb": "he", "hun": "hu", "gre": "el", "ell": "el", "rum": "ro",
    "ron": "ro", "tha": "th", "vie": "vi", "ind": "id", "may": "ms", "msa": "ms", "cat": "ca", "hrv": "hr",
    "slv": "sl", "slo": "sk", "slk": "sk", "srp": "sr", "bul": "bg", "est": "et", "lav": "lv", "lit": "lt",
    "ice": "is", "isl": "is", "fil": "fil", "tel": "te", "tam": "ta", "und": "und", "zxx": "zxx", "mul": "mul",
    "baq": "eu", "eus": "eu", "glg": "gl", "kan": "kn", "mal": "ml", "ben": "bn", "mar": "mr", "urd": "ur",
    "per": "fa", "fas": "fa", "wel": "cy", "cym": "cy", "arm": "hy", "hye": "hy", "geo": "ka", "kat": "ka",
    "mac": "mk", "mkd": "mk", "alb": "sq", "sqi": "sq", "tgl": "tl", "lao": "lo", "khm": "km", "bur": "my",
    "mya": "my", "sin": "si", "nep": "ne", "pan": "pa", "guj": "gu", "tib": "bo", "bod": "bo", "mon": "mn",
    "kaz": "kk", "uzb": "uz", "aze": "az", "bel": "be", "bos": "bs", "gle": "ga", "bre": "br", "ltz": "lb",
    "afr": "af", "swa": "sw", "zul": "zu", "xho": "xh", "amh": "am", "som": "so", "hau": "ha", "yor": "yo",
    "ibo": "ig", "epo": "eo", "lat": "la", "yid": "yi", "jav": "jv", "sun": "su", "mao": "mi", "mri": "mi",
    "grn": "gn", "que": "qu", "nno": "nn", "fao": "fo", "kal": "kl", "iku": "iu", "tat": "tt", "kur": "ku",
    "pus": "ps", "tuk": "tk", "kir": "ky", "tgk": "tg", "mlt": "mt", "roh": "rm", "sco": "sco", "haw": "haw",
}


def lang(raw):
    """(BCP 47 code, the code the file carried) — 'eng' becomes 'en' and keeps 'eng' beside it."""
    if not raw:
        return None, None
    r = str(raw).strip().lower()
    if re.fullmatch(r"[a-z]{2}(-[a-z0-9]{2,8})?", r):
        return r, None
    if r in ISO639:
        return ISO639[r], r
    if re.fullmatch(r"[a-z]{3}", r):
        return r, None
    return "und", r


# The subtitles that are pictures and those that are styled, and the sound that is lossless, by ffprobe's codec_name;
# the formats of a package's subtitle that is one of pictures; and the format of a subtitle's styled original: an ASS
# or SSA script, as libass reads either (its [Script Info] says which), its text and styles as the stream or the file
# had them.
IMAGE_SUBS = ("hdmv_pgs_subtitle", "dvd_subtitle", "dvb_subtitle", "xsub")
STYLED_SUBS = ("ass", "ssa")
LOSSLESS_AUDIO = ("truehd", "mlp", "flac", "alac", "s302m", "wmalossless", "mp4als", "tak", "wavpack", "ape", "tta")
# The sound that is known to be lossy, all of adpcm_* beside it, and DTS of these profiles; every other pcm_* is lossless. Of a sound
# that is on neither list nobody here knows it (sound_told).
LOSSY_AUDIO = ("aac", "aac_latm", "ac3", "eac3", "ac4", "mp1", "mp2", "mp3", "opus", "vorbis", "speex", "wmav1", "wmav2", "wmapro",
               "wmavoice", "pcm_alaw", "pcm_mulaw", "amr_nb", "amr_wb", "cook", "ra_144", "ra_288", "qdm2", "nellymoser", "atrac3", "atrac3p")
LOSSY_DTS = ("DTS", "DTS-ES", "DTS 96/24", "DTS-HD HRA", "DTS Express")
IMAGE_FORMATS = ("pgs", "sup", "vobsub", "dvb")
STYLED_FORMATS = ("ass",)
# What says an attachment is a font (font_named): a MIME type in any of the words a font's carries —
# font/ttf, font/otf, font/collection, application/x-truetype-font, application/vnd.ms-opentype,
# application/font-sfnt, application/x-font-ttf — or a font's file name.
FONT_MIME_RE = re.compile(r"font|opentype|truetype|sfnt", re.I)
FONT_FILE_RE = re.compile(r"\.(ttf|otf|ttc|woff2?)$", re.I)


def font_named(mime, filename):
    """Whether an attachment is a font by its MIME type or its file name."""
    return bool(mime and FONT_MIME_RE.search(str(mime)) or filename and FONT_FILE_RE.search(str(filename).strip()))


def sound_kind(codec, profile):
    """(lossless, objectAudio) of a sound stream by ffprobe's codec_name and profile."""
    codec, profile = str(codec or "").lower(), str(profile or "")
    return (codec in LOSSLESS_AUDIO or codec.startswith("pcm_") and codec not in LOSSY_AUDIO or codec == "dts" and "MA" in profile,
            "atmos" if "atmos" in profile.lower() else "dts-x" if "dts:x" in profile.lower() else "none")


def sound_told(codec, profile):
    """Whether it is known of a sound stream that it is lossless, or that it is not."""
    codec = str(codec or "").lower()
    return sound_kind(codec, profile)[0] or codec in LOSSY_AUDIO or codec.startswith("adpcm_") or codec == "dts" and profile in LOSSY_DTS


def subtitle_form(codec):
    """image for a subtitle stream of pictures, by ffprobe's codec_name, else text."""
    return "image" if str(codec or "").lower() in IMAGE_SUBS else "text"


def bit_depth(st):
    """The bits a sample of a probe's video stream has: bits_per_raw_sample, else as its pix_fmt says: the number before le
    or be at its end, one of more than 8 (yuv420p10le, gray10le, p010le, rgb48le: 16), or 8 where it gives no order of
    bytes; None untold, or of another one that gives an order (rgb565le)."""
    bits = gate_digits(st.get("bits_per_raw_sample"))
    if bits:
        return bits
    pixels = st.get("pix_fmt") if isinstance(st.get("pix_fmt"), str) else ""
    m = re.search(r"(9|1[0246]|48|64)(?:le|be)$", pixels)
    if m:
        return min(16, int(m.group(1)))
    return 8 if pixels and not pixels.endswith(("le", "be")) else None


def side_data(st):
    """The side data of a probe's stream, [(its type, the entry)]."""
    return [(str(x.get("side_data_type") or ""), x) for x in map(gate_dict, gate_list(st.get("side_data_list")))]


# The codec tags that say Dolby Vision, of HEVC, H.264, AV1 and VVC, and a transport stream's (DOVI): a container that has one needs no
# configuration record beside it for its picture to have it, and a probe then lists none. In any case, as every word of a tag.
DOLBY_VISION_TAGS = ("dvh1", "dvhe", "dva1", "dvav", "dav1", "dvc1", "dvi1", "dovi")


def dolby_vision(st):
    """Whether a probe's video stream has Dolby Vision: its side data (DOVI, Dolby Vision) or its codec's tag says so."""
    return any("dovi" in kind.lower() or "dolby vision" in kind.lower() for kind, _ in side_data(st)) \
        or str(st.get("codec_tag_string")).strip().lower() in DOLBY_VISION_TAGS


def tags_of(st, name):
    """What a probe's stream says under the tag name, in any case, each value as a text in small letters; none is left out."""
    return [str(v).strip().lower() for k, v in gate_dict(st.get("tags")).items() if str(k).lower() == name and v not in (None, "")]


def stereo3d(st):
    """How a probe's video stream holds two views, None for one: its Stereo 3D side data says it, unknown where that gives no type,
    or its stereo_mode tag, or its codec lists more than one view (view_ids_available: multiview)."""
    said = [str(x.get("type") or "unknown").lower() for kind, x in side_data(st) if "stereo 3d" in kind.lower()] + tags_of(st, "stereo_mode")
    if len(re.findall(r"[0-9]+", str(st.get("view_ids_available")))) > 1:
        said.append("multiview")
    return next((x for x in said if x not in ("mono", "2d")), None)


# What a probe may list beside a picture (side_data_type) that says nothing a package loses, or that is compared by its own name:
# the metadata of HDR10 (hdr10Metadata), HDR10+ (hdr10Plus), Dolby Vision (dolbyVision), two views (stereo3d); a buffer's size;
# and how the picture is turned, which the README leaves out. Any other is named (pictureMetadata).
PICTURE_SIDE_DATA = ("Mastering display metadata", "Content light level metadata", "DOVI configuration record", "Stereo 3D",
                     "HDR10+ Dynamic Metadata (SMPTE 2094-40)", "HDR Dynamic Metadata SMPTE2094-40 (HDR10+)", "CPB properties", "Display Matrix")
# The same of its first frame, by the words a frame has for them (a scan's firstFrame): what is compared by its own name, how it is turned or
# cut for a screen, its time, the grain a decoder adds and a note of its encoder.
FRAME_SIDE_DATA = ("Mastering display metadata", "Content light level metadata", "Dolby Vision RPU Data", "Dolby Vision Metadata", "Stereo 3D",
                   "HDR Dynamic Metadata SMPTE2094-40 (HDR10+)", "3x3 displaymatrix", "AVPanScan", "GOP timecode", "SMPTE 12-1 timecode",
                   "Film grain parameters", "H.26[45] User Data Unregistered SEI message")
# The pix_fmt of a picture that has no transparency. One that is not of these has it (yuva420p, rgba), or isn't known.
OPAQUE = re.compile(r"(yuvj?4(00|10|11|20|22|40|44)p|yuyv422|uyvy422|gray|gbrp|nv(12|16|20|21|24)|p[024]1[026]|x2(rgb|bgr)10|(rgb|bgr)(24|48))(9|1[0246])?(le|be)?")
# The pix_fmt of a picture whose colour detail 4:2:0 holds whole: 4:2:0 itself, and grey, which has no colour. Any other has more
# (4:2:2, 4:4:4, 4:1:1, 4:4:0, RGB, a palette) or isn't known to have no more; 4:1:0, which no codec on the closed lists has, is
# named with them.
CHROMA_HELD = re.compile(r"(yuv[aj]?420p|nv(12|21)|p01[026]|gray|ya)(8|9|1[0246])?(le|be)?")


def picture_unseen(film):
    """What the probe of an original says of its picture (film) that no package keeps and no other key names, {key: why}:
    pictureMetadata, side data that is not on the list (PICTURE_SIDE_DATA), as a crop, a sphere or another maker's metadata of its
    light; alpha, a transparent picture, by its pix_fmt (OPAQUE) or a tag alpha_mode; and chroma, more colour detail than 4:2:0
    holds, or a pix_fmt that doesn't say (CHROMA_HELD): no record of a package says the sampling of its rendition, and every
    encode is 4:2:0."""
    out, side = {}, film.get("side_data_list", [])
    other = ["what can't be read"] if not isinstance(side, list) else [kind or "without a name" for kind, _ in side_data(film) if kind not in PICTURE_SIDE_DATA]
    if other:
        out["pictureMetadata"] = f"its probe lists beside its picture what no package keeps: {', '.join(other)}"
    if not OPAQUE.fullmatch(str(film.get("pix_fmt"))) or any(x != "0" for x in tags_of(film, "alpha_mode")):
        out["alpha"] = f"its picture is transparent, or may be ({film.get('pix_fmt')}), and no package's is"
    if not CHROMA_HELD.fullmatch(str(film.get("pix_fmt"))):
        out["chroma"] = f"its picture has more colour detail than 4:2:0, or may have ({film.get('pix_fmt')}), and every encode is 4:2:0"
    return out


def gate_same(a, b):
    """Whether two values of records are one: of the same JSON type and equal, all the way down (1 is not true, nor 1.0)."""
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def probe_facts(st):
    """What a probe says of a stream that its record has to repeat: its kind, codec and language; of a video stream
    whether it is a cover, its size, its bit depth, its HDR10 metadata, Dolby Vision and two views; of sound its
    channels, one where the probe gives none, as a record writes it, and what it is by its codec and profile; of a
    subtitle its form; of an attachment whether it is a font."""
    kind, codec = st.get("codec_type"), st.get("codec_name")
    out = {"kind": kind, "codec": codec, "language": lang(gate_dict(st.get("tags")).get("language"))}
    if kind == "video":
        said = side_data(st)
        out.update(cover=attached_picture(st), width=st.get("width"), height=st.get("height"), bitDepth=bit_depth(st),
                   dolbyVision=dolby_vision(st), stereo3d=stereo3d(st),
                   hdr10Metadata=any(("Mastering display" in k or "Content light" in k) and set(x) > {"side_data_type"}
                                     for k, x in said))
    elif kind == "audio":
        out.update(channels=gate_digits(st.get("channels")) or 1, sound=sound_kind(codec, st.get("profile")))
    elif kind == "subtitle":
        out.update(form=subtitle_form(codec), styled=str(codec or "").lower() in STYLED_SUBS)
    elif kind == "attachment":
        out.update(font=font_named(gate_dict(st.get("tags")).get("mimetype"), gate_dict(st.get("tags")).get("filename")))
    return out


def record_facts(x):
    """The same of a stream of a source record. An attachment that is a font by its first bytes alone is no font by what
    its probe says, and its record says by which bytes (signature)."""
    kind = x.get("type")
    out = {"kind": kind, "codec": x.get("codec"), "language": (x.get("language"), x.get("languageRaw"))}
    if kind == "video":
        hdr = gate_dict(x.get("hdr"))
        out.update(cover=gate_dict(x.get("dispositions")).get("attachedPic", False), width=x.get("width"),
                   height=x.get("height"), bitDepth=x.get("bitDepth"), dolbyVision=hdr.get("format") == "dolby-vision",
                   stereo3d=x.get("stereo3d"),
                   hdr10Metadata=bool(hdr.get("masteringDisplay") or hdr.get("contentLightLevel")))
    elif kind == "audio":
        out.update(channels=x.get("channels"), sound=(x.get("lossless"), x.get("objectAudio")))
    elif kind == "subtitle":
        out.update(form=x.get("form"), styled=x.get("styled"))
    elif kind == "attachment":
        out.update(font=x.get("role") == "font" and not x.get("signature"))
    return out


def record_against_probe(record, probe):
    """Why a source record is not the one of the probe kept beside it, or None: the two list the same streams, by their
    index, and the record says of each what the probe does (probe_facts, record_facts). A stream the record leaves out
    would be lost without a word."""
    streams, of = gate_dict(record).get("streams"), gate_dict(probe).get("streams")
    if not isinstance(streams, list) or not isinstance(of, list) or not all(isinstance(x, dict) for x in streams + of):
        return "the streams of its record, or of its probe, can't be read"
    mine, theirs = ([gate_count(x.get("index")) for x in side] for side in (streams, of))
    if None in mine + theirs or len(set(mine)) < len(mine) or len(set(theirs)) < len(theirs):
        return "a stream of its record, or of its probe, has no index of its own"
    if set(mine) != set(theirs):
        return "its record and its probe do not list the same streams: " \
            + ", ".join(str(i) for i in sorted(set(mine) ^ set(theirs)))
    told = {gate_count(x.get("index")): record_facts(x) for x in streams}
    for st in of:
        i = gate_count(st.get("index"))
        facts = probe_facts(st)
        if told[i]["kind"] != facts["kind"]:
            return f"stream {i} is {facts['kind']} by its probe, {told[i]['kind']} by its record"
        other = [k for k in facts if not gate_same(facts[k], told[i][k])]
        if other:
            return f"its record says otherwise than its probe of stream {i}: {', '.join(other)}"
    return None


# The lowest release of ffprobe a probe is taken from: an older one has no word for object sound (6.1) or a second view (7.1), and lists
# neither as if there were none.
FFPROBE_LEAST = (7, 1)


def probe_unsure(record, probe):
    """Why the probe kept beside a source record may not say all that its file holds, or None: it holds an error; it lists other than as
    many streams as its format counts (nb_streams), or that count can't be read; or the record doesn't say that an ffprobe of FFPROBE_LEAST
    or later wrote it (probe.version, the first line of ffprobe -version), a build without a release's number too."""
    many, listed = gate_digits(gate_dict(probe.get("format")).get("nb_streams")), len(probe["streams"])
    if "error" in probe:
        return "its probe holds an error: it was not read to its end"
    if many != listed:
        return f"its probe lists {listed} streams, and counts {'none' if many is None else many}"
    version = gate_dict(record.get("probe")).get("version")
    release = re.match(r"ffprobe version n?([0-9]{1,3})\.([0-9]{1,3})(?![0-9])", version) if isinstance(version, str) else None
    if not release or tuple(map(int, release.groups())) < FFPROBE_LEAST:
        return f"its probe is not known to be of an ffprobe of {'.'.join(map(str, FFPROBE_LEAST))} or later ({version!r})"
    return None


def track_essence(audio, subs, closed_captions):
    """What a file's or a package's tracks are for, the same for both."""
    def langs(items, purposes):
        return sorted({lang(x.get("language"))[0] for x in items if x.get("purpose") in purposes and x.get("language")})
    return {"commentarySubtitles": sum(1 for x in subs if x.get("purpose") == "commentary"),
            "audioDescriptionTracks": sum(1 for x in audio if x.get("purpose") == "description"),
            "sdhSubtitleLanguages": langs(subs, ("sdh",)),
            "forcedSubtitleLanguages": langs(subs, ("forced", "signs-songs")),
            "closedCaptions": bool(closed_captions)}


def most_channels(tracks):
    """The most channels a track has, 0 of no track; None where a track doesn't say how many it has."""
    counts = [gate_count(x.get("channels")) for x in tracks]
    return None if None in counts else max(counts, default=0)


def source_essence(streams, chapters, off=None, plan=None):
    """What a file carries, reduced to what a package can fail to carry. Its closed captions are its
    first picture's, or a stream's that is closed captions of its own (closedCaptions of a subtitle or
    data stream), and known (closedCaptionsKnown) where such a stream or the picture's caption signature
    (captionSignature) says them, or where the picture's caption read tells them — a window or the scan of its
    packets shows them, or every window was read and none does, AND a scan of every packet of it (captionScan)
    found no caption signature, of a file on the closed lists of how captions are carried (off,
    its off_list, empty): of a stream read in windows alone, however many of them, of one a window of which could
    not be read (no frames, captions false) and none
    shows them, or of a file off the lists, closedCaptions false says nothing was seen, not that there is
    nothing, and the deletion gate keeps the original for it.
    Its picture is in fields (interlaced) where its field order marks it so (tt, bb, tb, bt) or a caption
    window of it counted interlaced frames (windows_count_fields). The picture's read tells none as
    read_tells_none holds it over the plan's span of its probe (plan, plan_of): six at their places, on
    frames of their own, each of half its packets and 24 frames, or the whole picture, and the scan (captions_known)."""
    streams = [x for x in gate_list(streams) if isinstance(x, dict)]
    a, sub = ([x for x in streams if x.get("type") == kind] for kind in ("audio", "subtitle"))
    v0 = picture_of(streams) or {}
    hdr = gate_dict(v0.get("hdr"))
    most = most_channels(a)
    words = lambda items: sorted({x["language"] for x in items if x.get("language") and isinstance(x["language"], str)})
    return {
        "maxAudioChannels": most, "surround": None if most is None else most > 2,
        "losslessAudio": any(x.get("lossless") for x in a),
        "objectAudio": any(x.get("objectAudio") in ("atmos", "dts-x") for x in a),
        "maxVideoHeight": v0.get("height"), "videoBitDepth": v0.get("bitDepth"),
        "hdr10Metadata": bool(hdr.get("masteringDisplay") or hdr.get("contentLightLevel")),
        "dolbyVision": hdr.get("format") == "dolby-vision", "stereo3d": bool(v0.get("stereo3d")),
        "interlaced": (v0.get("fieldOrder") or "progressive") not in ("progressive", "unknown", None)
        or "captionWindows" in v0 and windows_count_fields(v0.get("captionWindows")),
        "audioLanguages": words(a), "subtitleLanguages": words(sub),
        "subtitleTracks": len(sub), "imageSubtitles": any(x.get("form") == "image" for x in sub),
        "styledSubtitles": any(x.get("styled") for x in sub),
        "fonts": any(x.get("type") == "attachment" and x.get("role") == "font" for x in streams),
        "chapters": bool(chapters),
        "commentaryTracks": sum(1 for x in a if x.get("purpose") == "commentary"),
        **track_essence(a, sub, v0.get("closedCaptions", False)
                        or any(x.get("closedCaptions") for x in streams if x.get("type") in ("subtitle", "data"))),
        **({"closedCaptionsKnown": True} if captions_known(streams, off, plan) else {}),
    }


def says_hdr10(videos):
    """Whether the top one of a package's video renditions is in PQ, and every one of them in PQ says that it carries the original's HDR10
    metadata (hdr10Metadata), as the packager read it from the stream's side data and its first frames."""
    pq = [x for x in videos if x.get("videoRange") == "PQ"]
    return bool(pq) and pq[0] is videos[0] and all(x.get("hdr10Metadata") is True for x in pq)


def package_essence(man, source=None, streams=None):
    """What a package carries, in the terms of a source's essence. The 5.1 companions under
    renditions.audioSurround count for the channels and the languages it carries; a track is counted
    once, by its stereo rendition, for what a track is for. A top video rendition that is the
    original's own stream, copied (encoder 'copy'), in PQ, carries the HDR10 metadata in its bitstream
    when the original — source, its essence — had it, and so does a package every video rendition of
    which in PQ, the top one among them, says its init segment carries the original's (hdr10Metadata),
    encoded or not. One in PQ that says nothing of it — one whose init segment could not take it — and
    anything else re-encoded is taken to have lost it.

    A package has closed captions when its top video rendition says its own stream carries them
    (closedCaptions): CEA-608/708 captions in the stream's SEI, as the packager read them from the
    rendition's frames — a copy of the original's stream keeps the original's, an encode those
    its encoder wrote. The top rendition is the package's full picture, as a source's essence has the
    captions of its first video stream: what a lower rung lacks, the top one still carries. A top
    rendition that says nothing of them has none, and neither has the package.

    A package that says what its picture is as far as fields go (scan) has what was done of it (scan: its done),
    and none says nothing of it.

    A package has styled subtitles when a subtitle keeps its styled original (styled), and fonts when
    it lists a font file (fonts). Where the source's streams are given — a source record's streams —
    it has them only when it carries them for every stream that has them: each styled subtitle stream
    by a subtitle made from it that keeps its original, each font attachment by a font file taken from
    it, both by sourceStreamIndex. A styled track kept as WebVTT alone, or a font left out, so leaves
    the package without them, and the deletion gate names them. Of a package of several originals, where none are
    given, one is enough: which of them it lacks, the gate says of each by itself (tracks_lost)."""
    man = gate_dict(man)
    ren = gate_dict(man.get("renditions"))
    vids, auds, more, subs, files = ([x for x in gate_list(v) if isinstance(x, dict)] for v in (
        ren.get("video"), ren.get("audio"), ren.get("audioSurround"), man.get("subtitles"), man.get("fonts")))
    every = auds + more
    v0 = vids[0] if vids else {}
    codec = v0.get("codec") if isinstance(v0.get("codec"), str) else ""
    copied_pq = v0.get("encoder") == "copy" and v0.get("videoRange") == "PQ"
    named = lambda x: isinstance(x.get("path"), str) and bool(x["path"].strip())
    styled = {gate_count(x.get("sourceStreamIndex")) for x in subs if named(gate_dict(x.get("styled")))
              and x["styled"].get("format") in STYLED_FORMATS}
    fonts = {gate_count(x.get("sourceStreamIndex")) for x in files if named(x)}
    most = most_channels([dict(x, channels=x.get("channels") or 0) for x in every])
    words = lambda items: sorted({lang(x["language"])[0] for x in items if x.get("language")})
    done = gate_dict(man.get("scan")).get("done")

    def carried(taken, has):
        # every stream of the source that has it is one the package took it from
        return bool(taken) and (streams is None or all(gate_count(x.get("index")) in taken - {None} for x in gate_list(streams)
                                                       if isinstance(x, dict) and has(x)))

    return {
        "maxAudioChannels": most, "surround": None if most is None else most > 2,
        "losslessAudio": False, "objectAudio": False, "maxVideoHeight": v0.get("height"),
        "videoBitDepth": 10 if codec.startswith(("hev1.2", "hvc1.2")) else (8 if codec else None),
        "hdr10Metadata": bool((copied_pq or says_hdr10(vids)) and gate_dict(source).get("hdr10Metadata")),
        "dolbyVision": False,
        "stereo3d": False, "interlaced": False,
        "audioLanguages": words(every), "subtitleLanguages": words(subs),
        "subtitleTracks": len(subs),
        "imageSubtitles": any(x.get("format") in IMAGE_FORMATS for x in subs),
        "styledSubtitles": carried(styled, lambda x: x.get("type") == "subtitle" and x.get("styled")),
        "fonts": carried(fonts, lambda x: x.get("type") == "attachment" and x.get("role") == "font"),
        "chapters": False,
        "commentaryTracks": sum(1 for x in auds if x.get("purpose") == "commentary"),
        **track_essence(auds, subs, v0.get("closedCaptions") is True),
        **({"scan": done.strip()} if isinstance(done, str) and done.strip() else {}),
    }


# The keys of the gate no person's answer lets an original go by: its closed captions and its fields (ADR-0015), and what
# is not known because the records can't be held to each other (records), or the package is not there to stand for it
# (package), not known to be as long (duration), not known to be made of every original of its version, or its picture of
# their film (sources), or its
# picture is not an encode of a known encoder (copiedPicture): what proves a package's picture whole is that its frames
# were decoded and encoded, and nothing proves it of a copy; or a sound that is not known to start where it did (soundStart),
# or a picture not known to have all its pictures (pictures): a film out of step, or with a hole in it, is no whole one. Every
# other key is a loss a person may accept by its name.
CARRIED_KEYS = ("closedCaptions", "interlaced")
NEVER_ACCEPTED = (*CARRIED_KEYS, "package", "records", "duration", "copiedPicture", "sources", "soundStart", "pictures")
# The encoders a rendition's encoder may name.
ENCODERS = ("hevc_nvenc", "h264_nvenc", "libx265", "libx264")


def essence_against(stated, computed, skip=()):
    """Which keys of an essence as a record states it are not what its own record makes of it (computed): left out,
    another value, or one the record gives no reason for. skip, those another rule holds. All of them where the essence
    is no object."""
    stated = gate_dict(stated)
    return sorted(k for k in set(stated) | set(computed) if k not in skip
                  and not (k in stated and k in computed and gate_same(stated[k], computed[k])))


def source_against(record, probe):
    """Why what a source record says its original carries can't be relied on, or None: it is not the record of the probe
    kept beside it (record_against_probe), that probe may not say all (probe_unsure), or its stated essence is not what its own streams and the probe's chapters
    make (source_essence). What it knows of its closed captions is gate_holds' to hold."""
    if not isinstance(record, dict):
        return "a source record of it can't be read"
    why = record_against_probe(record, probe) or probe_unsure(record, probe)
    if why:
        return why
    other = essence_against(record.get("essence"), source_essence(record.get("streams"), gate_dict(probe).get("chapters")),
                            ("closedCaptionsKnown",))
    return "the essence its record states is not what its streams and its probe say: " + ", ".join(other) if other else None


def package_against(package, essence, streams):
    """Why what a package record says it carries can't be relied on, or None: its stated essence is not what its own
    renditions, subtitles and fonts make (package_essence) for the original of essence, whose record's streams are
    streams."""
    other = essence_against(gate_dict(package).get("essence"), package_essence(package, essence, streams))
    return "the essence its package states is not what its renditions, subtitles and fonts say: " + ", ".join(other) \
        if other else None


def package_standing(package, marker, record_sha, sums_sha):
    """Why the package of a version does not stand for an original, or None where it does: its record (package) is
    there and can be read; it is finished, the text of its .complete marker (marker, None: there is none) being the
    sha256:<hex> of package.json (record_sha); it is not stale (state is complete); and its checksums are filled and
    are the file beside it (sums_sha, the sha256:<hex> of checksums.sha256, None: there is none), none pending."""
    if not isinstance(package, dict):
        return "it has no package, or one that can't be read"
    if not isinstance(marker, str) or not isinstance(record_sha, str) or marker.strip() != record_sha:
        return "its package is not finished: no .complete beside it that names its record"
    if package.get("state") != "complete":
        return f"its package is {package.get('state')!r}, not complete"
    sums = gate_dict(package.get("checksums"))
    if "pending" in sums or not isinstance(sums.get("sha256"), str):
        return "the checksums of its package are pending"
    if sums["sha256"] != sums_sha:
        return "the checksums file of its package is not there, or not the one its record names"
    return None


# The range a picture's light is coded in, by ffprobe's color_transfer: the VIDEO-RANGE of a rendition of the same. Any
# other word is of no range known here; none at all, or unknown, is SDR but of a Dolby Vision picture, one with HDR10 metadata, or one
# whose primaries or matrix are of another than SDR: each of them none, unknown or one of these.
PQ_TRANSFERS = ("smpte2084",)
HLG_TRANSFERS = ("arib-std-b67",)
SDR_TRANSFERS = ("bt709", "smpte170m", "smpte240m", "bt470m", "bt470bg", "bt1361e", "iec61966-2-1", "iec61966-2-4",
                 "bt2020-10", "bt2020-12")
SDR_PRIMARIES = ("bt709", "bt470m", "bt470bg", "smpte170m", "smpte240m", "film")
SDR_MATRICES = ("bt709", "fcc", "bt470bg", "smpte170m", "smpte240m", "gbr")
# How far a width may lie under the original's and be the same: an encoder rounds a side to an even number.
WIDTH_SLACK = 2
# What says no ratio of a picture's samples: they are taken as square then.
NO_RATIO = (None, "0:1", "N/A")


def lit(st):
    """Whether a stream or a frame lists HDR10 metadata among its side data, whatever that says."""
    return any("Mastering display" in kind or "Content light" in kind for kind, _ in side_data(st))


def frames_told(scans):
    """What the first frame of a picture says by each scan of its packets (firstFrame), in the words of a probe's stream, None of a scan that
    doesn't say it."""
    return [{"color_primaries": x["primaries"], "color_transfer": x["transfer"], "color_space": x["matrix"], "side_data_list": [
        {"side_data_type": kind} for kind in x["sideData"]]} if x else None for x in (scan.get("firstFrame") for scan in scans)]


def video_range(film, frames=()):
    """PQ, HLG or SDR, the range of a probe's picture stream, None where that isn't told. The probe gives what the container says, where it says
    anything, and the stream may say another: frames are its first frame's own words (frames_told), and the wider range counts. PQ and
    HLG both, or a word that is none of a range known here, tell none, and neither does one of them that names no transfer and has a sign of
    another range than SDR, unless another names PQ or HLG."""
    names, untold = set(), False
    for x in (film, *frames):
        transfer = x.get("color_transfer")
        name = next((name for name, words in (("PQ", PQ_TRANSFERS), ("HLG", HLG_TRANSFERS), ("SDR", SDR_TRANSFERS)) if transfer in words), None)
        if name:
            names.add(name)
        elif transfer not in (None, "unknown"):
            return None
        else:
            untold = untold or x.get("color_primaries") not in (None, "unknown", *SDR_PRIMARIES) \
                or x.get("color_space") not in (None, "unknown", *SDR_MATRICES) or dolby_vision(x) or lit(x)
    wide = names & {"PQ", "HLG"}
    return None if len(wide) > 1 or untold and not wide else wide.pop() if wide else "SDR"


def shown_width(width, ratio):
    """The width a picture is shown at, its samples as wide as ratio says ('64:45'; none or 0:1: as wide as high), or None
    where either can't be read."""
    width = gate_count(width)
    if width is None or ratio in NO_RATIO:
        return width
    m = re.fullmatch(r"([0-9]{1,9}):([0-9]{1,9})", ratio) if isinstance(ratio, str) else None
    return width * int(m.group(1)) / int(m.group(2)) if m and int(m.group(1)) and int(m.group(2)) else None


def square(ratio):
    """Whether a ratio of samples shown_width can read says they are as wide as high, or none says otherwise."""
    return ratio in NO_RATIO or len(set(ratio.split(":"))) == 1


def rate_of(value):
    """Frames a second as a package gives them, a ratio ('24000/1001') or a decimal ('23.976'), None for neither."""
    step = frame_step_of({"avg_frame_rate": value})
    if step is not None:
        return 1 / step
    return float(value) if isinstance(value, str) and re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,9})?", value) and float(value) > 0 else None


def sound_length(st, plan):
    """How far after the start of the picture (plan's) a sound of a probe ends, in seconds, or None where the probe says
    nothing of its own length: its start and duration, else the longest DURATION tag Matroska gives it (h:mm:ss), which
    counts from the start of the file and is taken whole. A tag of 0 is one nobody filled in, and one that can't be read
    hides none that can: a picture's have to be read all (tag_end), as its end is moved by them; a sound's only say more."""
    length = gate_seconds(st.get("duration"))
    if length is not None and length > 0:
        start = gate_seconds(st.get("start_time"))
        return (plan["start"] if start is None else start) + length - plan["start"]
    ends = []
    for k, v in gate_dict(st.get("tags")).items():
        if str(k).lower().startswith("duration"):
            m = re.fullmatch(r"([0-9]{1,6}):([0-9]{2}):([0-9]{2}(?:\.[0-9]{1,12})?)", v) if isinstance(v, str) else None
            if m:
                ends.append(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)))
    return max((x for x in ends if x > 0), default=None)


def lengths_of(record, probe):
    """(picture, {index of a sound: its length}, file, tolerance) of an original in seconds: the plan's span of its
    picture, each of its sounds (sound_length; one the probe gives no length, or that ends before the picture starts, is as
    long as the file), the longest of
    those and what the container says, and how far a package may be off (caption_tolerance). None without a plan."""
    plan = plan_of(probe, gate_dict(gate_dict(record).get("container")).get("durationMs"), gate_dict(record).get("file"))
    if plan is None:
        return None
    picture = plan["end"] - plan["start"]
    whole = max(picture, gate_seconds(gate_dict(probe.get("format")).get("duration")) or 0)
    sounds = {gate_count(st.get("index")): sound_length(st, plan) for st in gate_list(probe.get("streams"))
              if isinstance(st, dict) and st.get("codec_type") == "audio"}
    sounds = {i: whole if n is None or n <= 0 else n for i, n in sounds.items()}
    return picture, sounds, max([whole, *sounds.values()]), caption_tolerance(plan)


def rendition_lasts(rendition, least, most, slack):
    """Whether a rendition of a package has segments, and its last ends (durationMs) from least to most seconds after its
    start, within slack."""
    ends = gate_number(rendition.get("durationMs"))
    return ends is not None and (gate_count(rendition.get("segments")) or 0) > 0 and least - slack <= ends / 1000 <= most + slack


def sounds_end(of):
    """{index of a sound: where it ends} in a package of the originals of lengths_of, joined in their order: in the last of
    them that has it, behind the whole length of each before it."""
    ends, before = {}, 0
    for _, sounds, whole, _ in of:
        ends.update({i: before + n for i, n in sounds.items()})
        before += whole
    return ends


def length_lost(records, probes, package):
    """Why the package of a version isn't as long as its originals, or None: the length it states, the end of its top video
    rendition's last segment, and of every rendition of a sound of theirs, are the originals' own (lengths_of), of
    several joined in their order, each behind the whole of the one before, its longest stream: the picture ends where the
    last one's does, a sound where it does in the last that has it (sounds_end), within the tolerance of each. A length
    that is missing, 0 or can't be read is not."""
    of = [lengths_of(r, p) for r, p in zip(records, probes)]
    if not of or None in of:
        return "how long the original is can't be told"
    whole, slack = (sum(x[i] for x in of) for i in (2, 3))
    picture, sounds = whole - of[-1][2] + of[-1][0], sounds_end(of)
    length = gate_number(package.get("durationMs"))
    if length is None or not picture - slack <= length / 1000 <= whole + slack \
            or length / 1000 < max([picture, *sounds.values()]) - slack:
        return f"the package says it is {package.get('durationMs')!r} ms long, the original is {whole:.3f} s"
    ren = gate_dict(package.get("renditions"))
    top = gate_dict(next(iter(gate_list(ren.get("video"))), None))
    if not rendition_lasts(top, picture, whole, slack):
        return f"its top video rendition does not say that it lasts to the end ({top.get('durationMs')!r} ms)"
    for a in map(gate_dict, gate_list(ren.get("audio")) + gate_list(ren.get("audioSurround"))):
        i = gate_count(a.get("sourceStreamIndex"))
        if i in sounds and not rendition_lasts(a, sounds[i], whole, slack):
            return f"its rendition of sound {i} does not say that it lasts to the end ({a.get('durationMs')!r} ms)"
    return None


def of_original(x, source, several):
    """Whether a rendition, a script or a font of a package is of the original source: it names it (sourceIds), or names none where
    there is one original alone (several false)."""
    return source in gate_list(x.get("sourceIds")) or not several and "sourceIds" not in x


def renditions_of(st, package, source, several):
    """(the renditions a package has of a sound or a subtitle st of an original's probe, those of them in its language), a language
    the original doesn't tell being any: of its stream (sourceStreamIndex) and of that original (of_original). A subtitle made from a
    file beside the original is of no stream."""
    ren, i, told = gate_dict(package.get("renditions")), gate_count(st.get("index")), lang(gate_dict(st.get("tags")).get("language"))[0]
    entries = gate_list(ren.get("audio")) + gate_list(ren.get("audioSurround")) if st.get("codec_type") == "audio" \
        else [x for x in gate_list(package.get("subtitles")) if "fromSidecar" not in gate_dict(x)]
    of = [x for x in map(gate_dict, entries) if i is not None and gate_count(x.get("sourceStreamIndex")) == i and of_original(x, source, several)]
    return of, [x for x in of if told in (None, "und") or lang(x.get("language"))[0] == told]


def scripts_of(entries, source, several):
    """The scripts the subtitles entries of a package keep beside them (styled) of the original source: each a file, in one of
    STYLED_FORMATS."""
    return [x for x in (gate_dict(y.get("styled")) for y in entries) if isinstance(x.get("path"), str) and x["path"].strip()
            and x.get("format") in STYLED_FORMATS and of_original(x, source, several)]


def as_form(x, pictures):
    """Whether a subtitle of a package is one of pictures, where pictures says so, or one of text."""
    return isinstance(x.get("format"), str) and (x["format"] in IMAGE_FORMATS) == pictures


def tracks_lost(probe, package, source=None, several=False):
    """The streams of an original its package has none of, {key: why}, each by its index in the probe. A sound or a
    subtitle needs a rendition that names it (sourceStreamIndex), in its language where it has one, a sound with as many
    channels, a subtitle of pictures as pictures and one of text as text; a subtitle made from a file beside the
    original, or attached, stands for no stream. A styled subtitle needs its script beside that (styled), and a font its
    file, each by the same index. An attachment that is no font, a cover, and a stream of data but an MP4's chapter track
    have no place in a package.

    source is the original's sourceId, and several whether the package is made of more than it: each of them has a stream
    of that index then, and another sound or subtitle there, perhaps. So the key names the original too (audioTrack:<sourceId>:3),
    and a rendition of a sound, a subtitle, a script and a font each have to say which of them they are of (sourceIds): all whose
    stream was joined in it, or the one it was taken from."""
    found, out = {}, {}
    named = lambda x: isinstance(x.get("path"), str) and bool(x["path"].strip())  # noqa: E731
    for st in map(gate_dict, gate_list(gate_dict(probe).get("streams"))):
        i, kind, codec = gate_count(st.get("index")), st.get("codec_type"), st.get("codec_name")
        told, facts = lang(gate_dict(st.get("tags")).get("language"))[0], probe_facts(st)
        of, same = renditions_of(st, package, source, several)
        if kind == "audio":
            most, had = most_channels(same), gate_digits(st.get("channels"))
            if not same:
                found["audioTrack", i] = f"no rendition is of sound {i} ({codec}, {told})"
            elif not had or most is None or most < had:
                found["audioChannels", i] = f"sound {i} has {had or 'an untold number of'} channels, its renditions {most} at most"
        elif kind == "subtitle":
            pictures = subtitle_form(codec) == "image"
            if not any(as_form(x, pictures) for x in same):
                found["subtitleTrack", i] = f"no subtitle is of stream {i} ({codec}, {told}), as {'pictures' if pictures else 'text'}"
            if facts["styled"] and not scripts_of(of, source, several):
                found["styledSubtitle", i] = f"no subtitle keeps the script of the styled stream {i} ({codec}, {told})"
        elif kind == "attachment" and facts["font"]:
            if i is None or not any(gate_count(x.get("sourceStreamIndex")) == i and named(x) and of_original(x, source, several)
                                    for x in map(gate_dict, gate_list(package.get("fonts")))):
                found["font", i] = f"no font file is of attachment {i} ({codec})"
        elif kind == "attachment" or kind == "video" and attached_picture(st):
            found["attachment", i] = f"attachment {i} ({codec}) is no font, and in no package"
        elif kind not in ("video", "attachment") and not chapter_track(st, probe):
            found["dataStream", i] = f"stream {i} ({kind}, {codec}) is in no package"
    for (key, i), why in found.items():
        out[f"{key}:{source}:{i}" if several else f"{key}:{i}"] = why
    return out


def frame_lost(frame):
    """What the first frame of an original's picture has (frame, of frames_told) that no package keeps, {key: why}: Dolby Vision, two views, HDR10+,
    and side data that is on no list (FRAME_SIDE_DATA)."""
    out = {key: f"its first frame has {what}, which no package does" for key, has, what in (
        ("dolbyVision", dolby_vision, "Dolby Vision"), ("stereo3d", stereo3d, "a word of two views"), ("hdr10Plus", probe_hdr10plus, "HDR10+")) if has(frame)}
    other = [kind or "without a name" for kind, _ in side_data(frame) if kind not in FRAME_SIDE_DATA]
    if other:
        out["pictureMetadata"] = f"its first frame has what no package keeps: {', '.join(other)}"
    return out


def top_step_of(film, container):
    """One over the frame rate the top rendition of a package is held to (frameRate), None where the probe of the original
    (film, its picture) doesn't tell it. It is the plan's frame step (frame_step_of), the average, where the probe's two rates
    agree within RATE_SLACK. An r_frame_rate above the average is the one: the original's rate varies, and a package at the
    average may have fewer pictures than its fastest part. An original whose probe says no r_frame_rate is not known to have one
    rate.

    An r_frame_rate below the average by more than RATE_SLACK doesn't tell the rate either: ffprobe takes it from the pictures
    at the start, so a file that gets faster later has the slower rate there, and no rate is known that keeps its pictures.
    Only where the average has no more than one picture more than r_frame_rate holds in the length of the stream (its duration,
    which the probe then has to say) is it one rate: a last picture that lasts shorter than the others, and times rounded to
    milliseconds, leave that much in a short file.

    MPEG-1 alone has, at one rate, an r_frame_rate of twice it in a transport and a program stream (container, the probe's
    format_name): ffprobe takes it there from the rate the stream states, and counts fields. MPEG-1 has neither field pictures
    nor repeated fields, so exactly twice the average is one rate. In any other container it is read as any codec's."""
    step, fastest = frame_step_of(film), frame_step_of({"avg_frame_rate": film.get("r_frame_rate")})
    if step is None or fastest is None:
        return None
    streamed = film.get("codec_name") == "mpeg1video" and container in CONTAINERS[2:4]
    if streamed and abs(step / fastest - 2) <= 2 * RATE_SLACK:
        return step
    if step > fastest * (1 + RATE_SLACK):
        return fastest
    if fastest > step * (1 + RATE_SLACK):
        seconds = gate_seconds(film.get("duration"))
        if seconds is None or seconds <= 0 or seconds * (1 / step - 1 / fastest) > 1 + RATE_SLACK:
            return None
    return step


def picture_lost(probe, package, frames=()):
    """What the top video rendition of a package doesn't have as the original's picture does, {key: why}: its frame rate
    (frameRate, top_step_of), which is no higher either, as frames that were made up or a wrong count are no picture of it; its width as
    shown (maxVideoWidth) and its range (videoRange), by its probe and its first frame (frames, of frames_told: one for each scan that
    read it, None for one that doesn't say). What either doesn't say is lost. So is the HDR10 metadata of a picture in PQ whose
    probe lists none, or of one whose first frame has it (hdr10Metadata), as it may lie in the stream alone, unless the package says that
    it has it (says_hdr10); and what picture_unseen and frame_lost name.

    The package's picture has the original's shape, width to height as shown, but for WIDTH_SLACK of each side, and the original's own is
    the one its probe says it is shown in (display_aspect_ratio), where it says one: maxVideoWidth.

    Where the original's samples are not square the package states the ratio of its own (sampleAspectRatio, 1:1 where they
    were made square): one that says nothing may be shown too narrow or too wide. And it is no wider than its height allows
    then, as a width that was written as shown would count the ratio twice."""
    film, out = film_of(probe), {}
    if film is None:
        return out
    top = gate_dict(next(iter(gate_list(gate_dict(package.get("renditions")).get("video"))), None))
    step, rate = top_step_of(film, gate_dict(gate_dict(probe).get("format")).get("format_name")), rate_of(top.get("frameRate"))
    if step is None or rate is None or not 1 - RATE_SLACK <= rate * step <= 1 + RATE_SLACK:
        out["frameRate"] = (f"the original has {film.get('avg_frame_rate')} frames a second, its r_frame_rate is "
                            f"{film.get('r_frame_rate')}, its package has {top.get('frameRate')!r}")
    told, ratio, shown = film.get("sample_aspect_ratio"), top.get("sampleAspectRatio"), film.get("display_aspect_ratio")
    had, has = shown_width(film.get("width"), told), shown_width(top.get("width"), ratio)
    high, less = gate_count(film.get("height")), gate_count(top.get("height"))
    if had is None or has is None or has + WIDTH_SLACK < had:
        out["maxVideoWidth"] = f"the original is shown {had} wide, its package {has}"
    elif not square(told) and (ratio in NO_RATIO or not high or not less or has * high > (had + WIDTH_SLACK) * less):
        out["maxVideoWidth"] = f"the original's samples are {told}, {had} x {high} as shown, its package's {ratio!r}, {has} x {less}"
    elif not high or not less or has * high > (had + WIDTH_SLACK) * (less + WIDTH_SLACK) or had * less > (has + WIDTH_SLACK) * (high + WIDTH_SLACK):
        out["maxVideoWidth"] = f"the original is shown {had} x {high}, its package {has} x {less}: another shape"
    elif shown not in NO_RATIO and abs((shown_width(high, shown) or 0) - had) > WIDTH_SLACK:
        out["maxVideoWidth"] = f"the original's samples are {told}, {had} x {high} as shown, and its probe says it is shown {shown}"
    seen = [x for x in frames if x]
    light = video_range(film, seen)
    if light is None or top.get("videoRange") != light:
        out["videoRange"] = f"the original's range is {light or 'not told'}, its package's {top.get('videoRange') or 'not told'}"
    elif len(seen) < len(frames):
        out["videoRange"] = "whether its first frame is of the range its probe says is not known: the scan of its packets doesn't say it"
    videos = [x for x in gate_list(gate_dict(package.get("renditions")).get("video")) if isinstance(x, dict)]
    if any(map(lit, seen)) and not says_hdr10(videos):
        out["hdr10Metadata"] = "its first frame has HDR10 metadata, and its package doesn't say that it has it"
    elif light == "PQ" and not probe_facts(film)["hdr10Metadata"] and not says_hdr10(videos):
        out["hdr10Metadata"] = "whether its picture has HDR10 metadata is not known: its probe lists none, which may lie in the stream alone"
    out.update(picture_unseen(film))
    for frame in seen:
        for key, why in frame_lost(frame).items():
            out.setdefault(key, why)
    return out


def picture_of_another(probes, package):
    """Why the top video rendition of a package is not known to be made of its originals' film, or None: it names the stream it was
    made of (sourceStreamIndex), and that is the film's (film_of) in every one of them. A cover's, or no stream at all, is a
    picture of who knows what."""
    top = gate_dict(next(iter(gate_list(gate_dict(package.get("renditions")).get("video"))), None))
    made = gate_count(top.get("sourceStreamIndex"))
    for film in filter(None, map(film_of, probes)):
        if made is None or made != gate_count(film.get("index")):
            return f"its top video rendition is made of stream {top.get('sourceStreamIndex')!r}, and the original's film is stream {film.get('index')!r}"
    return None


def copied_picture(package):
    """Why the picture of a package is not known to be an encode of its original's, or None: the encoder of its top video
    rendition is none of ENCODERS - copy, one not known here, or none given."""
    top = gate_dict(next(iter(gate_list(gate_dict(package.get("renditions")).get("video"))), None))
    return None if top.get("encoder") in ENCODERS else \
        f"its top video rendition is not known to be encoded (encoder {top.get('encoder')!r}): nothing proves a copy whole"


def sources_unnamed(version, records, package):
    """Why the originals of a version are not known to be the ones its package was made of, or None: records are those of
    the sources the version names (sourceIds), each once and in its order; and a package of more than one names them all
    itself (its sourceIds, the same in the same order), as one made of the first file alone looks no different. One of one
    original names it, or its own scan names the file that was read (verified) and that is it: by neither it may be made
    of any file, whatever another package of the title proves. What it names it is held to, both."""
    ids = gate_dict(version).get("sourceIds")
    if not isinstance(ids, list) or not ids or not all(isinstance(i, str) and i for i in ids) or len(set(ids)) < len(ids):
        return "the originals its version was made from can't be read"
    if [gate_dict(r).get("sourceId") for r in records] != ids:
        return "the source records are not those its version names"
    if isinstance(package, dict) and (len(ids) > 1 or "sourceIds" in package) and package.get("sourceIds") != ids:
        return f"the version is made of {len(ids)} originals, and its package does not say that it is made of them"
    read = gate_dict(gate_dict(gate_dict(package).get("scan")).get("verified"))
    if ("qh1" in read or "sizeBytes" in read) and file_told(read) not in [file_recorded(gate_dict(r).get("file")) for r in records]:
        return "the file its package's scan read is none of the version's originals"
    if isinstance(package, dict) and "sourceIds" not in package and None in file_told(read):
        return "its package does not say what it was made of: neither its sources nor the file its scan read"
    return None


def chapters_lost(version, probes):
    """Why chapters of the originals are lost, or None: the version keeps the marks (chapters), and has fewer of them than
    the files, marks at one time counted once on either side. The chapter track of an MP4 is on the closed lists because of
    them."""
    had = sum(len({str(gate_dict(c).get("start_time", f"no time {n}")) for n, c in enumerate(gate_list(gate_dict(p).get("chapters")))}) for p in probes)
    kept = len({gate_count(gate_dict(c).get("startMs")) for c in gate_list(gate_dict(version).get("chapters"))} - {None})
    return f"the originals have {had} chapters, the version keeps {kept}" if kept < had else None


def chapters_hidden(probe, scans):
    """Why the probe of an original is not known to list all chapters of its file, or None: a scan of its packets that tells none
    (scans) counts the chapters a Matroska file holds (chapters), and it is another number, or no scan says it. A probe lists
    those of one time once and none in a chapter, and no field here says which edition one is of: none of them is in the
    version's record. A person may accept that, by the key chapters."""
    if gate_dict(gate_dict(probe).get("format")).get("format_name") != CONTAINERS[0]:
        return None
    listed = len(gate_list(probe.get("chapters")))
    held = next((x.get("chapters") for x in scans if x.get("chapters") != listed), listed)
    if held is None:
        return "how many chapters its file holds is not told by the scan of its packets"
    return None if held == listed else f"its file holds {held} chapters and its probe lists {listed}: it has more than one edition of them, chapters in a chapter, two at one time or some no probe reads"


def probe_hdr10plus(st):
    """Whether a probe's video stream lists the metadata of HDR10+ (SMPTE ST 2094-40)."""
    return any("2094-40" in kind for kind, _ in side_data(st))


def light_lost(record, probe, plan, scans):
    """Why the HDR10+ of an original's picture is lost, or None: its probe or a scan of its packets says it has it, or its
    range is PQ or not known and no scan that tells none looked for it and found none (hdr10plus). A probe seldom lists it, as
    it lies in the packets, and no package carries it. A picture in SDR or HLG has none but where something says so."""
    film = film_of(probe)
    if film is None:
        return None
    said = [gate_dict(x)["hdr10plus"] for x in scans if "hdr10plus" in gate_dict(x)]
    hdr = gate_dict(gate_dict(picture_of(gate_dict(record).get("streams"))).get("hdr"))
    if probe_hdr10plus(film) or hdr.get("format") == "hdr10plus" or any(x is not False for x in said):
        return "its picture carries HDR10+, which no package does"
    if video_range(film) in ("SDR", "HLG") or any(scan_tells_none(x, plan) for x in scans):
        return None
    return "whether its picture carries HDR10+ is not known: no scan of its packets looked for it"


def bytes_differ(plan, scans, packages):
    """Why the scan of an original's packets and the read-through of its frames are not known to be of the same bytes, or
    None: the scans that tell none give one sha256 of the whole file, and a package of the title whose read-through
    proves its frames whole (frames_proven) gives the same. None too where no scan tells none, or no package proves them:
    closedCaptions and interlaced hold it then."""
    seen = {x["sha256"] for x in scans if scan_tells_none(x, plan)}
    read = {gate_dict(gate_dict(k.get("scan")).get("verified")).get("sha256") for k in packages if frames_proven(k, plan)}
    return "its caption scan and the read-through of its frames read other bytes: their sha256 differ" \
        if len(seen) > 1 or seen and read and not seen & read else None


def file_unseen(probe):
    """What the probe of an original says of its file that can't be held to a package, {key: why}: a sound of which it isn't known whether
    it is lossless (losslessAudio, sound_told), and more than one programme, or no count of them (programs): a package is of one."""
    out, many = {}, gate_digits(gate_dict(gate_dict(probe).get("format")).get("nb_programs"))
    for st in map(gate_dict, gate_list(gate_dict(probe).get("streams"))):
        if st.get("codec_type") == "audio" and not sound_told(st.get("codec_name"), st.get("profile")):
            out["losslessAudio"] = f"whether sound {st.get('index')} ({st.get('codec_name')}, {st.get('profile')}) is lossless is not known"
    listed = len(gate_list(gate_dict(probe).get("programs")))
    if many is None or max(many, listed) > 1:
        out["programs"] = f"the file has {'an untold number of' if many is None else max(many, listed)} programmes, and a package is of one"
    return out


# How many milliseconds a sound may start earlier or later in a package than in its original, against the picture, by either of two readings:
# with the samples the original's codec put in front of it and without them. Which of the two a package was made of goes by the release of
# ffmpeg that read the original, so a right package has all of them between the two (AC-3 and E-AC-3 5 ms, Opus 7, MP3 23, AAC 21 at 48 kHz
# and 43 at 24 kHz, HE-AAC 44 at 48 kHz, and 88 at 24 kHz, which is always kept), and a millisecond of rounding on either side. 50 lies just
# above that, and is hardly more than one picture of a film (42 ms). The defect known counts the delay of reordered pictures on one side alone, two pictures as a rule: 83 ms at 24
# pictures a second, 80 at 25, 67 at 29.97, all seen. Above 40 pictures a second two are less, 40 ms at 50 and 33 at 60, and aren't.
SOUND_APART_MS = 50
# How many pictures the top rendition of a package may have fewer, or more, than each original: one at either end, which one decoder hands on
# and another doesn't, as the last of a file cut off. One that is lost elsewhere counts for one of them.
PICTURE_ENDS = 2
# How many cues of a text subtitle may have no text left: so many, or this share of them. A file has a few lines of nothing but a tag or a
# space, and each of them is a cue; a conversion that lost the text leaves many of them so, or all.
EMPTY_CUES, EMPTY_SHARE = 2, 0.02


def gate_whole(v):
    """v where it is a whole number of either sign, no boolean, and none a signed 64-bit one can't hold, else None."""
    return v if isinstance(v, int) and not isinstance(v, bool) and abs(v) <= GATE_COUNT_MAX else None


def sound_shifted(probes, package, starts):
    """Why a sound of a package is not known to start where it does in its original, or None: of every rendition of it, where it starts after
    the top video rendition (startMs of both) is where the sound starts after the picture in the original by the scan of its packets (starts:
    starts_told of the first original), within SOUND_APART_MS, by the time of its first packet and by that behind the samples its codec put in
    front of it, both, as a reader of the file may count them or not, and by every scan there is. A start neither says is not known; a probe's start_time says none, as it may be
    filled in with another stream's. Where no scan of the original tells none, closedCaptions keeps it, and only a number the package doesn't
    give is named. Of several originals the first alone has a start in the package; where a
    later one has a sound, nothing says where that one starts, and it is not known. A sound without a rendition is audioTrack's."""
    streams = [[st for st in map(gate_dict, gate_list(gate_dict(p).get("streams"))) if st.get("codec_type") == "audio"] for p in probes]
    if any(streams[1:]):
        return "it is made of several originals, and nothing says where the sound of a later one starts in it"
    film, ren = film_of(probes[0]) if streams else None, gate_dict(package.get("renditions"))
    if film is None:
        return None
    shown = gate_dict(next(iter(gate_list(ren.get("video"))), None)).get("startMs")
    for st in streams[0]:
        i = gate_count(st.get("index"))
        for a in map(gate_dict, gate_list(ren.get("audio")) + gate_list(ren.get("audioSurround"))):
            if i is None or gate_count(a.get("sourceStreamIndex")) != i:
                continue
            if None in (gate_whole(shown), gate_whole(a.get("startMs"))):
                return f"its package does not say where its picture and its sound {i} start (startMs {shown!r} and {a.get('startMs')!r})"
            for told in starts or ():
                (picture, _), (sound, before) = told.get(gate_count(film.get("index")), (None, None)), told.get(i, (None, None))
                if None in (picture, sound, before):
                    return f"where sound {i} starts in the original, or its picture, is not told by the scan of its packets"
                apart, skipped = max(((a["startMs"] - shown - round((sound + x - picture) * 1000, 3), x) for x in (0, before)), key=lambda x: abs(x[0]))
                if abs(apart) > SOUND_APART_MS:
                    return f"sound {i} starts {abs(apart):.0f} ms {'later' if apart > 0 else 'earlier'} against the picture than in the original" + (
                        f", where the {before * 1000:.0f} ms its codec put in front of it are {'left out' if skipped else 'heard'}" if before else "")
    return None


def pictures_lost(records, probes, package, packages):
    """Why the top video rendition of a package is not known to have every picture of its originals, or None: it says how many it has
    (pictures), and they are those a read-through of each original counted (verified, of a package of the title that proves it whole
    frames: frames_proven) but its leading pictures, which no decoder gives; or as many of them as its frame rate has, where that is lower (frameRate names that).
    Not more either, but for those that fill the length of the original at that rate: a gap is filled with held pictures, and a
    varying rate may be made even. PICTURE_ENDS for each original on either side. Without such a read-through the count is not compared: interlaced
    keeps the original then."""
    top = gate_dict(next(iter(gate_list(gate_dict(package.get("renditions")).get("video"))), None))
    has, rate = gate_count(top.get("pictures")), rate_of(top.get("frameRate"))
    if has is None:
        return f"its package does not say how many pictures its top video rendition has (pictures {top.get('pictures')!r})"
    had, least, lasts = 0, 0, 0
    for record, probe in zip(records, probes):
        plan = plan_of(probe, gate_dict(gate_dict(record).get("container")).get("durationMs"), gate_dict(record).get("file"))
        read = [k["scan"]["verified"] for k in packages if frames_proven(k, plan)]
        if not read:
            return None
        counted, share = max(v["packets"] - v["leading"] for v in read), 1 if rate is None else rate * plan["step"]
        had, least = had + counted, least + counted * (share if share < 1 - RATE_SLACK else 1)
        lasts += lengths_of(record, probe)[2] + caption_tolerance(plan)
    ends = PICTURE_ENDS * len(records)
    if not least - ends <= has <= max(had, lasts * (rate or 0)) + ends:
        return f"its top video rendition has {has} pictures, the original {had}"
    return None


def lines_told(scans):
    """{index of a subtitle stream of an original: how many of its packets hold a line or a picture} as the scans of its packets that tell none
    (scan_tells_none) say it (subtitles), the most where they differ, None where one can't count them. None where there is no such scan."""
    told = {}
    for x in (x for scan in scans for x in scan.get("subtitles", ())):
        told.setdefault(x["index"], []).append(x["events"])
    return {i: None if None in n else max(n) for i, n in told.items()} if scans else None


def starts_told(scans):
    """What each scan of an original's packets that tells none (scan_tells_none) says of its starts, a list of {index of the picture or a
    sound: (when its first packet is, how long the samples in front of it are), in seconds, None each where it isn't told}: a sound has to be in step
    by every one of them. None where there is no such scan."""
    return [{x["index"]: (gate_number(x["at"]), gate_number(x["priming"])) for x in scan["starts"]} for scan in scans] or None


def cues_short(x, text, read, had):
    """Why a subtitle of a package, or its script (x), is not known to have the lines of the original's stream, or None. It says how many it
    has (cues) and, of text (text), a script too, how many of them have none left (emptyCues). read is whether the original's packets were read, and had how many
    lines they hold, None where they weren't counted: x has no fewer - more are none lost, as where a line was split -, and at most
    EMPTY_CUES or EMPTY_SHARE of them without text, and not all."""
    cues, empty = gate_count(x.get("cues")), gate_count(x.get("emptyCues"))
    if read and had == 0:
        return None
    if cues is None or text and empty is None:
        return f"does not say how many lines it has (cues {x.get('cues')!r}" + (f", emptyCues {x.get('emptyCues')!r})" if text else ")")
    if not read:
        return None
    if had is None:
        return "can't be held to the original: no scan of its packets counted its lines"
    if cues < had:
        return f"has {cues} lines, the original {had}"
    if text and (empty > max(EMPTY_CUES, EMPTY_SHARE * cues) or empty >= cues):
        return f"has {empty} lines without text, of {cues}"
    return None


def cues_lost(ids, probes, package, lines):
    """The subtitles of a package that are not known to have every line of their stream, {key: why}, by its index, as tracks_lost names one
    (subtitleCues:2, or with its original, subtitleCues:<sourceId>:2). ids are the originals' sourceIds, probes their probes and lines
    what the scans of their packets counted (lines_told), one for each. One of the renditions of a stream has to have them (cues_short), of the
    pictures as pictures and the text as text; of a styled stream its script, where the package keeps it. One of several originals has the
    lines of each it is of. A stream without a rendition is subtitleTrack's. Where no scan of the original tells none, closedCaptions keeps
    it, and only a number the package doesn't give is named."""
    out, several = {}, len(ids) > 1
    streams = [[st for st in map(gate_dict, gate_list(gate_dict(p).get("streams"))) if st.get("codec_type") == "subtitle"] for p in probes]
    for n, source in enumerate(ids[:len(streams)]):
        for st in streams[n]:
            i, pictures, whys = gate_count(st.get("index")), subtitle_form(st.get("codec_name")) == "image", []
            of, same = renditions_of(st, package, source, several)
            scripts = scripts_of(of, source, several) if probe_facts(st)["styled"] else []
            for x in scripts or [x for x in same if as_form(x, pictures)]:
                also = [m for m, of_m in enumerate(streams) if ids[m:m + 1] and ids[m] in gate_list(x.get("sourceIds")) and any(gate_count(s.get("index")) == i for s in of_m)]
                counted = [told for m, told in enumerate(lines) if m == n or m in also]
                read = bool(counted) and None not in counted
                events = [c.get(i) for c in counted] if read else []
                whys.append(cues_short(x, not pictures, read, None if None in events else sum(events)))
            if whys and None not in whys:
                out[f"subtitleCues:{source}:{i}" if several else f"subtitleCues:{i}"] = f"its {'script' if scripts else 'subtitle'} of stream {i} {whys[0]}"
    return out


def compared(records, probes, package, frames=(), packages=(), lines=(), starts=()):
    """What a version's package has less of than its originals beyond what the essences say, {key: why}: the length
    (duration, which no deletion accepts, nor a picture that is a copy, copiedPicture, or of another stream, sources), where its sounds start
    (soundStart: sound_shifted) and how many pictures it has (pictures: pictures_lost), neither accepted either, the
    picture (picture_lost), each stream by itself (tracks_lost), the lines of its subtitles (cues_lost) and what the probe says of the file (file_unseen). records
    are the source records, probes the kept probe of each and frames what its first frame says (frames_told), a list for each, packages the
    package records of every version of the title, lines what the scans counted of each original's subtitles (lines_told) and starts when they
    say its picture and its sounds start (starts_told). What is not compared, on purpose, and so not named, is the
    README's list ("What the gate does not compare"). Nothing without a package: package holds then."""
    if not isinstance(package, dict):
        return {}
    out, why = {}, length_lost(records, probes, package)
    if why:
        out["duration"] = why
    why = copied_picture(package)
    if why:
        out["copiedPicture"] = why
    for key, why in (("sources", picture_of_another(probes, package)), ("soundStart", sound_shifted(probes[:len(records)], package, starts[0] if starts else None)),
                     ("pictures", pictures_lost(records, probes, package, packages))):
        if why:
            out[key] = why
    out.update(cues_lost([gate_dict(r).get("sourceId") for r in records], probes, package, lines))
    for n, (record, probe) in enumerate(zip(records, probes)):
        for k, reason in {**picture_lost(probe, package, frames[n] if n < len(frames) else ()), **file_unseen(probe), **tracks_lost(
                probe, package, gate_dict(record).get("sourceId"), len(records) > 1)}.items():
            out.setdefault(k, reason)
    return out


def version_gate(version, sources, package, standing, packages=(), probes=(), reads=()):
    """What deleting the originals of a version costs, {key: why; None where the key says it itself}: the whole gate, which
    every reader asks, and which computes both sides itself. version is the version's record (None: none that can be
    read), sources the source records of the version, one for
    each source it names (None of one that can't be read), probes the probe kept of each and reads the reads
    (captionsRead) of its deletions, a list for each, both in the order of sources; package is the version's own
    package record (None: none, or none that can be read), standing what package_standing says of it, and packages the
    package records of every version of the title.

    What the originals carry is made of their records' streams and their probes (source_essence), as the reads tell it
    (essence_as_read), and what the package carries of its renditions, subtitles and fonts (package_essence): what is
    stated is only held to that. The losses are deletion_gate's, and those of a closer look at the length, the picture and
    each stream (compared), HDR10+ (hdr10Plus, light_lost) and the chapters the version keeps (chapters, chapters_lost) and the file holds beyond those
    its probe lists (chapters, chapters_hidden).
    NEVER_ACCEPTED are the keys no person's answer lets an original go by: gate_holds' two, held too where the caption scan
    and the read-through read other bytes (bytes_differ);
    records, where a record is not its probe's, or a stated essence is not what its record says (source_against,
    package_against); package, where the package does not stand (package_standing); duration, where it is not known to
    be as long as the original (length_lost); copiedPicture, where its picture is no known encoder's (copied_picture);
    sources, where it is not known to be made of every original of the version (sources_unnamed), or its picture of their film
    (picture_of_another); soundStart, where a sound is not known to start where it did (sound_shifted); pictures, where its picture is not
    known to have every picture of theirs (pictures_lost).

    It reads no file. Whoever deletes asks deletion_problems (in the record logic) right before it: whether the original's
    file is still the one that was read, and every file of the package still there with the bytes it was hashed with."""
    sources, probes, given = list(sources), list(probes), list(reads)
    probes += [None] * (len(sources) - len(probes))
    # reads that are no list are one that can't be read, and keep the original
    reads = [of if isinstance(of, list) else [of] for of in given] or [[] for _ in sources]
    held, essences, chapters, frames, lines, starts = gate_holds(sources, packages, probes, [r for of in reads for r in of]), [], [], [], [], []
    if len(probes) != len(sources) or len(reads) != len(sources):
        held["records"] = "its probes, or the reads of its deletions, are not one for each of its originals"
    for s, probe, of in zip(sources, probes, reads):
        why = source_against(s, probe)
        if why:
            held.setdefault("records", why)
        s = gate_dict(s)
        plan = plan_of(probe, gate_dict(s.get("container")).get("durationMs"), s.get("file"))
        carries = source_essence(s.get("streams"), gate_dict(probe).get("chapters"), record_off_list(s), plan)
        if carries.get("closedCaptionsKnown") is True and gate_dict(s.get("essence")).get("closedCaptionsKnown") is not True:
            held.setdefault("records", "the essence its record states does not know its closed captions, where its streams do")
        essences.append(essence_as_read(carries, of, plan))
        scans = [x["scan"] for x in (caption_read_of(picture_of(s.get("streams"))), *map(gate_dict, of)) if "scan" in x]
        told = [x for x in scans if scan_tells_none(x, plan)]
        chapters.append(chapters_hidden(probe, told))
        frames.append(frames_told(told))
        lines.append(lines_told(told))
        starts.append(starts_told(told))
        why = bytes_differ(plan, scans, packages)
        if why:
            for key in CARRIED_KEYS:
                held.setdefault(key, why)
        why = light_lost(s, probe, plan, scans)
        if why:
            held.setdefault("hdr10Plus", why)
    for key, why in (("sources", sources_unnamed(version, sources, package)), ("chapters", "; ".join(filter(None, [chapters_lost(version, probes), *chapters])))):
        if why:
            held.setdefault(key, why)
    alone = essences[0] if len(essences) == 1 else None
    streams = gate_dict(sources[0]).get("streams") if len(sources) == 1 else None
    if standing:
        held.setdefault("package", standing)
    if isinstance(package, dict):
        why = package_against(package, alone, streams)
        if why:
            held.setdefault("records", why)
    for k, why in compared(sources, probes, package, frames, packages, lines, starts).items():
        held.setdefault(k, why)
    said = {"closedCaptions": "its closed captions are carried" if any(e.get("closedCaptions") is True for e in essences)
            else "its closed captions are not known", "interlaced": "it is marked as fields"}
    return {k: held.get(k) or said.get(k) for k in deletion_gate(essences, package_essence(package, alone, streams), held)}


def deletion_gate(sources, package, held):
    """What the essences of a version's sources have that its package's has not, sorted: a part of version_gate, which
    computes them, and never the whole answer. Nothing records it, so every reader computes it the same way, and an
    original-deleted event accepts no more than it - never one of NEVER_ACCEPTED, which keep the original.

    sources are the essences of the version's sources (as their deletions' reads tell them: essence_as_read),
    package its package's, and held what gate_holds says of their records, each of its keys lost: required,
    as a reader that has only the essences reads neither the lists, the probes, the packages' scans nor the
    reads. An original whose closed captions are carried, or not known (closedCaptions not false, or
    closedCaptionsKnown not true), is kept - closedCaptions - whatever its package carries; an original in fields
    (interlaced not false) is kept - interlaced - whatever was done to make its package progressive. No source
    at all keeps both. A flag counts only as true or false: of an original anything but false may be carried, and of a
    package anything but true is not. A count of either side that is no number, or languages that are no list, can't be
    told kept: lost. A fact left out is one not known, and is read so."""
    lost = set()
    sources, package = [gate_dict(s) for s in sources], gate_dict(package)
    if not sources:
        lost |= {"closedCaptions", "interlaced"}
    for key in LOSS_FLAGS:
        if any(s.get(key) is not False for s in sources) and package.get(key) is not True:
            lost.add(key)
    if any(s.get("closedCaptions") is not False or s.get("closedCaptionsKnown") is not True for s in sources):
        lost.add("closedCaptions")
    if any(s.get("interlaced") is not False for s in sources):
        lost.add("interlaced")
    for key in LOSS_COUNTS:
        had = [gate_number(s.get(key)) for s in sources]
        kept = gate_number(package.get(key))
        if had and (kept is None or None in had or kept < max(had)):
            lost.add(key)
    for key in LOSS_LANGUAGES:
        kept = gate_list(package.get(key))
        lost |= {f"{key}:{x}" for s in sources for x in gate_list(s.get(key)) if x not in kept}
        if any(not isinstance(s.get(key), list) for s in sources):
            lost.add(f"{key}:unreadable")
    lost |= set(held)
    return sorted(lost)
# ==== the deletion gate, shared: end ====


EXTERNAL_ID_SOURCE = {"tmdbMovie": "tmdb", "tmdbTv": "tmdb", "tmdbSeason": "tmdb-season",
                      "tmdbEpisode": "tmdb-episode", "tmdbCollection": "tmdb-collection",
                      "imdb": "imdb", "tvdb": "tvdb"}
# A person's reference ids as an export lists them ([{source, externalId}]) and as person.json keys them.
PERSON_ID_FIELD = {"tmdb": "tmdbPerson", "themoviedb": "tmdbPerson", "tmdb-person": "tmdbPerson",
                   "imdb": "imdb", "tvdb": "tvdb", "wikidata": "wikidata"}
PERSON_FIELDS = ("name", "sortName", "alsoKnownAs", "birthDate", "deathDate", "birthPlace", "knownForDepartment",
                 "biography", "externalIds", "artwork", "metadataLocked", "lockedFields", "fieldOrigins",
                 "tmdbFetchedAt", "tmdbChangedAt", "modifiedAt")
# A credit as an item row's people list holds it, under the export's names.
CREDIT_FIELDS = ("personId", "name", "role", "job", "character", "order", "episodeCount")
DAY_RE = re.compile(r"^[0-9]{4}(-[0-9]{2}(-[0-9]{2})?)?")
# A subtitle attached to a title after its package completed, in the subs/ of a version folder, named by
# the hex sha256 of its bytes, its BCP 47 language in lower case and its flags (libv2_records.py
# ATTACHED_SUBTITLE_RE).
ATTACHED_NAME = re.compile(r"^attached-([0-9a-f]{64})\.([a-z0-9]+(?:-[a-z0-9]+)*)(\.forced)?(\.sdh)?\.vtt$")
# What the catalog keeps of a subtitle attached to a title beside what every subtitle row has, under the
# names an export gives them, and what it says of a title's own subtitle there: its package's, or a
# file's beside its source.
ATTACHED_FIELDS = ("isSdh", "origin", "versionId", "sha256", "attachedBy", "attachedAt")
TITLES_OWN = {"isSdh": False, "origin": None, "versionId": None, "sha256": None, "attachedBy": None, "attachedAt": None}
# What no record holds of an attached subtitle — how it was made, the label it was given, who attached
# it and when — is the catalog's alone: the rebuild writes none of it, and --compare compares none of it.
ATTACHED_UNRECORDED = ("label", "origin", "attachedBy", "attachedAt")
# What the catalog keeps of a styled subtitle's script beside the subtitle's file (katalog-manager's
# migration 053), under the names an export gives them; and the formats it keeps of a font of the
# package, as package.json names them (those of a script are the gate's STYLED_FORMATS).
STYLED_FIELDS = ("styledPath", "styledFormat")
FONT_FORMATS = ("ttf", "otf", "ttc", "woff", "woff2")


def did(*parts):
    return str(uuid.uuid5(NS, ":".join(str(p) for p in parts)))


def listdir(d):
    return sorted(n for n in os.listdir(d) if not OS_ARTEFACTS.match(n))


def inside(root, rel):
    """rel, a path a package's record names relative to its folder, joined to root as the row of a file
    of the package is, or None for one that is no text, is absolute, or leaves root — which
    katalog-manager keeps no row of either."""
    if not isinstance(rel, str) or not rel or os.path.isabs(rel):
        return None
    full = os.path.join(root, rel)
    return full if os.path.normpath(full).startswith(os.path.normpath(root) + os.sep) else None


class Doubtful(ValueError):
    """A JSON document whose words can't be taken as they stand: a key given twice in one object (Twice), or NaN
    or Infinity, which are no numbers a record holds."""


class Twice(Doubtful):
    """A JSON document that gives a key twice in one object: which of the two is meant can't be told."""


def no_constant(name):
    """json's parse_constant: NaN, Infinity and -Infinity are no JSON numbers a record holds."""
    raise Doubtful(f"it gives {name}, which is no number a record holds")


def no_overflow(text):
    """json's parse_float: a number written past what a float holds (1e999) is Infinity, no number a record holds."""
    if abs(float(text)) == float("inf"):
        no_constant(text)
    return float(text)


def parse(p, **how):
    """The JSON document at p, read as how says (json.load's arguments). One nested deeper than Python reads is no
    record: a ValueError, as any other that can't be read."""
    with open(p, encoding="utf-8") as f:
        try:
            return json.load(f, **how)
        except RecursionError:
            raise ValueError("it is nested deeper than a record is") from None


def load(p):
    """The JSON object at p; NaN, Infinity and a document that is no object are no record."""
    doc = parse(p, parse_constant=no_constant, parse_float=no_overflow)
    if not isinstance(doc, dict):
        raise ValueError("it is no JSON object")
    return doc


def load_lenient(p):
    """The JSON document at p as it stands, a key given twice its last, NaN and Infinity none: for the event of a
    deletion whose read can't be told, which stands all the same."""
    return parse(p, parse_constant=lambda name: None,
                 parse_float=lambda text: None if abs(float(text)) == float("inf") else float(text))


def load_once(p):
    """The JSON document at p, as load(); one that gives a key twice in an object raises Twice, one that gives NaN
    or Infinity Doubtful."""
    twice = []

    def pairs(items):
        keys = [k for k, _ in items]
        twice.extend(k for k in dict.fromkeys(keys) if keys.count(k) > 1)
        return dict(items)

    doc = parse(p, object_pairs_hook=pairs, parse_constant=no_constant, parse_float=no_overflow)
    if twice:
        raise Twice(f"it gives the key {', '.join(dict.fromkeys(twice))} twice")
    return doc


def readable(p):
    """The JSON object at p, or None where there is none or it can't be read - a key given twice, NaN or Infinity
    too."""
    try:
        doc = load_once(p)
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def kept_probe(d, src):
    """The probe kept beside the source record src in the item folder d (sources/<sourceId>/ffprobe.json), or None
    where there is none, it can't be read, or it is not the one the record was written of (probe.sha256)."""
    sid = gate_dict(src).get("sourceId")
    if not isinstance(sid, str) or not UUID_RE.match(sid):
        return None
    path = os.path.join(d, "sources", sid, "ffprobe.json")
    probe = readable(path)
    return probe if probe is not None and sha_file(path) == gate_dict(src.get("probe")).get("sha256") else None


def sha_file(path):
    """The sha256:<hex> of the file at path, as a record names one; None where there is none, or it can't be read."""
    try:
        with open(path, "rb") as f:
            return "sha256:" + hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


def plan_for(d, src):
    """The plan's span of a source record's picture (plan_of), of the probe kept beside it in the item folder d,
    its container's length and its file; None where either can't be read."""
    src = gate_dict(src)
    return plan_of(kept_probe(d, src), gate_dict(src.get("container")).get("durationMs"), src.get("file"))


def word(v):
    """v where it is a text, else None."""
    return v if isinstance(v, str) else None


def unread_version(vid):
    """What storage says of the version vid of an item whose records can't be read: nothing of it is known, so every
    key no deletion accepts keeps its originals."""
    return {"versionId": vid, "packageId": None, "removed": False, "superseded": False, "supersededBy": None,
            "canonical": False, "originalsKept": [], "permanentLoss": sorted(NEVER_ACCEPTED)}


def standing_of(vp, package):
    """package_standing() of the package record package of the version folder vp, by the files beside it."""
    try:
        with open(os.path.join(vp, ".complete"), encoding="utf-8") as f:
            marker = f.read()
    except (OSError, ValueError):
        marker = None
    return package_standing(package, marker, sha_file(os.path.join(vp, "package.json")),
                            sha_file(os.path.join(vp, "checksums.sha256")))


def title_gate(d, records, vp, reads):
    """version_gate() of the source records records of a version of the item folder d (None of one that can't be
    read), in the version folder vp: its record (version.json); the probe kept of each (kept_probe), every one passed, None where there is none to
    go by; the package record of every version of the title, finished or not, None of one there that can't be read; its
    own, and what is said of it (standing_of); and the reads their deletion events carry, a list for each record."""
    base = os.path.join(d, "versions")
    names = listdir(base) if os.path.isdir(base) else []
    packages = [readable(os.path.join(base, n, "package.json")) for n in names
                if UUID_RE.match(n) and os.path.isfile(os.path.join(base, n, "package.json"))]
    package = readable(os.path.join(vp, "package.json"))
    return version_gate(readable(os.path.join(vp, "version.json")), records, package, standing_of(vp, package), packages,
                        [kept_probe(d, r) for r in records], reads)


def bcp47_cased(code):
    """A BCP 47 tag an attached subtitle's name carries in lower case, cased as the catalog spells it:
    the language in lower case, then a script of four letters in title case, a region of two letters in
    capitals or of three digits, and any variant in lower case, each in that order — de, zh-Hans,
    pt-BR, es-419. Its subtags are told apart by their form alone, so the casing is the catalog's."""
    out, seen = [], 0  # seen: 1 after a script, 2 after a region, 3 in the variants
    for i, part in enumerate(code.split("-")):
        if i and seen < 1 and re.fullmatch(r"[a-z]{4}", part):
            out.append(part.title())
            seen = 1
        elif i and seen < 2 and re.fullmatch(r"[a-z]{2}|[0-9]{3}", part):
            out.append(part.upper())
            seen = 2
        else:
            out.append(part)
            seen = 3 if i else 0
    return "-".join(out)


# The moments each record of an item folder states, by where the record sits. A deletion explains a
# folder only when it came after every one of them.
RECORD_MOMENTS = (
    ("item.json", ("createdAt", "provenance.migratedAt")),
    # databaseUpdatedAt is on the database's clock, the one the deletion log's deletedAt is on
    ("metadata.json", ("asOf", "databaseUpdatedAt", "sources.tmdb.fetchedAt")),
    ("sources/*.json", ("takenAt", "probe.at")),
    ("sources/*/source.json", ("takenAt", "probe.at")),
    ("versions/*/version.json", ("createdAt",)),
    ("versions/*/package.json", ("createdAt",)),
    ("events/*.json", ("at",)),
    ("events/*/event.json", ("at",)),
    ("extras/*/extra.json", ("createdAt",)),
    ("extras/*/package.json", ("createdAt",)),
)
EXTRA_DIRS = ("hls", "subs", "trickplay")


def utc(t):
    return t.astimezone(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def image_origin(img):
    """An image's origin as the object it has been since 2026-10-02 (f). A projection written before
    names the source alone, which is read as {source: <it>}."""
    o = img.get("origin")
    return dict(o) if isinstance(o, dict) else {"source": o} if isinstance(o, str) and o else {}


def artwork_row(img, file):
    """An image of a projection as a catalog's artwork row holds it: what it is, its bytes by their
    hash and size, whether it is the primary one of its kind, and the path TMDB lists it under when
    it came from there."""
    origin = image_origin(img)
    return {"kind": img["kind"], "contentType": img["contentType"],
            "fetchedAt": img.get("fetchedAt") or origin.get("fetchedAt"), "sha256": img["sha256"],
            "sizeBytes": img["sizeBytes"], "width": img.get("width"), "height": img.get("height"),
            "isPrimary": bool(img.get("primary")),
            "sourcePath": origin.get("ref") if origin.get("source") == "tmdb" else None, "file": file}


def local_copies(extras):
    """Where an item's extras keep a file downloaded from a link, by the link's site and key and by
    its url: what gives a trailer link of metadata.json its localPath back."""
    out = {}
    for x in extras:
        origin = x.get("origin") or {}
        path = next((a["path"] for a in x["playbackAssets"] if a["kind"] == "primary"), None)
        if origin.get("kind") != "link" or not path:
            continue
        if origin.get("site") and origin.get("externalId"):
            out.setdefault(("site", origin["site"], origin["externalId"]), path)
        if origin.get("url"):
            out.setdefault(("url", origin["url"]), path)
    return out


PERSON_MOMENTS = ("asOf", "databaseUpdatedAt", "sources.tmdb.fetchedAt")


def newest_person(d):
    """The newest moment a person folder states: person.json's asOf, the databaseUpdatedAt of the row
    it reflects and when its TMDB data was fetched, and for each file beside it the fetchedAt
    person.json records for that image. A person.json that states none, and a file it records none
    for, count with their modification time, so a folder never looks older than what is in it.
    Returns an RFC 3339 string, or None."""
    moments, fetched = [], {}
    p = os.path.join(d, "person.json")
    try:
        doc = load(p)
        for field in PERSON_MOMENTS:
            v = doc
            for part in field.split("."):
                v = v.get(part) if isinstance(v, dict) else None
            if instant(v):
                moments.append(instant(v))
        for img in doc.get("images") or []:
            t = instant(img.get("fetchedAt")) or instant(image_origin(img).get("fetchedAt"))
            if t and isinstance(img.get("file"), str):
                fetched[img["file"]] = t
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    if not moments and os.path.isfile(p):
        moments.append(datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc))
    for name in listdir(d):
        if name != "person.json":
            moments.append(fetched.get(name) or
                           datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(d, name)), datetime.timezone.utc))
    return utc(max(moments)) if moments else None


def newest_record(d):
    """The newest moment any record in the item folder d states — its own records, not an episode's.
    A record that cannot be read, or that states no moment, counts with its file's modification time,
    so a folder can never look older than what is in it. Returns an RFC 3339 string, or None."""
    newest = None
    for pattern, fields in RECORD_MOMENTS:
        for p in sorted(glob.glob(os.path.join(glob.escape(d), *pattern.split("/")))):
            moments = []
            try:
                doc = load(p)
                for field in fields:
                    v = doc
                    for part in field.split("."):
                        v = v.get(part) if isinstance(v, dict) else None
                    if instant(v):
                        moments.append(instant(v))
            except (OSError, ValueError, AttributeError):
                pass
            if not moments:
                moments = [datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc)]
            newest = max([newest] + moments) if newest else max(moments)
    return utc(newest) if newest else None


# ---------------------------------------------------------------- reading one item
class Rebuild:
    def __init__(self, root, text_language, shard=None):
        self.root = root
        self.shard = shard   # --shard: the one shard of movies/ and series/ read, and the people its items credit
        self.text_language = text_language
        self.items = []
        self.people = []
        self.extras = []
        self.storage = []
        self.notes = []
        self.newest = {}
        self.people_newest = {}
        # what each episode says of a file that covers several: its series, its sources and those a
        # source-removed event retired, and the holder its projection names
        self.covering = {}

    def note(self, msg):
        self.notes.append(msg)

    def run(self):
        for category, kind in (("movies", "movie"), ("series", "series")):
            base = os.path.join(self.root, category)
            if not os.path.isdir(base):
                continue
            for shard in ([self.shard] if self.shard else listdir(base)):
                sd = os.path.join(base, shard)
                if not os.path.isdir(sd):
                    continue
                for iid in listdir(sd):
                    d = os.path.join(sd, iid)
                    if not os.path.isdir(d):
                        continue
                    self.guarded(self.item, d)
                    ed = os.path.join(d, "episodes")
                    for eid in (listdir(ed) if os.path.isdir(ed) else []):
                        if os.path.isdir(os.path.join(ed, eid)):
                            self.guarded(self.item, os.path.join(ed, eid))
        self.covered()
        base = os.path.join(self.root, "people")
        if self.shard:
            # the people the shard's items credit, as an export of the shard carries them, and no other
            credited = sorted({str(c.get("personId")) for r in self.items for c in r.get("people") or [] if c.get("personId")})
            for pid in credited:
                if UUID_RE.match(pid) and os.path.isdir(os.path.join(base, pid[:2], pid)):
                    self.guarded(self.person, os.path.join(base, pid[:2], pid))
        else:
            for shard in (listdir(base) if os.path.isdir(base) else []):
                sd = os.path.join(base, shard)
                for pid in (listdir(sd) if os.path.isdir(sd) else []):
                    if os.path.isdir(os.path.join(sd, pid)):
                        self.guarded(self.person, os.path.join(sd, pid))
        self.items.sort(key=lambda r: r["id"])
        self.people.sort(key=lambda r: r["id"])
        # an item's extras in the order a viewer sees them: by the order a person gave, then the rest
        # in the order they were taken in
        number = lambda v: v if isinstance(v, (int, float)) else None  # noqa: E731
        self.extras.sort(key=lambda r: (r["itemId"], number(r["order"]) is None, number(r["order"]) or 0,
                                        str(r["createdAt"] or ""), r["id"]))
        self.storage.sort(key=lambda r: r["itemId"])

    def guarded(self, read, d):
        """read(d), one item's or one person's folder. A record of a shape no writer gives makes no row and is a
        note; it stops nothing else, and no original of it may go: each version folder of an item that could not be
        read lost both of the gate's own keys."""
        rows = {"items": len(self.items), "people": len(self.people), "extras": len(self.extras),
                "storage": len(self.storage)}
        try:
            read(d)
            for key, name in (("items", "id"), ("people", "id"), ("extras", "itemId"), ("extras", "id"), ("storage", "itemId")):
                if any(not isinstance(r.get(name), str) for r in getattr(self, key)[rows[key]:]):
                    raise ValueError(f"an id of its {key} is no text")
        except Exception as e:  # noqa: BLE001 - whatever a malformed record raises
            for key, n in rows.items():
                del getattr(self, key)[n:]
            iid = os.path.basename(d)
            self.covering.pop(iid, None)
            self.note(f"{d}: a record of it can't be read as one ({type(e).__name__}: {str(e)[:200]}), so it makes no row")
            if read == self.item:
                base = os.path.join(d, "versions")
                self.storage.append({"itemId": iid, "newestRecordAt": None, "versions": [
                    unread_version(name) for name in (listdir(base) if os.path.isdir(base) else [])
                    if os.path.isdir(os.path.join(base, name))]})

    def person(self, d):
        """A person row, as the last projection left it: the texts, the dates, the department, the
        reference ids, the portraits — which one is primary, and where each came from — the lock and
        the locked fields, where each field came from, when TMDB was last asked, and the state of the
        row the projection reflects. No credits: those are the items' rows."""
        try:
            doc = load(os.path.join(d, "person.json"))
        except (OSError, ValueError) as e:
            self.note(f"{d}: no person.json to rebuild from ({e})")
            return
        curation = doc.get("curation") or {}
        tmdb = (doc.get("sources") or {}).get("tmdb") or {}
        self.people.append({
            "id": doc["personId"], "name": doc.get("name"), "sortName": doc.get("sortName"),
            "alsoKnownAs": list(doc.get("alsoKnownAs") or []), "birthDate": doc.get("birthDate"),
            "deathDate": doc.get("deathDate"), "birthPlace": doc.get("birthPlace"),
            "knownForDepartment": doc.get("knownForDepartment"),
            "biography": dict(doc.get("biography") or {}), "externalIds": dict(doc.get("externalIds") or {}),
            "metadataLocked": bool(curation.get("metadataLocked")), "lockedFields": list(curation.get("lockedFields") or []),
            "fieldOrigins": dict(doc.get("fieldOrigins") or {}),
            "tmdbFetchedAt": tmdb.get("fetchedAt"), "tmdbChangedAt": tmdb.get("changedAt"),
            "modifiedAt": doc.get("databaseUpdatedAt"),
            "artwork": [artwork_row(i, i["file"]) for i in doc.get("images") or []]})
        self.people_newest[doc["personId"]] = newest_person(d)

    def item(self, d):
        try:
            item = load(os.path.join(d, "item.json"))
        except (OSError, ValueError) as e:
            self.note(f"{d}: no item.json to rebuild from ({e})")
            return
        for key in ("itemId", "type"):
            if not isinstance(item.get(key), str):
                raise ValueError(f"item.json gives no {key}")
        meta = {}
        try:
            meta = load(os.path.join(d, "metadata.json"))
        except (OSError, ValueError):
            self.note(f"{item['itemId']}: no metadata.json, so the row keeps only what item.json records")
        events = self.events(d, item["itemId"])
        sources = self.sources(d)
        if item.get("type") == "episode":
            self.covering[item["itemId"]] = {
                "series": item.get("seriesId"), "sources": sources,
                "dropped": {ev.get("sourceId") for ev in events if ev.get("kind") == "source-removed"},
                "projected": word(gate_dict(meta.get("library")).get("coveredBy"))}
        versions, storage = self.versions(d, item, sources, events)
        extras = []
        if item.get("type") in ("movie", "series"):
            extras = self.extra_rows(d, item, meta, events)
        elif os.path.isdir(os.path.join(d, "extras")):
            self.note(f"{item['itemId']}: an episode has no extras, so its extras/ folder is ignored")
        self.items.append(self.row(d, item, meta, versions, sources, extras))
        self.extras += extras
        self.newest[item["itemId"]] = newest_record(d)
        self.storage.append({"itemId": item["itemId"], "newestRecordAt": self.newest[item["itemId"]],
                             "versions": storage})

    def covered(self):
        """The episodes another episode's file covers, as the catalog links them (coveredBy): an episode a
        source of an episode of its series lists after the holder (source.json covers) is covered by that
        holder. The record restores the link. The covered episode's projection decides only where nothing
        records the holder's file yet — a holder with no source that counts — and a projection that names
        a holder whose source does not cover it is outdone by the record."""
        rows = {r["id"]: r for r in self.items}
        counted = lambda hid: [s for s in self.covering[hid]["sources"] if s not in self.covering[hid]["dropped"]]
        claims = {}
        for hid, c in sorted(self.covering.items()):
            for sid in counted(hid):
                for iid in gate_list(c["sources"][sid].get("covers"))[1:]:
                    if isinstance(iid, str) and iid != hid and iid in self.covering \
                            and self.covering[iid]["series"] == c["series"]:
                        claims.setdefault(iid, set()).add(hid)
        for iid, c in sorted(self.covering.items()):
            holders, projected = sorted(claims.get(iid, ())), c["projected"]
            if holders:
                holder = projected if projected in holders else holders[0]
                if len(holders) > 1:
                    self.note(f"{iid}: the sources of {', '.join(holders)} each cover it; the row is covered by {holder}")
                elif projected and projected != holder:
                    self.note(f"{iid}: its projection names {projected} as the holder of its file, and a source of "
                              f"{holder} covers it: the record wins")
            elif projected in self.covering and self.covering[projected]["series"] == c["series"] and not counted(projected):
                holder = projected  # nothing records the holder's file yet, so nothing contradicts the projection
            else:
                holder = None
                if projected:
                    self.note(f"{iid}: its projection names {projected} as the holder of its file, and no source of it "
                              f"covers this episode: the record wins, and the row is covered by nothing")
            if iid in rows:
                rows[iid]["coveredBy"] = holder

    def events(self, d, iid):
        """events/<…>/event.json — and the events/<…>.json files of a tree from before each event was
        a folder, so restoring a copy taken before library-v2-upgrade.py ran loses nothing."""
        base = os.path.join(d, "events")
        out = []
        for name in (listdir(base) if os.path.isdir(base) else []):
            p = os.path.join(base, name, "event.json")
            if not os.path.isdir(os.path.join(base, name)):
                if not name.endswith(".json"):
                    continue
                p = os.path.join(base, name)
                self.note(f"{iid}: event {name} is in the layout before 2026-10-02 (b); read as it is")
            try:
                ev = load_once(p)
            except Doubtful as e:
                # what happened stands, but no read it carries can be told: both keys, where it deleted an original
                ev = load_lenient(p)
                self.note(f"{iid}: event {name}: {e}, so the read it carries can't be told")
                if isinstance(ev, dict) and ev.get("kind") == "original-deleted":
                    ev["captionsRead"] = {"windows": None, "why": str(e)}
            except (OSError, ValueError) as e:
                self.note(f"{iid}: event {name} could not be read ({e})")
                continue
            if not isinstance(ev, dict):
                self.note(f"{iid}: event {name} is no object")
                continue
            # an id that is no text names nothing: a deletion whose source can't be told is its whole version's
            for key in ("versionId", "sourceId", "packageId", "extraId"):
                if ev.get(key) is not None and not isinstance(ev[key], str):
                    self.note(f"{iid}: event {name}: its {key} is no text, so it names none")
                    ev = {k: v for k, v in ev.items() if k != key}
            out.append((word(ev.get("at")) or "", name, ev))
        return [ev for _, _, ev in sorted(out, key=lambda x: (x[0], x[1]))]

    def sources(self, d):
        """sources/<sourceId>/source.json — and the sources/<sourceId>.json of a tree from before each
        source was a folder."""
        base = os.path.join(d, "sources")
        out = {}
        for name in (listdir(base) if os.path.isdir(base) else []):
            if UUID_RE.match(name) and os.path.isfile(os.path.join(base, name, "source.json")):
                p = os.path.join(base, name, "source.json")
            elif name.endswith(".json") and UUID_RE.match(name[:-5]):
                p = os.path.join(base, name)
                self.note(f"{os.path.basename(d)}: source {name} is in the layout before 2026-10-02 (b); read as it is")
            else:
                continue
            try:
                rec = load_once(p)
                if not isinstance(rec["sourceId"], str):
                    raise TypeError("its sourceId is no text")
                out[rec["sourceId"]] = rec
            except Doubtful as e:
                self.note(f"{os.path.basename(d)}: source {name}: {e}, so its record can't be read")
            except (OSError, ValueError, KeyError, TypeError) as e:
                self.note(f"{os.path.basename(d)}: source {name}: its record can't be read ({type(e).__name__}: {e})")
        return out

    def versions(self, d, item, sources, events):
        base = os.path.join(d, "versions")
        found, unread = {}, []
        for name in (listdir(base) if os.path.isdir(base) else []):
            vp = os.path.join(base, name)
            if not os.path.isdir(vp) or not os.path.isfile(os.path.join(vp, "version.json")):
                continue
            try:
                version = load(os.path.join(vp, "version.json"))
            except (OSError, ValueError) as e:
                self.note(f"{item['itemId']}: version {name} could not be read ({e})")
                unread.append(unread_version(name))
                continue
            package = None
            if os.path.isfile(os.path.join(vp, "package.json")) and os.path.isfile(os.path.join(vp, ".complete")):
                try:
                    package = load(os.path.join(vp, "package.json"))
                except (OSError, ValueError) as e:
                    self.note(f"{item['itemId']}: package of version {name} could not be read ({e})")
            elif os.path.isfile(os.path.join(vp, "package.json")):
                self.note(f"{item['itemId']}: version {name} has a package record but no .complete marker, "
                          f"so it is not playable and is left out")
            found[name] = {"dir": vp, "version": version, "package": package, "gone": set(), "whole": False,
                           "removed": False, "superseded": False, "supersededBy": None}

        for ev in events:
            kind = ev.get("kind")
            vid = ev.get("versionId")
            if kind == "version-removed" and vid in found:
                found[vid]["removed"] = True
            elif kind == "original-deleted" and vid in found:
                if ev.get("sourceId"):
                    found[vid]["gone"].add(ev["sourceId"])
                else:
                    found[vid]["whole"] = True
                if "captionsRead" in ev:
                    found[vid].setdefault("reads", {}).setdefault(ev.get("sourceId"), []).append(ev["captionsRead"])
            elif kind == "package-superseded":
                by = ev.get("supersededBy") or {}
                for v in found.values():
                    if v["package"] and v["package"].get("packageId") == ev.get("packageId"):
                        v["superseded"] = True
                        v["supersededBy"] = by.get("packageId")
        # an original deleted is its source's, whichever version folder kept it: a re-package keeps none, and
        # the subtitles it made from the copies its source keeps stand for the catalog's rows once it is gone
        deleted = {ev["sourceId"] for ev in events if ev.get("kind") == "original-deleted" and ev.get("sourceId")}
        by_source = {}
        for ev in events:
            if ev.get("kind") == "original-deleted" and ev.get("sourceId") and "captionsRead" in ev:
                by_source.setdefault(ev["sourceId"], []).append(ev["captionsRead"])
        deleted |= {s for v in found.values() if v["whole"] for s in v["version"].get("sourceIds") or []}
        # a source a version is made of whose original no version folder lists, and no event says was deleted, is
        # gone all the same - a folder that kept it removed by hand: it counts as deleted, and the gate says the loss
        name_of = lambda s: (sources.get(s) or {}).get("file", {}).get("name") if isinstance(sources.get(s), dict) \
            and isinstance(sources[s].get("file"), dict) else None  # noqa: E731
        listed = {s for v in found.values() for s in v["version"].get("sourceIds") or [] if isinstance(s, str)
                  and name_of(s) in (v["version"].get("originalFiles") or [])}
        vanished = sorted({s for v in found.values() if not v["removed"] for s in v["version"].get("sourceIds") or []
                           if isinstance(s, str) and name_of(s) and s not in listed and s not in deleted})
        if vanished:
            self.note(f"{item['itemId']}: the original of source(s) {', '.join(vanished)} is listed by no version "
                      f"folder, and no original-deleted event says it was deleted: it counts as deleted, its loss as "
                      f"the gate says")
            deleted |= set(vanished)
        for v in found.values():
            v["deletedSources"] = deleted

        live, storage = [], unread
        for vid in sorted(found):
            v = found[vid]
            ids = [s for s in v["version"].get("sourceIds") or [] if isinstance(s, str)]
            # a source deleted is gone though its record is not there, or can't be read: both keys then
            records = [sources.get(s) for s in ids]
            # what a source carries as every read its deletion events carry tells it, the worst deciding: the
            # catalog's reads, which its record may not keep; an event of the whole version carries the read
            # of its one source:
            # every read of a source in the item, whichever version's event carries it - a removed version's too -,
            # and one of an event of this version that names no source, its one source's
            reads = v.get("reads") or {}
            read_for = lambda s: by_source.get(s, []) + (reads.get(None, []) if len(ids) == 1 else [])  # noqa: E731
            # an original whose source's record is gone, or can't be read, and that no record of a source not
            # deleted names, counts as deleted with it
            lost_records = [s for s in v["gone"] if not isinstance(sources.get(s), dict)]
            if lost_records:
                self.note(f"{item['itemId']}: version {vid}: the record of deleted source(s) {', '.join(lost_records)} "
                          f"is gone or can't be read; its original counts as deleted, and the loss as both of "
                          f"closedCaptions and interlaced")
            named = {sources[s].get("file", {}).get("name") for s in ids
                     if isinstance(sources.get(s), dict) and s not in v["gone"]}
            kept = [n for n in v["version"].get("originalFiles") or []
                    if not v["whole"] and not any(sources.get(s, {}).get("file", {}).get("name") == n
                                                  for s in v["gone"] if isinstance(sources.get(s), dict))
                    and not (lost_records and n not in named)]
            canonical = (v["package"] is not None) and not kept
            # the loss of every version one of whose sources was deleted, whichever version's event says so
            lost = sorted(title_gate(d, records, v["dir"], [read_for(s) for s in ids])) \
                if v["whole"] or v["gone"] or any(s in deleted for s in ids) else []
            storage.append({"versionId": vid, "packageId": (v["package"] or {}).get("packageId"),
                            "removed": v["removed"], "superseded": v["superseded"],
                            "supersededBy": v["supersededBy"], "canonical": canonical,
                            "originalsKept": kept, "permanentLoss": lost})
            if v["removed"]:
                self.note(f"{item['itemId']}: version {vid} was removed by an event; its folder is ignored")
                continue
            if lost:
                self.note(f"{item['itemId']}: version {vid} lost its original(s); the package is the only copy "
                          f"and {', '.join(lost)} cannot come back")
            v["kept"] = kept
            v["canonical"] = canonical
            v["id"] = vid
            live.append(v)
        live.sort(key=lambda v: (word(v["version"].get("createdAt")) or "", v["id"]))
        return live, storage

    # -------------------------------------------------- the catalog row
    def row(self, d, item, meta, versions, sources, extras=()):
        copies = local_copies(extras)
        titles = meta.get("titles") or {}
        localized = titles.get("localized") or {}
        body = localized.get(self.text_language) or localized.get("und") or \
            (list(localized.values())[0] if len(localized) == 1 else {})
        library = meta.get("library") or {}
        tmdb = (meta.get("sources") or {}).get("tmdb") or {}
        primary_id = library.get("primaryVersionId")
        primary = next((v for v in versions if v["id"] == primary_id), None) or (versions[0] if versions else None)
        release = meta.get("releaseDate")
        row = {
            "id": item["itemId"], "type": item["type"],
            "title": titles.get("primary") or item.get("title"),
            "sortTitle": titles.get("sort"),
            "year": int(str(release)[:4]) if release and str(release)[:4].isdigit() else None,
            "description": body.get("overview"), "tagline": body.get("tagline"),
            "rating": meta.get("rating"),
            "durationMs": (library.get("reference") or {}).get("runtimeMs"),
            "parentId": item.get("seriesId"), "seasonNumber": item.get("seasonNumber"),
            "episodeNumber": item.get("episodeNumber"),
            # an episode whose file is another's: covered() gives it the holder, once every episode is read
            "coveredBy": None,
            "metadataLocked": bool((meta.get("curation") or {}).get("metadataLocked")),
            "modifiedAt": meta.get("databaseUpdatedAt"),
            "tmdbFetchedAt": tmdb.get("fetchedAt"), "tmdbChangedAt": tmdb.get("changedAt"),
            "createdAt": item.get("createdAt"), "createdBy": item.get("createdBy"),
            # the ids the database holds now, as the projection says them; a projection from before it
            # said them leaves the ones the item was created with
            "externalIds": [{"source": EXTERNAL_ID_SOURCE.get(k, k), "externalId": v} for k, v in sorted(
                (meta["externalIds"] if isinstance(meta.get("externalIds"), dict) else item.get("externalIds") or {})
                .items())],
            "genres": list(meta.get("genres") or []), "tags": list(meta.get("tags") or []),
            # a credit from before credits were general has no job and no episode count: null, as the
            # export writes a field it does not know
            "people": [{k: c.get(k) for k in CREDIT_FIELDS} for c in meta.get("credits") or []],
            "chapters": [], "segments": [], "playbackAssets": [], "subtitleAssets": [], "fontAssets": [],
            "trailers": [{"source": v.get("origin"), "site": v.get("site"), "externalId": v.get("key"),
                          "url": v.get("url"), "title": v.get("name"),
                          "durationSec": (v["durationMs"] // 1000) if v.get("durationMs") else None,
                          "localPath": copies.get(("site", v.get("site"), v.get("key"))) or copies.get(("url", v.get("url")))}
                         for v in meta.get("videos") or []],
            "artwork": [artwork_row(i, os.path.join("metadata", i["file"])) for i in meta.get("images") or []],
        }
        # The marks are the database's as the projection holds them, which follow every change of them; a
        # projection written before it held them leaves the marks the version that plays was made with.
        marks = meta.get("marks") if isinstance(meta.get("marks"), dict) else None
        if marks is not None:
            for c in marks.get("chapters") or []:
                row["chapters"].append({"startMs": c["startMs"], "endMs": c["endMs"], "title": c.get("title"),
                                        "ordinal": c.get("ordinal")})
        elif primary:
            for i, c in enumerate(primary["version"].get("chapters") or []):
                row["chapters"].append({"startMs": c["startMs"], "endMs": c["endMs"], "title": c.get("title"),
                                        "ordinal": i + 1})
        for s in (marks.get("segments") or [] if marks is not None
                  else primary["version"].get("segments") or [] if primary else []):
            row["segments"].append({"kind": s["kind"], "startMs": s["startMs"], "endMs": s["endMs"],
                                    "source": s.get("detector"), "confidence": s.get("confidence"),
                                    "label": s.get("label")})
        # The title's file is the original the version that plays was made from, in whichever version
        # folder it is kept: a package made again goes to a folder of its own, and the original stays in
        # the folder of the version before it until it is retired.
        made_from = (primary.get("version") or {}).get("sourceIds") if primary else None
        made_from = set(made_from) if isinstance(made_from, list) else None
        # A subtitle attached to a title follows the version whose package plays; a title with none — its
        # file taken in before anything packaged it — has its subtitles attached to the version taken in,
        # and once a package plays, those of a version of another file are the catalog's no more.
        plays = any(v["package"] and not v["superseded"] for v in versions)
        for v in versions:
            row["playbackAssets"] += self.assets(item, v, sources, v is primary, made_from)
            if v["package"] and not v["superseded"]:
                row["subtitleAssets"] += [dict(s, **TITLES_OWN) for s in self.subtitles(item, v, sources)]
                row["subtitleAssets"] += self.attached(item, v)
                row["fontAssets"] += self.fonts(item, v)
            elif v["package"] is None and not plays:
                row["subtitleAssets"] += self.attached(item, v)
        return row

    def assets(self, item, v, sources, is_primary, made_from=None):
        out = []
        of = {id(src): sid for sid, src in sources.items()}
        # an original is found among the sources of its own version: every version names its original
        # original.<ext>, so another version's source may carry the same name
        ids = (v.get("version") or {}).get("sourceIds")
        mine = [sources[s] for s in ids if s in sources] if isinstance(ids, list) else list(sources.values())
        for i, name in enumerate(v["kept"]):
            src = next((s for s in mine if s.get("file", {}).get("name") == name), None)
            stream = next((x for x in (src or {}).get("streams") or []
                           if x.get("type") == "video" and not (x.get("dispositions") or {}).get("attachedPic")), None)
            out.append({"id": did(item["itemId"], "asset", v["id"], name), "kind": "primary",
                        "path": os.path.join(v["dir"], name),
                        "codec": (stream or {}).get("codec"),
                        "resolution": f"{stream['width']}x{stream['height']}"
                        if stream and stream.get("width") and stream.get("height") else None,
                        "bitrateKbps": ((src or {}).get("container") or {}).get("bitrate") // 1000
                        if ((src or {}).get("container") or {}).get("bitrate") else None,
                        "sizeBytes": (src or {}).get("file", {}).get("sizeBytes"), "hash": None,
                        "isPrimary": bool(i == 0 and (is_primary or (
                            made_from is not None and src is not None and of.get(id(src)) in made_from))),
                        "audioCodec": None, "audioLanguage": None, "audioChannels": None,
                        "audioBitrateKbps": None, "audioTrackCount": None, "subtitleTrackCount": None,
                        "durationMs": ((src or {}).get("container") or {}).get("durationMs")})
        pkg = v["package"]
        if pkg and not v["superseded"]:
            ren = pkg.get("renditions") or {}
            video = (ren.get("video") or [{}])[0]
            audio = next((a for a in ren.get("audio") or [] if a.get("default")), None) \
                or (ren.get("audio") or [None])[0]
            out.append({"id": did(item["itemId"], "asset", v["id"], pkg["packageId"]), "kind": "packaged",
                        "path": os.path.join(v["dir"], "package.json"), "codec": video.get("codec"),
                        "resolution": f"{video['width']}x{video['height']}"
                        if video.get("width") and video.get("height") else None,
                        "bitrateKbps": (pkg["peakBandwidthBps"] // 1000) if pkg.get("peakBandwidthBps")
                        else ((video["bitrateBps"] // 1000) if video.get("bitrateBps") else None),
                        "sizeBytes": pkg.get("sizeBytes"), "hash": None, "isPrimary": False,
                        "audioCodec": (audio or {}).get("codec"), "audioLanguage": (audio or {}).get("language"),
                        "audioChannels": (audio or {}).get("channels"),
                        "audioBitrateKbps": ((audio or {}).get("bitrateBps") // 1000)
                        if (audio or {}).get("bitrateBps") else None,
                        "audioTrackCount": len(ren.get("audio") or []),
                        "subtitleTrackCount": len(pkg.get("subtitles") or []),
                        "durationMs": pkg.get("durationMs")})
        return out

    def subtitles(self, item, v, sources=None):
        """The subtitle rows of a version's package — and of the sidecars its sources keep once their
        originals are gone. A subtitle made from a sidecar has no row of its own while its original waits
        beside the sidecar: the catalog's row of the sidecar stands for it, at the arrivals, which are no
        part of the record. Once the original is deleted the catalog points that row at the package's
        subtitle, in the sidecar's language, and the row of a sidecar nothing was made from at the copy
        the source folder keeps — which has no label of its own the record could give back."""
        sources = sources or {}
        gone = lambda sid: v.get("whole") or sid in (v.get("gone") or ()) or sid in (v.get("deletedSources") or ())
        out, made = [], set()
        for s in v["package"].get("subtitles") or []:
            language, f = s.get("language"), s.get("fromSidecar")
            if f:
                made.add(f)
                sid = f.split("/")[1] if f.count("/") == 2 else None
                if not gone(sid):
                    continue
                kept = next((x for x in (sources.get(sid) or {}).get("sidecars") or [] if x.get("file") == f), {})
                language = kept.get("language", language)
            # never the package's default: that is what its playlist says, and which subtitle a viewer
            # gets is behaviour, which the database keeps and no record holds
            styled = s.get("styled") if isinstance(s.get("styled"), dict) else {}
            script = inside(v["dir"], styled.get("path")) if styled.get("format") in STYLED_FORMATS else None
            out.append({"id": did(item["itemId"], "subtitle", v["id"], s["id"]),
                        "path": os.path.join(v["dir"], s["path"]), "format": s.get("format"),
                        "language": language, "label": s.get("title") or "", "isDefault": False,
                        "styledPath": script, "styledFormat": styled["format"] if script else None})
        item_dir = os.path.dirname(os.path.dirname(v["dir"]))
        for sid in v.get("version", {}).get("sourceIds") or []:
            for x in (sources.get(sid) or {}).get("sidecars") or [] if gone(sid) else []:
                if x.get("kind") == "subtitle" and x.get("file") not in made:
                    out.append({"id": did(item["itemId"], "subtitle", sid, x["file"]),
                                "path": os.path.join(item_dir, x["file"]), "format": x.get("format"),
                                "language": x.get("language"), "label": None, "isDefault": False,
                                "styledPath": None, "styledFormat": None})
        return out

    def fonts(self, item, v):
        """The rows of the fonts of a version's package, in their order, as katalog-manager keeps them
        (db/migrations/053): each at its place among the package's fonts (ordinal, from 0), by a
        name-based id of the title, the version and that place, with its file, its format (one of
        FONT_FORMATS, else none), the names a script asks for it by and the attachment it was taken from.
        A font whose path leaves the version's folder is none of the package's, and keeps its place
        empty."""
        out = []
        for i, f in enumerate(v["package"].get("fonts") or []):
            path = inside(v["dir"], f.get("path")) if isinstance(f, dict) else None
            if not path:
                continue
            index = f.get("sourceStreamIndex")
            out.append({"id": did(item["itemId"], "font", v["id"], i), "versionId": v["id"], "path": path,
                        "format": f.get("format") if f.get("format") in FONT_FORMATS else None,
                        "names": [n for n in f.get("names") or [] if isinstance(n, str) and n.strip()],
                        "ordinal": i,
                        "sourceStreamIndex": index if isinstance(index, int) and not isinstance(index, bool) else None})
        return out

    def attached(self, item, v):
        """The rows of the subtitles attached to the title in the folder of the version v: each file
        directly in its subs/ named as one is, rebuilt from that name and that folder — its language,
        cased as the catalog spells a BCP 47 tag, WebVTT, whether it is SDH, the version it follows and
        its hash — and never the default. Whatever no record holds stays empty: how it was made
        (origin), the label it was given, who attached it and when."""
        out = []
        subs = os.path.join(v["dir"], "subs")
        for name in (listdir(subs) if os.path.isdir(subs) else []):
            m = ATTACHED_NAME.match(name)
            if not m or not os.path.isfile(os.path.join(subs, name)):
                continue
            out.append({"id": did(item["itemId"], "subtitle", v["id"], name), "path": os.path.join(subs, name),
                        "format": "webvtt", "language": bcp47_cased(m.group(2)), "label": None, "isDefault": False,
                        "isSdh": bool(m.group(4)), "origin": None, "versionId": v["id"],
                        "sha256": "sha256:" + m.group(1), "attachedBy": None, "attachedAt": None,
                        "styledPath": None, "styledFormat": None})
        return out

    # -------------------------------------------------- bonus material
    def extra_rows(self, d, item, meta, events=()):
        """One row per finished extra beside a movie or series: what extra.json recorded, what the
        projection decided about showing it, and what there is to play — the original kept beside it
        and the package, in the shape an item's playback rows have. An extra that never finished is
        left out: a packaged one is finished by its .complete, one that keeps only its original by its
        checksums file. So is one an extra-removed event retired, whether or not its folder is gone."""
        iid = item["itemId"]
        decided = ((meta or {}).get("library") or {}).get("extras") or {}
        retired = {e.get("extraId") for e in events if e.get("kind") == "extra-removed" and e.get("extraId")}
        base = os.path.join(d, "extras")
        rows = []
        for xid in (listdir(base) if os.path.isdir(base) else []):
            xp = os.path.join(base, xid)
            if not os.path.isdir(xp) or not UUID_RE.match(xid):
                continue
            if xid in retired:
                self.note(f"{iid}: extra {xid} was removed by an event; its folder is ignored")
                continue
            try:
                x = load(os.path.join(xp, "extra.json"))
            except (OSError, ValueError) as e:
                self.note(f"{iid}: extra {xid} has no extra.json to rebuild from ({e})")
                continue
            marker = os.path.isfile(os.path.join(xp, ".complete"))
            has_package = os.path.isfile(os.path.join(xp, "package.json"))
            packaged = marker and has_package
            original_only = not marker and not has_package and os.path.isfile(os.path.join(xp, "checksums.sha256")) \
                and not any(os.path.exists(os.path.join(xp, n)) for n in EXTRA_DIRS)
            if not (packaged or original_only):
                self.note(f"{iid}: extra {xid} never finished, so it is left out")
                continue
            package = None
            if marker:
                try:
                    package = load(os.path.join(xp, "package.json"))
                except (OSError, ValueError) as e:
                    self.note(f"{iid}: the package of extra {xid} could not be read ({e})")
            kept = [n for n in x.get("originalFiles") or [] if isinstance(n, str)]
            sizes = {o.get("name"): o.get("sizeBytes") for o in x.get("originals") or [] if isinstance(o, dict)}
            facts = {n: {"file": {"name": n, "sizeBytes": sizes.get(n)}, "streams": x.get("streams") or [],
                         "container": x.get("container") or {}} for n in kept}
            v = {"id": xid, "dir": xp, "kept": kept, "package": package, "superseded": False}
            decision = decided.get(xid) or {}
            rows.append({
                "id": xid, "itemId": iid, "kind": x.get("kind"), "title": x.get("title"),
                "localizedTitles": dict(x.get("localizedTitles") or {}), "language": x.get("language"),
                "runtimeMs": x.get("runtimeMs"), "seasonNumber": x.get("seasonNumber"),
                "createdAt": x.get("createdAt"), "createdBy": x.get("createdBy"),
                "order": decision.get("order"), "hidden": bool(decision.get("hidden")), "label": decision.get("label"),
                "origin": dict(x.get("origin") or {}),
                "playbackAssets": self.assets(item, v, facts, False),
                "subtitleAssets": self.subtitles(item, v) if package else []})
        return rows


# ---------------------------------------------------------------- comparing with a database
def path_parts(x):
    return str(x.get("path") or "").replace("\\", "/").split("/")


def attached_row(x):
    """Whether a subtitle row is one of a subtitle attached to its title: its file is named as one,
    directly in the subs/ of a version folder (versions/<versionId>/subs/), or — in an export that
    carries it — it has an origin, which a title's own subtitle has not."""
    p = path_parts(x)
    return (len(p) >= 4 and p[-2] == "subs" and p[-4] == "versions" and bool(UUID_RE.match(p[-3]))
            and bool(ATTACHED_NAME.match(p[-1]))) or bool(x.get("origin"))


def attached_key(x):
    """An attached subtitle's row by its file: the version folder it lies in, and the name its bytes
    give it. Where the tree or the database mounts the library is no part of it."""
    p = path_parts(x)
    return (p[-3] if len(p) >= 3 else "", p[-1])


def normalise_attached(x):
    """An attached subtitle's row as it can be compared: its hash in the form the library writes one,
    sha256:<hex>, whichever form the row holds, and the moment it was attached to the second."""
    out = dict(x)
    digest = str(out.get("sha256") or "").strip().lower()
    digest = digest[len("sha256:"):] if digest.startswith("sha256:") else digest
    if re.fullmatch(r"[0-9a-f]{64}", digest):
        out["sha256"] = "sha256:" + digest
    if "attachedAt" in out:
        out["attachedAt"] = stamp(out["attachedAt"])
    return out


LIST_KEYS = {
    "playbackAssets": lambda x: x.get("kind"),
    "subtitleAssets": lambda x: (x.get("language"), os.path.basename(str(x.get("path") or ""))),
    "attachedSubtitles": attached_key,
    # a font is the one at its place among the fonts of the package the title plays
    "fontAssets": lambda x: x.get("ordinal"),
    # an image row is one kind of an image, so the bytes alone do not name it: a backdrop that is the
    # poster is two rows of one file
    "artwork": lambda x: (x.get("sha256"), x.get("kind")),
    # a credit is one person in one role: a credited name or a job that changed is that credit changed,
    # never one lost and another gained, and two namesakes in one role stay two credits
    "people": lambda x: (x.get("personId"), x.get("role")),
    "chapters": lambda x: x.get("startMs"),
    "segments": lambda x: (x.get("kind"), x.get("startMs")),
    "externalIds": lambda x: x.get("source"),
    "trailers": lambda x: (x.get("site"), x.get("externalId")),
}
SET_FIELDS = ("genres", "tags")
# The lists whose entries are compared only in the fields the database's entry carries: an image row
# gained its dimensions, its primary flag and its TMDB path with the people list, and a credit its job,
# character, billing order and episode count when credits became general, and an export from before
# them does not make every image or credit on storage differ. A tree from before them is compared in
# all of them: the export's value against none, the database knowing more until it is projected again.
CARRIED_ENTRY_FIELDS = {"artwork": ("width", "height", "isPrimary", "sourcePath"),
                        "people": ("job", "character", "order", "episodeCount"),
                        # what a subtitle row gained with attached subtitles (katalog-manager's migration 048),
                        # and with styled subtitles (053)
                        "subtitleAssets": ATTACHED_FIELDS + STYLED_FIELDS,
                        "attachedSubtitles": ATTACHED_FIELDS + STYLED_FIELDS}
# The fields of a list's entries --compare never compares, whatever --ignore-fields says: of an attached
# subtitle, what no record holds.
UNRECORDED_ENTRY_FIELDS = {"attachedSubtitles": ATTACHED_UNRECORDED}
# The fields of an item row compared only when the export's row carries them, for the same reason:
# items do not carry the first two yet, coveredBy only once the catalog links covered episodes, and
# fontAssets only once it keeps the fonts of a package (053).
CARRIED_ITEM_FIELDS = ("tmdbFetchedAt", "tmdbChangedAt", "coveredBy", "fontAssets")
# A person's row says when the catalog last asked its source about them, and the day of the change it
# last saw there. Asking moves both and changes nothing of the person: the row's modifiedAt — and so
# its projection — moves only when a value does. --compare never compares them, whatever
# --ignore-fields says: a database rebuilt from the tree asks again sooner, and has lost nothing.
PERSON_BOOKKEEPING = ("tmdbFetchedAt", "tmdbChangedAt")
# Behaviour, not data: which subtitle a viewer gets is the player's rule, or a default a person chose,
# which the database keeps and no record holds. The rebuild writes isDefault false, and --compare never
# compares it, whatever --ignore-fields says.
BEHAVIOUR = ("isDefault",)


def moment_of(value):
    """A timestamp as an aware datetime — one without a zone read as UTC, the way the writer reads it —
    or None when it is not one."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        t = datetime.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def stamp(value):
    """A timestamp in one form and to the second, the precision an export prints, so one moment
    written two ways compares as one; anything else as it is."""
    t = moment_of(value)
    return utc(t) if t else value


def day(value):
    """A date as a record holds one: the date part of a timestamp; anything else as it is."""
    m = DAY_RE.match(value.strip()) if isinstance(value, str) else None
    return m.group(0) if m else value


def raw_of(a):
    """The bytes an export's image row carries, or b"" when it carries none it can decode."""
    try:
        return base64.b64decode(a.get("base64") or "", validate=False)
    except (ValueError, TypeError):
        return b""


def artwork_key(a):
    """An export carries the bytes and the tree carries their hash: comparing the hash compares the
    image itself, whichever side it came from. The bytes win over a hash the row records beside them,
    and a bare hex digest is the same hash as sha256:<hex>."""
    raw = raw_of(a)
    if raw:
        return "sha256:" + hashlib.sha256(raw).hexdigest()
    digest = str(a.get("sha256") or "").strip().lower()
    return ("sha256:" + digest if re.fullmatch(r"[0-9a-f]{64}", digest) else digest) or None


def normalise_artwork(a):
    """One image row as it can be compared: its bytes reduced to their hash, its fetchedAt to the
    second, and of the fields an image row gained later only those the row carries."""
    out = {"kind": a.get("kind"), "contentType": a.get("contentType"), "sha256": artwork_key(a),
           "fetchedAt": stamp(a.get("fetchedAt")),
           "sizeBytes": a.get("sizeBytes") if a.get("sizeBytes") is not None else len(raw_of(a)) or None}
    for key in CARRIED_ENTRY_FIELDS["artwork"]:
        if key in a:
            out[key] = bool(a[key]) if key == "isPrimary" else a[key]
    return out


def one_line(v):
    """A text as a record keeps one that is a line — a title, a name, a label: on one line, without the
    whitespace around it, none when nothing is left; anything else as it is."""
    if not isinstance(v, str):
        return v
    return v.replace("\r", " ").replace("\n", " ").strip() or None


def paragraphs(v):
    """A text as a record keeps a longer one — an overview, a tagline, a biography: without the
    whitespace around it, none when nothing is left; anything else as it is."""
    if not isinstance(v, str):
        return v
    return v.strip() or None


# The texts of a row, and of its lists' entries, compared as a record keeps them: its writers take the
# whitespace around a text and a line break out of one that is a line, and keep no empty one, so the
# forms of one text that a database may hold — "Chapter 1" and " Chapter 1", an overview and the same
# overview followed by a tab — are one text, and an empty title is none.
ONE_LINE_FIELDS = ("title", "sortTitle", "name", "sortName", "birthPlace", "knownForDepartment")
PARAGRAPH_FIELDS = ("description", "tagline")
ENTRY_TEXTS = {"people": ("name", "job", "character"), "chapters": ("title",), "segments": ("source", "label"),
               "subtitleAssets": ("label",), "trailers": ("title",)}


def text_form(out):
    """out, a row or a person, with its texts as a record keeps them (one_line, paragraphs)."""
    for key in ONE_LINE_FIELDS:
        if key in out:
            out[key] = one_line(out[key])
    for key in PARAGRAPH_FIELDS:
        if key in out:
            out[key] = paragraphs(out[key])
    if isinstance(out.get("alsoKnownAs"), list):
        out["alsoKnownAs"] = [one_line(x) for x in out["alsoKnownAs"]]
    if isinstance(out.get("biography"), dict):
        out["biography"] = {k: paragraphs(v) for k, v in out["biography"].items()}
    for key, fields in ENTRY_TEXTS.items():
        if isinstance(out.get(key), list):
            out[key] = [dict(e, **{f: one_line(e[f]) for f in fields if f in e}) if isinstance(e, dict) else e
                        for e in out[key]]
    return out


def normalise(row):
    """A catalog row as it can be compared: the artwork reduced to its hash, its freshness in one form,
    its texts as a record keeps them (text_form), nothing else changed."""
    out = dict(row)
    out["artwork"] = [normalise_artwork(a) for a in row.get("artwork") or [] if isinstance(a, dict)]
    if "tmdbFetchedAt" in out:
        out["tmdbFetchedAt"] = stamp(out["tmdbFetchedAt"])
    if "tmdbChangedAt" in out:
        out["tmdbChangedAt"] = day(out["tmdbChangedAt"])
    if isinstance(row.get("trailers"), list):
        # a downloaded trailer moved into its extra's folder, under the name the library gives an
        # original, so of its local copy only whether there is one can be compared: neither where it
        # lives nor the name it came with
        out["trailers"] = [dict(t, localPath="a local copy") if isinstance(t, dict) and t.get("localPath") else t
                           for t in row["trailers"]]
    if isinstance(row.get("subtitleAssets"), list):
        # a subtitle attached to the title is compared apart, in what its file's name and folder say:
        # never as a row of the package's or the source's that one side lacks
        subs = [x for x in row["subtitleAssets"] if isinstance(x, dict)]
        attached = [normalise_attached(x) for x in subs if attached_row(x)]
        if attached:
            out["subtitleAssets"] = [x for x in subs if not attached_row(x)]
            out["attachedSubtitles"] = attached
    # no tagline is no tagline, however a row says it: a record keeps none for an empty one, and no
    # whitespace around one
    return text_form(out)


def instant(value):
    """A timestamp as an aware datetime, or None when it is not one."""
    try:
        t = datetime.datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else None


ITEM_TYPES = ("movie", "series", "episode")


def logged_as(entry):
    """What a deletion log entry deleted: 'item' — an entry of an item's type, or of none, as every
    entry of an export from before people were logged is — 'person', or None for a type the format
    does not know, which proves nothing."""
    kind = entry.get("type")
    return "item" if not kind or kind in ITEM_TYPES else "person" if kind == "person" else None


def deletion_log(export, of="item"):
    """The database's record of what it deleted — its items, or with of='person' its people — by id,
    or None when there is no log: the key is absent, or null because the catalog keeps no log yet. An
    empty list is a log that says nothing was deleted, which is not the same thing."""
    if export.get("deletedItems") is None:
        return None
    return {str(e["id"]): e for e in export["deletedItems"]
            if isinstance(e, dict) and e.get("id") and logged_as(e) == of}


def untyped_log(export):
    """Whether the deletion log holds entries and none of them says what it deleted: an export from
    before people were logged, which can name no person as deleted."""
    entries = [e for e in export.get("deletedItems") or [] if isinstance(e, dict)]
    return bool(entries) and not any(e.get("type") for e in entries)


def folder_newest(tree, newest):
    """The newest moment stated anywhere in each item's folder: a series folder holds its episodes,
    so they count for it."""
    out = dict(newest)
    for iid, row in tree.items():
        parent = row.get("parentId")
        if parent in out and newest.get(iid) and (out[parent] is None or instant(newest[iid]) > instant(out[parent])):
            out[parent] = newest[iid]
    return out


def existence(tree, db, log, newest):
    """Which items exist on one side only, and why. tree and db are rows keyed by id; log is the
    deletion log or None; newest is the newest moment each folder's records state. Returns
    {class: [(id, note)]} for orphan, lost and missing."""
    out = {"orphan": [], "lost": [], "missing": []}
    within = folder_newest(tree, newest)
    for iid in sorted(set(tree) - set(db)):
        row = tree[iid]
        if log is None:
            out["lost"].append((iid, "the export carries no deletion log, so nothing can be called deleted"))
            continue
        parent = row.get("parentId")
        entry = log.get(iid) or (log.get(parent) if parent and parent not in db else None)
        how = "deleted" if iid in log else "its series was deleted"
        deleted = instant((entry or {}).get("deletedAt"))
        # An episode deleted with its series shares the series folder's verdict: the deletion it
        # relies on is the series', and anything newer in that folder contradicts it.
        latest = within.get(iid) if iid in log else within.get(parent)
        if entry is None:
            out["lost"].append((iid, "not in the deletion log"))
        elif deleted is None:
            out["lost"].append((iid, f"{how}, but the log entry has no deletedAt to prove it"))
        elif latest and instant(latest) and instant(latest) > deleted:
            out["lost"].append((iid, f"{how} {entry['deletedAt']}, but its folder holds a record of {latest}: "
                                     f"created again since"))
        else:
            out["orphan"].append((iid, f"{how} {entry['deletedAt']} by {entry.get('deletedBy') or 'unknown'}"))
    out["missing"] = [(iid, "not on storage") for iid in sorted(set(db) - set(tree))]
    return out


CLASSES = (
    ("orphan", "orphan — on storage and in the deletion log, nothing newer: the database deleted it, safe to remove"),
    ("lost", "lost — on storage, not in the database, and no deletion explains it: restore candidates"),
    ("missing", "missing record — in the database, not on storage"),
)
PEOPLE_CLASSES = (
    ("orphan", "people: orphan — on storage and in the deletion log as a person, nothing newer: the database deleted them, "
               "safe to remove once no item record credits them"),
    ("unreferenced", "people: unreferenced — on storage, not in the database, nothing it holds credits them and the log does "
                     "not name them: kept, never swept"),
    ("lost", "people: lost — on storage, not in the database, and credited by an item on storage: restore candidates"),
    ("missing", "people: missing record — in the database, not on storage"),
)
FRESHNESS = (
    ("stale", "stale projection — the database changed after it was projected: project it again, never edit the file"),
    ("ahead", "projection ahead of the database — it reflects a later state of the row than the export holds: "
              "an export older than the tree, or a database restored from before it"),
)
PEOPLE_FRESHNESS = tuple((key, "people: " + label) for key, label in FRESHNESS)
LISTED = 200


def freshness(mine, theirs):
    """How the state of the row a projection reflects (mine, its databaseUpdatedAt) stands to the row
    the export holds (theirs, its modifiedAt): 'stale' when the row was modified after it, 'ahead' when
    the projection reflects a later state than the export holds, 'unknown' when the projection does
    not say, and None when they agree or the export holds no modification time. To the second, the
    precision an export prints."""
    d = moment_of(theirs)
    if d is None:
        return None
    t = moment_of(mine)
    if t is None:
        return "unknown"
    d, t = d.replace(microsecond=0), t.replace(microsecond=0)
    return "stale" if d > t else "ahead" if d < t else None


def judge(found, rid, mine, theirs):
    """File one row both sides hold under its freshness class. Returns True when its projection does
    not say which state it reflects, so its freshness is unknown."""
    v = freshness(mine.get("modifiedAt"), theirs.get("modifiedAt"))
    if v == "stale":
        found["stale"].append((rid, f"the row was modified {theirs['modifiedAt']}, after the {mine['modifiedAt']} "
                                    f"this projection reflects"))
    elif v == "ahead":
        found["ahead"].append((rid, f"this projection reflects {mine['modifiedAt']}, and the export's row was "
                                    f"modified {theirs['modifiedAt']}"))
    return v == "unknown"


def report_classes(lines, classes, labels, rows_of, what, counts):
    """Each class on its own, with every id. Returns how many of them count as differences: those
    counts(class, id) says count — of the missing records, those a subset is not expected to lack."""
    n = 0
    for key, label in labels:
        found = classes[key]
        if not found:
            continue
        counted = sum(1 for iid, _ in found if counts(key, iid))
        excused = len(found) - counted if key == "missing" else 0
        lines.append(f"  {label}: {len(found)} {what}"
                     + (f", {excused} of which a subset is expected to lack" if excused else ""))
        for iid, why in found[:LISTED]:
            title = (rows_of(iid) or {}).get("title") or (rows_of(iid) or {}).get("name")
            lines.append(f"      {iid} {title!r} — {why}")
        if len(found) > LISTED:
            lines.append(f"      … and {len(found) - LISTED} more")
        n += counted
    return n


def person_ids(v):
    """A person's reference ids in the form person.json keys them, from either form an export uses."""
    if isinstance(v, dict):
        # An export keeps every key of the shape and writes null for an id it does not know;
        # person.json leaves such a key out, so drop it here too or every gap reads as a difference.
        return {k: str(x) for k, x in v.items() if x not in (None, "")}
    out = {}
    for e in v or []:
        field = PERSON_ID_FIELD.get(str((e or {}).get("source") or "").lower())
        if field and (e or {}).get("externalId"):
            out[field] = str(e["externalId"])
    return out


def normalise_person(p, text_language):
    """A person as the export carries them, in the shape of a rebuilt person row, keeping only the
    fields the export carries: a field it does not carry is not compared."""
    out = {"id": str(p["id"])}
    for key in PERSON_FIELDS:
        if key not in p:
            continue
        v = p[key]
        if key == "biography" and not isinstance(v, dict):
            v = {text_language: v} if v else {}
        elif key == "externalIds":
            v = person_ids(v)
        elif key == "artwork":
            v = normalise({"artwork": v})["artwork"]
        elif key == "tmdbFetchedAt":
            v = stamp(v)
        elif key in ("birthDate", "deathDate", "tmdbChangedAt"):
            v = day(v)
        out[key] = v
    return text_form(out)


def database_people(export, text_language):
    """The people the database holds: its own list when the export carries one, and otherwise
    everyone its items credit, by personId and name — all a catalog without person records knows."""
    if isinstance(export.get("people"), list):
        return {str(p["id"]): normalise_person(p, text_language)
                for p in export["people"] if isinstance(p, dict) and p.get("id")}
    out = {}
    for row in export.get("items") or []:
        for c in row.get("people") or []:
            if c.get("personId") and c["personId"] not in out:
                out[c["personId"]] = text_form({"id": c["personId"], "name": c.get("name")})
    return out


def people_existence(tree_people, db_people, tree, item_classes, log=None, newest=None):
    """A person only on storage is an orphan when the deletion log names them as a person — the
    catalog deletes a person no title credits any more — and nothing in their folder is newer than
    that deletion; an item record on storage that still credits them is a note, and keeps the folder
    from the sweep. Otherwise a person only on storage is lost when an item on storage that is lost,
    or that the database holds, credits them, and unreferenced when nothing the database holds
    credits them: then nothing would restore them, and nothing sweeps them either. log is the
    people's deletion log or None; newest the newest moment each person folder states."""
    credited = {}
    for iid, row in tree.items():
        for c in row.get("people") or []:
            credited.setdefault(c.get("personId"), set()).add(iid)
    of = {key: {iid for iid, _ in found} for key, found in item_classes.items()}
    out = {"orphan": [], "unreferenced": [], "lost": [], "missing": []}
    for pid in sorted(set(tree_people) - set(db_people)):
        by = credited.get(pid, set())
        entry = (log or {}).get(pid)
        deleted = instant((entry or {}).get("deletedAt"))
        latest = (newest or {}).get(pid)
        logged = ""
        if entry is not None and deleted is None:
            logged = "; in the deletion log as a person, but the entry has no deletedAt to prove it"
        elif entry is not None and latest and instant(latest) and instant(latest) > deleted:
            logged = f"; deleted {entry['deletedAt']}, but their folder holds a record of {latest}: created again since"
        elif entry is not None:
            still = (f"; a note: {', '.join(sorted(by))} on storage still credits them, so the sweep keeps their "
                     f"folder until no item record does") if by else ""
            out["orphan"].append((pid, f"deleted {entry['deletedAt']} by {entry.get('deletedBy') or 'unknown'}{still}"))
            continue
        live = sorted(by - of["orphan"] - of["lost"])
        if by & of["lost"]:
            out["lost"].append((pid, f"credited by {sorted(by & of['lost'])[0]}, which is lost{logged}"))
        elif live:
            out["lost"].append((pid, f"credited by {live[0]}, which the database holds{logged}"))
        elif by:
            out["unreferenced"].append((pid, f"only items the database deleted credit them{logged}"))
        else:
            out["unreferenced"].append((pid, f"nothing on storage credits them{logged}"))
    out["missing"] = [(pid, "not on storage") for pid in sorted(set(db_people) - set(tree_people))]
    return out, credited


def outside_arrivals(row, arrivals):
    """An export's item row without what the record does not hold: the asset and subtitle rows of the
    files that wait at the arrivals — an original stays there until its package is recorded, and is no
    part of the record — and the row of an original that was retired (kind original)."""
    roots = [os.path.normpath(a) for a in arrivals]
    at = lambda p: any(os.path.normpath(str(p or "")) == r or os.path.normpath(str(p or "")).startswith(r + os.sep)
                       for r in roots)
    out = dict(row)
    if isinstance(row.get("playbackAssets"), list):
        out["playbackAssets"] = [a for a in row["playbackAssets"] if isinstance(a, dict)
                                 and a.get("kind") != "original" and not at(a.get("path"))]
    if isinstance(row.get("subtitleAssets"), list):
        out["subtitleAssets"] = [x for x in row["subtitleAssets"] if isinstance(x, dict) and not at(x.get("path"))]
    return out


def compare(tree_rows, tree_people, export, ignore, subset=False, text_language="und", newest=None, extras=(),
            people_newest=None, arrivals=(), differences=None):
    """Both directions, field by field. Returns (lines, number of differences, number of orphans safe
    to remove). newest is the newest moment each item folder's records state, by item id, and
    people_newest each person folder's, by person id. extras are the tree's bonus material, which the
    catalog has no table for yet: they are counted, never compared. Behaviour is never compared.
    differences, a path, gets every field difference (write_differences): the lines show five of each."""
    ignore = set(ignore) | set(BEHAVIOUR)
    # a styled subtitle's script is a file beside the subtitle's, which moved with it
    if "path" in ignore:
        ignore.add("styledPath")
    tree = {r["id"]: normalise(r) for r in tree_rows}
    db = {r["id"]: normalise(outside_arrivals(r, arrivals)) for r in export.get("items") or []}
    log, people_log = deletion_log(export), deletion_log(export, "person")
    lines = []
    if log is None:
        lines.append("  the export carries no deletion log (deletedItems is "
                     + ("null" if "deletedItems" in export else "absent")
                     + "), so nothing on storage can be called deleted")
    elif untyped_log(export):
        lines.append("  the deletion log's entries say nothing of what they deleted, as before people were logged: "
                     "every one is an item's, so no person on storage can be called deleted")
    if extras:
        lines.append(f"  extras: {len(extras)} on storage, not compared: the catalog has no table for them yet")
    classes = existence(tree, db, log, newest or {})
    again = sorted(iid for iid in set(log or {}) & set(db))
    n = report_classes(lines, classes, CLASSES, lambda iid: tree.get(iid) or db.get(iid), "item(s)",
                       lambda key, iid: key == "lost" or (key == "missing" and not subset))
    if again:
        lines.append(f"  in the deletion log but held by the database again: {len(again)} item(s), "
                     f"compared as the live items they are")
        lines += [f"      {iid}" for iid in again[:LISTED]]

    mine = {p["id"]: normalise(p) for p in tree_people}
    theirs = database_people(export, text_language)
    who, credited = people_existence(mine, theirs, tree, classes, people_log, people_newest)
    n += report_classes(lines, who, PEOPLE_CLASSES, lambda pid: mine.get(pid) or theirs.get(pid), "person(s)",
                        lambda key, pid: key == "lost" or (key == "missing" and (not subset or bool(credited.get(pid)))))
    back = sorted(pid for pid in set(people_log or {}) & set(theirs))
    if back:
        lines.append(f"  people in the deletion log but held by the database again: {len(back)} person(s), "
                     f"compared as the live people they are")
        lines += [f"      {pid}" for pid in back[:LISTED]]
    removable = len(classes["orphan"]) + sum(1 for pid, _ in who["orphan"] if not credited.get(pid))

    # how fresh each projection both sides hold is: the state of its row it reflects, against the row
    fresh, people_fresh, unknown = {"stale": [], "ahead": []}, {"stale": [], "ahead": []}, 0
    if "modifiedAt" not in ignore:
        unknown += sum(judge(fresh, iid, tree[iid], db[iid]) for iid in sorted(set(tree) & set(db)))
        unknown += sum(judge(people_fresh, pid, mine[pid], theirs[pid]) for pid in sorted(set(mine) & set(theirs)))
    n += report_classes(lines, fresh, FRESHNESS, lambda iid: tree.get(iid), "item(s)", lambda key, iid: True)
    n += report_classes(lines, people_fresh, PEOPLE_FRESHNESS, lambda pid: mine.get(pid), "person(s)",
                        lambda key, pid: True)
    if unknown:
        lines.append(f"  freshness unknown: {unknown} projection(s) do not say which state of their database row "
                     f"they reflect (no databaseUpdatedAt), so whether they are stale cannot be told")
    went_stale = {rid for rid, _ in fresh["stale"] + people_fresh["stale"]}

    fields = {}
    for iid in sorted(set(tree) & set(db)):
        a, b = tree[iid], db[iid]
        for key in sorted(set(a) | set(b)):
            if key in ignore or key == "modifiedAt" or (key in CARRIED_ITEM_FIELDS and key not in b):
                continue
            n += diff_field(fields, iid, key, a, b, ignore)
    for pid in sorted(set(mine) & set(theirs)):
        for key in sorted(k for k in theirs[pid] if k not in ("id", "modifiedAt") and k not in ignore
                          and k not in PERSON_BOOKKEEPING):
            n += diff_field(fields, pid, key, mine[pid], theirs[pid], ignore, "people.")
    for key in sorted(fields):
        rows = fields[key]
        lines.append(f"  {key}: {len(rows)} difference(s)")
        for iid, a, b in rows[:5]:
            lines.append(f"      {iid}: storage {a!r} != database {b!r}" + (" — stale projection" if iid in went_stale else ""))
        if len(rows) > 5:
            lines.append(f"      … and {len(rows) - 5} more")
    if differences:
        write_differences(differences, fields)
    return lines, n, removable


def write_differences(path, fields):
    """Every field difference, one JSON object a line, for a tool to act on: the field, the row's id
    (an item's, or a person's for people.*), only — "storage" or "database" when one side alone holds
    an entry of a list or a member of a set, else null — and what storage and the database hold, null
    for the side that holds nothing."""
    with open(path, "w", encoding="utf-8", errors="backslashreplace") as f:
        for key in sorted(fields):
            for iid, a, b in fields[key]:
                only = None
                if a == "not on storage":                 # a set's member the database alone holds
                    only, a, b = "database", None, b
                elif a == "not in the database":          # one storage alone holds
                    only, a, b = "storage", b, None
                elif b == "missing":                      # a list's entry storage alone holds
                    only, b = "storage", None
                elif a == "missing":
                    only, a = "database", None
                f.write(json.dumps({"field": key, "id": iid, "only": only, "storage": a, "database": b},
                                   ensure_ascii=False, default=str) + "\n")


def diff_field(fields, iid, key, a, b, ignore, prefix=""):
    """One field of two rows: a list by the key of its entries, a set by its members, anything else
    by value — a person's externalIds among them, which is a map where an item's is a list. Returns
    the number of differences."""
    if key in LIST_KEYS and not isinstance(a.get(key), dict) and not isinstance(b.get(key), dict):
        return diff_list(fields, iid, key, a.get(key) or [], b.get(key) or [], ignore, prefix)
    if key in SET_FIELDS or (prefix and key in ("alsoKnownAs", "lockedFields")):
        not_here = sorted(set(b.get(key) or []) - set(a.get(key) or []))
        not_there = sorted(set(a.get(key) or []) - set(b.get(key) or []))
        fields.setdefault(prefix + key, []).extend([(iid, "not on storage", v) for v in not_here] +
                                                    [(iid, "not in the database", v) for v in not_there])
        if not fields[prefix + key]:
            del fields[prefix + key]
        return len(not_here) + len(not_there)
    if a.get(key) != b.get(key):
        fields.setdefault(prefix + key, []).append((iid, a.get(key), b.get(key)))
        return 1
    return 0


def diff_list(fields, iid, key, mine, theirs, ignore, prefix=""):
    keyer = LIST_KEYS[key]
    a = {keyer(x): x for x in mine}
    b = {keyer(x): x for x in theirs}
    n = 0
    for k in sorted(set(a) - set(b), key=str):
        fields.setdefault(prefix + key, []).append((iid, a[k], "missing"))
        n += 1
    for k in sorted(set(b) - set(a), key=str):
        fields.setdefault(prefix + key, []).append((iid, "missing", b[k]))
        n += 1
    carried, never = CARRIED_ENTRY_FIELDS.get(key, ()), UNRECORDED_ENTRY_FIELDS.get(key, ())
    for k in sorted(set(a) & set(b), key=str):
        for f in sorted(set(a[k]) | set(b[k])):
            if f in ignore or f in never or (f in carried and f not in b[k]):
                continue
            if a[k].get(f) != b[k].get(f):
                fields.setdefault(f"{prefix}{key}.{f}", []).append((iid, a[k].get(f), b[k].get(f)))
                n += 1
    return n


def main():
    ap = argparse.ArgumentParser(prog="library-v2-rebuild.py",
                                 description="Produce the catalog contents a v2 tree implies.")
    ap.add_argument("root", help="the library root holding movies/, series/ and people/")
    ap.add_argument("--out", help="write the rows here as JSON; stdout gets the summary either way")
    ap.add_argument("--compare", help="a catalog export to report against, in both directions")
    ap.add_argument("--text-language", default="und",
                    help="the localized title the description and tagline are read from")
    ap.add_argument("--ignore-fields", default="id,path,hash",
                    help="fields that cannot agree by construction; comma-separated. A subtitle's isDefault is "
                         "never compared: it is behaviour, which no record holds")
    ap.add_argument("--arrivals-root", action="append", default=[],
                    help="where the platform keeps the files that are not the record, e.g. <root>/.work: the "
                         "export's asset and subtitle rows of files there are not compared; repeatable")
    ap.add_argument("--shard", default="",
                    help="read one shard of the tree only — movies/<shard>/ and series/<shard>/, and the people "
                         "their items credit — to compare with an export of that shard")
    ap.add_argument("--subset", action="store_true",
                    help="the tree holds only some of the database's items: rows only the database "
                         "has are reported but are not a difference")
    ap.add_argument("--differences", metavar="FILE",
                    help="with --compare: write every field difference here, one JSON object a line — the "
                         "field, the id, which side alone holds an entry (only), and both sides' values — where "
                         "the summary shows five of each field")
    ap.add_argument("--leave-out", metavar="FILE",
                    help="item ids, one a line, the database holds and the tree is not to: what a migration "
                         "left out by design (music, disc images) or did not adopt. They are taken out of the "
                         "export before the compare, and counted")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")  # a name no output encoding holds stops nothing

    r = Rebuild(os.path.abspath(args.root), args.text_language, shard=args.shard or None)
    r.run()
    out = {"generatedAt": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
           .isoformat().replace("+00:00", "Z"),
           "root": r.root, "items": r.items, "people": r.people, "extras": r.extras, "storage": r.storage,
           "notes": r.notes}
    if args.out:
        # half a surrogate pair, which a record's \u escape may give, is written as that escape again
        with open(args.out, "w", encoding="utf-8", errors="backslashreplace") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
            f.write("\n")
    kinds = {}
    for row in r.items:
        kinds[row["type"]] = kinds.get(row["type"], 0) + 1
    print(f"rebuilt: {kinds}, people: {len(r.people)}, extras: {len(r.extras)}, "
          f"playback assets: {sum(len(x['playbackAssets']) for x in r.items)}, "
          f"subtitles: {sum(len(x['subtitleAssets']) for x in r.items)}, "
          f"images: {sum(len(x['artwork']) for x in r.items) + sum(len(p['artwork']) for p in r.people)}")
    for n in r.notes:
        print("  note " + n)
    if not args.compare:
        return 0
    ignore = {x.strip() for x in args.ignore_fields.split(",") if x.strip()} | set(BEHAVIOUR)
    export = parse(args.compare)
    left_out = 0
    if args.leave_out:
        with open(args.leave_out, encoding="utf-8") as f:
            leave = {l.strip() for l in f if l.strip() and not l.startswith("#")}
        items = export.get("items") or []
        export["items"] = [i for i in items if i.get("id") not in leave]
        left_out = len(items) - len(export["items"])
        # and the people only they credit: a person they share with an item the tree holds stays,
        # and is compared where that item is
        gone = {c.get("personId") for i in items if i.get("id") in leave for c in i.get("people") or []}
        kept = {c.get("personId") for i in export["items"] for c in i.get("people") or []}
        only_theirs = gone - kept - {None}
        people_left_out = 0
        if isinstance(export.get("people"), list):
            before = len(export["people"])
            export["people"] = [p for p in export["people"] if not isinstance(p, dict) or p.get("id") not in only_theirs]
            people_left_out = before - len(export["people"])
    lines, n, orphans = compare(r.items, r.people, export, ignore, args.subset, args.text_language, r.newest,
                                extras=r.extras, people_newest=r.people_newest, arrivals=args.arrivals_root,
                                differences=args.differences)
    print(f"compared with {args.compare} (ignoring {', '.join(sorted(ignore)) or 'nothing'}):")
    if args.leave_out:
        print(f"  left out: {left_out} item(s) of the export that {args.leave_out} names"
              + (f", and {people_left_out} person(s) only they credit" if people_left_out else ""))
    for line in lines:
        print(line)
    tail = f"; {orphans} orphan(s) on storage are safe to remove" if orphans else ""
    print(("the tree and the database agree" if not n else f"{n} difference(s)") + tail)
    return 1 if n else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ArithmeticError, AttributeError, LookupError, OSError, RecursionError, TypeError, ValueError) as e:
        # a document of a shape no writer gives: an answer, and never the one of a tree that agrees
        print(f"can't finish: {type(e).__name__}: {str(e)[:300]}".encode("ascii", "backslashreplace").decode())
        sys.exit(2)
