#!/usr/bin/env python3
"""Tell search engines which pages changed (IndexNow), after a deploy.

IndexNow is a free, open way to say "these addresses changed, come and read
them" instead of waiting for a search engine's next visit. Bing takes it, and
shares it with the other engines that take part (Yandex, Naver, Seznam, Yep).
Google does not take part.

    python3 .github/scripts/indexnow.py --before <commit> --after <commit>          # print what would be sent
    python3 .github/scripts/indexnow.py --before <commit> --after <commit> --send   # send it
    python3 .github/scripts/indexnow.py --all --send                                # every page in sitemap.xml

What is sent: the address of every page in sitemap.xml whose file changed
between the two commits. If the key file is new in that range (the first deploy
with IndexNow), every page in the sitemap is sent once. Pages that are not in
the sitemap are never sent.

The key is not a secret. IndexNow asks for it to be published on the site, at
https://edpicker.com/<key>.txt, which is how the engines know a request comes
from the site's owner. The key file is the .txt file in the repository's top
folder whose name and content are the same 8 to 128 letters, digits or dashes.

This script never fails a deploy: every problem is printed as a warning and the
exit code is 0.
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://edpicker.com"
ENDPOINT = "https://api.indexnow.org/indexnow"
AGENT = "edpicker.com deploy (IndexNow)"


def git(*args):
    done = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else None


def warn(message):
    print(f"::warning::IndexNow: {message}")


def find_key():
    """The key file: <key>.txt in the top folder, holding the key and nothing else."""
    found = []
    for file in sorted(ROOT.glob("*.txt")):
        if re.fullmatch(r"[A-Za-z0-9-]{8,128}", file.stem) and file.read_text(encoding="utf-8").strip() == file.stem:
            found.append(file.stem)
    return found[0] if len(found) == 1 else None


def sitemap_addresses(text):
    return re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", text)


def address_of(path):
    """index.html is the home page; every other file is served under its own name."""
    return SITE + "/" if path == "index.html" else f"{SITE}/{path}"


def pages_to_send(before, after, key, everything):
    """(addresses, why) for this deploy, in sitemap order."""
    listed = sitemap_addresses((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    if everything:
        return listed, "every page in the sitemap was asked for"
    known = before and not re.fullmatch(r"0+", before) and git("cat-file", "-e", f"{before}^{{commit}}") is not None
    changed = git("diff", "--name-only", before, after) if known and after else None
    if changed is None:
        return [], "the commit before this deploy is not known, so there is no list of changed pages"
    files = set(changed.split())
    if f"{key}.txt" in files:
        return listed, "the IndexNow key is new, so every page in the sitemap is sent once"
    wanted = {address_of(path) for path in files}
    if "sitemap.xml" in files:  # a page newly added to the sitemap counts as changed
        earlier = set(sitemap_addresses(git("show", f"{before}:sitemap.xml") or ""))
        wanted |= set(listed) - earlier
    return [address for address in listed if address in wanted], f"{len(files)} file(s) changed in this deploy"


def fetch(request):
    """(status, body) of a request; status 0 when the server could not be reached."""
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as error:
        return 0, str(error)


MEANING = {
    200: "received",
    202: "received; the key is still being checked",
    400: "the request was not in the right form",
    403: "the key was not accepted (is the key file live on the site?)",
    422: "an address does not belong to this site, or the key does not match",
    429: "too many requests; nothing more is sent until the next deploy",
}


def main():
    parser = argparse.ArgumentParser(description="Tell search engines which pages changed (IndexNow).")
    parser.add_argument("--before", default="", help="the commit that was live before this deploy")
    parser.add_argument("--after", default="HEAD", help="the commit being deployed")
    parser.add_argument("--all", action="store_true", help="send every page in sitemap.xml")
    parser.add_argument("--send", action="store_true", help="send; without it the list is only printed")
    args = parser.parse_args()

    key = find_key()
    if not key:
        warn("no key file (or more than one) in the top folder; nothing sent.")
        return
    addresses, why = pages_to_send(args.before, args.after, key, args.all)
    outside = [a for a in addresses if not a.startswith(SITE + "/")]
    if outside:
        warn(f"sitemap.xml lists addresses outside {SITE}: {outside[:3]}; nothing sent.")
        return
    print(f"IndexNow: {len(addresses)} page(s) to tell search engines about ({why}).")
    for address in addresses:
        print(f"  {address}")
    if not addresses:
        return
    if not args.send:
        print("Not sent: this is a dry run.")
        return

    # The engines read the key from the live site, so check it is there first.
    key_address = f"{SITE}/{key}.txt"
    status, body = fetch(urllib.request.Request(key_address, headers={"User-Agent": AGENT}))
    if status != 200 or body.strip() != key:
        warn(f"the key file is not live at {key_address} (status {status}); nothing sent.")
        return
    payload = json.dumps({"host": SITE.split("//")[1], "key": key, "keyLocation": key_address, "urlList": addresses}).encode("utf-8")
    request = urllib.request.Request(ENDPOINT, data=payload, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": AGENT})
    status, body = fetch(request)
    if status in (200, 202):
        print(f"IndexNow: sent {len(addresses)} page(s). Answer {status}: {MEANING[status]}.")
    else:
        warn(f"not accepted. Answer {status or 'none'}: {MEANING.get(status, body.strip()[:200] or 'no answer')}.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # never fail a deploy over this
        warn(f"stopped by an error: {error!r}")
    sys.exit(0)
