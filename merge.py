"""Assemble an edition JSON from per-section part files.

Usage:  python merge.py YYYY-MM-DD

Reads   editions/parts/YYYY-MM-DD/
          header.json          {"date_long", "issue", "generated_at", "quote", "number"}   (all optional)
          <section>.json       {"stories": [ ...story objects as in SCHEMA.md... ]}
                               one file per section: models practical eng safety cyber doom hardware bench math physics science
          dossier-<id>.json    {"status", "update", "timeline_add": [...], "background_add": [...]}
                               optional "title", "image", "background" (full replacement)
                               The dossiers are the previous edition's, plus any dossier-<id>.json present.
                               A new dossier's part file must also give "section" and "title".
                               To drop a dossier, list its id in editions/parts/<date>/drop-dossiers.txt.
Writes  editions/YYYY-MM-DD.json  (then run render.py on it as usual)

Anything missing or unreadable is replaced by a fallback so the edition still publishes:
  - a missing section gets one "no update today" story pointing to that section's most recent story
    (a section that has never had a story is simply left out)
  - a missing dossier is carried over from the previous edition with status "nochange"
  - a missing header is rebuilt from the date and the previous issue number
Every fallback is listed in the output (lines starting with FALLBACK) so the run can report it.
"""
import sys, os, json, glob, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
ED = os.path.join(BASE, "editions")
SECTIONS = ["models", "practical", "eng", "safety", "cyber", "doom", "hardware", "bench", "math", "physics", "science"]
NAMES = {"models": "New Models", "practical": "Practical AI", "eng": "AI for Engineers",
         "safety": "AI Safety Research", "cyber": "AI and Cybersecurity",
         "doom": "Doom Watch", "hardware": "AI Hardware", "bench": "Benchmarks",
         "math": "Mathematics", "physics": "Physics", "science": "AI Science"}
notes = []


def note(msg):
    notes.append(msg)
    print("FALLBACK:", msg)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except Exception as ex:
        print("WARN: cannot read %s: %s" % (os.path.basename(path), ex))
        return None


def previous_editions(date):
    out = []
    for p in sorted(glob.glob(os.path.join(ED, "????-??-??.json")), reverse=True):
        if os.path.basename(p)[:10] <= date:  # <= so a same-day re-run builds on that morning's edition
            d = load(p)
            if d:
                out.append(d)
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python merge.py YYYY-MM-DD")
    date = sys.argv[1]
    day = datetime.date.fromisoformat(date)
    parts = os.path.join(ED, "parts", date)
    prevs = previous_editions(date)
    prev = prevs[0] if prevs else {}

    # header
    h = load(os.path.join(parts, "header.json")) or {}
    if not h:
        note("header.json missing: issue number and date rebuilt, no quote/number")
    data = {
        "date": date,
        "date_long": h.get("date_long") or day.strftime("%A, %B ") + str(day.day) + day.strftime(", %Y"),
        "issue": h.get("issue") or (prev.get("issue", 0) + 1),
        "generated_at": h.get("generated_at") or datetime.datetime.now().strftime("%H:%M"),
    }
    for k in ("quote", "number"):
        if isinstance(h.get(k), dict) and h[k].get("url"):
            data[k] = h[k]

    # sections
    stories, seen = [], set()
    for sec in SECTIONS:
        part = load(os.path.join(parts, sec + ".json"))
        items = (part or {}).get("stories") if isinstance(part, dict) else None
        items = [s for s in (items or []) if isinstance(s, dict) and s.get("title") and (s.get("source") or {}).get("url")]
        if not items:
            ref = next((s for d in prevs for s in d.get("stories", []) if s.get("section") == sec and not s.get("stub")), None)
            note("%s: no usable stories, 'no update today' placeholder used" % sec)
            if not ref:
                continue
            items = [{
                "id": sec + "-no-update", "stub": True, "kicker": NAMES[sec], "suptitle": "No update today",
                "title": "No new %s story in today’s edition" % NAMES[sec],
                "standfirst": "Nothing for this section made it into today’s edition. The most recent story was: “%s”." % ref.get("title", ""),
                "body": ["No %s story was included in today’s edition. The most recent one in this section, from %s, was: “%s”."
                         % (NAMES[sec], (ref.get("source") or {}).get("date") or "a previous edition", ref.get("title", "")),
                         ref.get("standfirst", "")],
                "source": ref.get("source"),
            }]
        for s in items:
            s["section"] = sec
            base, i = s.get("id") or (sec + "-story"), 2
            sid = base
            while sid in seen:
                sid, i = "%s-%d" % (base, i), i + 1
            s["id"] = sid
            seen.add(sid)
            stories.append(s)
    real = [s for s in stories if not s.get("stub")]
    if not real:
        sys.exit("ERROR: no stories at all; nothing to publish")

    # exactly one lead, at most 3 featured
    leads = [s for s in stories if s.get("lead")]
    for s in leads[1:]:
        s.pop("lead")
    if not leads:
        pick = next((s for s in real if s.get("featured")), real[0])
        pick["lead"] = True
        note("no lead story: promoted '%s'" % pick["id"])
    lead = next(s for s in stories if s.get("lead"))
    lead.pop("featured", None)
    for s in [s for s in stories if s.get("featured")][3:]:
        s.pop("featured")
    data["stories"] = stories

    # dossiers
    old = {d["id"]: d for d in prev.get("dossiers", [])}
    drop = set((open(os.path.join(parts, "drop-dossiers.txt"), encoding="utf-8").read().split()
                if os.path.exists(os.path.join(parts, "drop-dossiers.txt")) else []))
    ids = [d for d in old if d not in drop]
    ids += [os.path.basename(p)[8:-5] for p in sorted(glob.glob(os.path.join(parts, "dossier-*.json")))
            if os.path.basename(p)[8:-5] not in ids and os.path.basename(p)[8:-5] not in drop]
    dossiers = []
    for did in ids:
        part = load(os.path.join(parts, "dossier-%s.json" % did))
        if did not in old and not (isinstance(part, dict) and part.get("section") and part.get("title")):
            note("new dossier %s: part file lacks section or title, skipped" % did)
            continue
        base = json.loads(json.dumps(old.get(did, {"id": did, "section": (part or {}).get("section"),
                                                     "title": did, "background": [], "timeline": []})))
        if not isinstance(part, dict) or not part.get("update"):
            base["status"] = "nochange"
            base["update"] = "No update in today’s edition. " + (base.get("update") or "")
            note("dossier %s: carried over unchanged" % did)
        else:
            for k in ("status", "update", "title", "image", "background", "section"):
                if k in part:
                    base[k] = part[k]
            base["background"] = base.get("background", []) + list(part.get("background_add") or [])
            have = {(t.get("date"), t.get("text")) for t in base.get("timeline", [])}
            base["timeline"] = base.get("timeline", []) + [t for t in part.get("timeline_add") or []
                                                           if (t.get("date"), t.get("text")) not in have]
        dossiers.append(base)
    data["dossiers"] = dossiers

    # sources from the stories
    srcs, urls = [], set()
    for s in real:
        for x in [s.get("source") or {}] + list(s.get("extra_sources") or []):
            u = x.get("url")
            if u and u not in urls:
                urls.add(u)
                srcs.append({"title": s["title"], "outlet": x.get("name", ""), "url": u})
    data["sources"] = srcs

    for s in stories:
        s.pop("stub", None)
    out = os.path.join(ED, date + ".json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("OK: wrote %s — %d stories (%d placeholders), lead '%s', %d fallbacks"
          % (out, len(stories), len(stories) - len(real), lead["id"], len(notes)))


main()
