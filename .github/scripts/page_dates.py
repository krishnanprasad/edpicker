#!/usr/bin/env python3
"""Do the pages say the right "last changed" date?

A page states when it last changed in up to four places: "dateModified" in its
structured data, the article:modified_time tag, a visible "Updated 3 December
2026" line, and <lastmod> in sitemap.xml. Search engines and audit tools compare
those dates with the page itself; a page whose words changed while its date
stood still is reported as stale (Ahrefs: "Date modified not updated after
content change"). That happens easily: a new blog post adds a link to itself
inside two or three older posts, and nobody touches their dates.

    python3 .github/scripts/page_dates.py          # list every page; exit 1 if any date is behind
    python3 .github/scripts/page_dates.py --fix    # also bring the dates that are behind up to date
    python3 .github/scripts/page_dates.py --warn   # for the deploy log: warnings only, always exit 0

"The day the words last changed" comes from git: the newest commit (or the
uncommitted file, counted as today) in which the text inside <main> differs from
the version before it. The commit that first added a file is not a change: the
page keeps the date it came with. Dates written in the text are left out of the
comparison, so correcting a date is not itself a change. So is the site's own
offer of the free check (the box near the top of a post and the panel at its
end): it is the same on every post and is not the article. Days are in Indian time.

Only pages listed in sitemap.xml are looked at. --fix never moves a date back.
"""
import html
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://edpicker.com/"
IST = timezone(timedelta(hours=5, minutes=30))
MONTHS = "January February March April May June July August September October November December".split()
A_DATE = re.compile(r"\b\d{1,2}\s+(?:%s)\s+20\d\d\b" % "|".join(MONTHS))


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def words(source):
    """The page's own words: the text inside <main>, without scripts, tags or written dates."""
    block = (re.search(r"<main\b.*?</main>", source, re.S) or re.search(r"<article\b.*?</article>", source, re.S)
             or re.search(r"<body\b.*?</body>", source, re.S))
    text = block.group(0) if block else source
    text = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", text, flags=re.S)
    # The offer of the free check (the box near the top of a post, the panel at
    # its end) is the site's, not the article's: rewording it does not make an
    # article "updated".
    text = re.sub(r'<aside class="check-nudge".*?</aside>', " ", text, flags=re.S)
    text = re.sub(r"<section\b[^>]*\bdata-blog-cta\b[^>]*>.*?</section>", " ", text, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return re.sub(r"\s+", " ", A_DATE.sub(" ", text)).strip()


def last_change(path):
    """(when, where) the words of this file last changed after it was first added, or None if they never did."""
    versions = []  # newest first: (when, label, words)
    current = words((ROOT / path).read_text(encoding="utf-8"))
    for line in git("log", "--format=%H|%cI", "HEAD", "--", path).strip().splitlines():
        commit, when = line.split("|")
        versions.append((datetime.fromisoformat(when).astimezone(IST), commit[:7], words(git("show", f"{commit}:{path}"))))
    if not versions or versions[0][2] != current:
        versions.insert(0, (datetime.now(IST), "not committed yet", current))
    for i, (when, label, text) in enumerate(versions[:-1]):
        if versions[i + 1][2] != text:
            return when, label
    return None


def day(value):
    return value[:10]


def main():
    fix, warn = "--fix" in sys.argv, "--warn" in sys.argv
    sitemap_path = ROOT / "sitemap.xml"
    sitemap = sitemap_path.read_text(encoding="utf-8")
    behind = []
    print(f"{'page':60} {'words changed':14} {'page says':11} {'sitemap':11}")
    for address, lastmod in re.findall(r"<loc>%s([^<]*)</loc>\s*<lastmod>([^<]*)</lastmod>" % re.escape(SITE), sitemap):
        path = address or "index.html"
        file = ROOT / path
        if not file.exists():
            behind.append(f"{path}: listed in sitemap.xml but the file is missing")
            continue
        source = file.read_text(encoding="utf-8")
        stated = sorted({day(v) for v in re.findall(r'"dateModified"\s*:\s*"([^"]+)"', source)})
        change = last_change(path)
        if not change:
            print(f"{path[:60]:60} {'as first added':14} {(max(stated) if stated else '-'):11} {lastmod:11}")
            continue
        when, where = change
        changed = when.strftime("%Y-%m-%d")
        notes = []
        new_source = source
        if stated and max(stated) < changed:
            notes.append(f"dateModified {max(stated)}")

            def stamp(match):  # keep the style already used: a day, or a day and time
                old = match.group(2)
                return match.group(1) + (when.strftime("%Y-%m-%dT%H:%M:%S+05:30") if "T" in old else changed) + match.group(3)

            new_source = re.sub(r'("dateModified"\s*:\s*")([^"]+)(")', stamp, new_source)
            new_source = re.sub(r'(<meta\s+property="(?:article:modified_time|og:updated_time)"\s+content=")([^"]+)(")', stamp, new_source)
            written = f"{when.day} {MONTHS[when.month - 1]} {when.year}"
            new_source = re.sub(r"(\bUpdated\s+)" + A_DATE.pattern, lambda m: m.group(1) + written, new_source)
        if day(lastmod) < changed:
            notes.append(f"sitemap {lastmod}")
            if fix:
                sitemap = re.sub(r"(<loc>%s</loc>\s*<lastmod>)[^<]*(</lastmod>)" % re.escape(SITE + address), r"\g<1>%s\g<2>" % changed, sitemap)
        if fix and new_source != source:
            file.write_text(new_source, encoding="utf-8")
        print(f"{path[:60]:60} {changed:14} {(max(stated) if stated else '-'):11} {lastmod:11} {'BEHIND: ' + ', '.join(notes) + f' (words changed in {where})' if notes else ''}")
        if notes:
            behind.append(f"{path}: words changed on {changed} ({where}) but it still says {' and '.join(notes)}")
    if fix:
        sitemap_path.write_text(sitemap, encoding="utf-8")
        print(f"\n{len(behind)} page(s) brought up to date." if behind else "\nEvery date is up to date.")
        return 0
    if behind:
        print()
        for line in behind:
            print(("::warning::" if warn else "BEHIND  ") + line)
        print("\nTo correct them: python3 .github/scripts/page_dates.py --fix")
    else:
        print("\nEvery date is up to date.")
    return 0 if (warn or not behind) else 1


if __name__ == "__main__":
    sys.exit(main())
