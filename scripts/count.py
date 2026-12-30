#!/usr/bin/env python3
"""Count what people say of each app into the one list Crumpet Fetch reads.

People say it from Crumpet Market, under "Make Crumpet better", "For everyone". Each answer is
a comment under their own GitHub name (the first one about an app opens its issue), in lines
this script reads:

    app: fdroid:org.example.sofa
    tv-remote: yes
    gamepad: partly
    device: android-tv
    version: 21.1

What somebody says of an app on one kind of device takes the place of whatever they said of
it there before: their latest word counts, once. One with no answer in it takes theirs back.
With a controller, it counts once for all their devices of one system.
Anything in another form is a comment, and is not counted.

    count.py works-with.json

It talks to GitHub through `gh`, as whoever `GH_TOKEN` is, and changes nothing there.
"""
import json
import os
import re
import subprocess
import sys

REPO = os.environ.get("GITHUB_REPOSITORY", "OnCrumpet/Crumpet-Works-With")
# As `Control`, `Word` and `device_of` in Crumpet Fetch's crates/fetch/src/works_with.rs
# write them. Anything else is not an answer.
CONTROLS = ("tv-remote", "gamepad")
WORDS = ("yes", "partly", "no")
DEVICE = re.compile(r"(android|linux|windows|macos)-(tv|desk|phone|handheld)")
VERSION = re.compile(r"[A-Za-z0-9._+~:-]{1,60}")
# A listing anyone can have. The person's own lists and files are nobody else's business,
# and no copy of Crumpet Market asks about them.
APP = re.compile(r"(?!(?:own|repo|flatpak|retro|torrent|web|recipe|aur|pacman|apt|dnf|zypper|apk):)[a-z][a-z0-9-]*:[!-~]+")
LONGEST_APP = 200
# The most apps one account's word counts on, its newest. Nobody has more to say in earnest,
# and the list has to stay small enough for every copy of Crumpet Market to fetch.
MOST = 500
UNFIT = set("`<>[]|*\\@")
LINE = re.compile(r"^(app|device|version|tv-remote|gamepad): (\S+)[ \t]*\r?$", re.M)


def gh(path):
    command = ["gh", "api", "--paginate", "--slurp", path]
    out = subprocess.run(command, check=True, capture_output=True, text=True).stdout
    return [item for page in json.loads(out) for item in page]


def is_app(app):
    return len(app) <= LONGEST_APP and bool(APP.fullmatch(app)) and not UNFIT & set(app)


def answer_in(body):
    """(app, device, version, {control: word}) said by a comment, or None."""
    said = {}
    for name, value in LINE.findall(body or ""):
        # Said twice, it is not clear which is meant.
        if name in said:
            return None
        said[name] = value
    app, device, version = said.get("app", ""), said.get("device", ""), said.get("version", "")
    if not is_app(app) or not DEVICE.fullmatch(device) or (version and not VERSION.fullmatch(version)):
        return None
    words = {control: said[control] for control in CONTROLS if control in said}
    if any(word not in WORDS for word in words.values()):
        return None
    return app, device, version, words


def tally(posts):
    """The counts of each app, by its id in small letters, from every post, oldest first."""
    latest, names = {}, {}
    for post in sorted(posts, key=lambda post: (post.get("created_at") or "", post.get("id") or 0)):
        user = post.get("user") or {}
        answer = answer_in(post.get("body"))
        # A bot's word is not a person's.
        if not answer or user.get("type") != "User" or not user.get("id"):
            continue
        app, device, version, words = answer
        names.setdefault(app.lower(), app)
        key = (user["id"], app.lower(), device)
        # (Taken out first, so that the order is that of their last words.)
        latest.pop(key, None)
        latest[key] = (version, words, (post.get("created_at") or "")[:10])
    rows, counted, spoken = {}, set(), {}
    for (who, app, device), (version, words, day) in reversed(latest.items()):
        apps = spoken.setdefault(who, set())
        if app not in apps and len(apps) >= MOST:
            continue
        apps.add(app)
        for control, word in words.items():
            # What works with a controller on Linux does so on a desk and on a TV, and Crumpet
            # Fetch adds these up: somebody with both is one person all the same.
            where = device.split("-")[0] if control == "gamepad" else device
            if (who, app, control, where) in counted:
                continue
            counted.add((who, app, control, where))
            row = rows.setdefault((app, device, control, version), {
                "device": device, "control": control, "version": version, "yes": 0, "partly": 0, "no": 0, "last": ""})
            row[word] += 1
            row["last"] = max(row["last"], day)
    counts = {}
    for key in sorted(rows):
        counts.setdefault(key[0], {"app": names[key[0]], "said": []})["said"].append(rows[key])
    return counts


def places(issues):
    """The issue answers about each app go to: the first that is named after it and can still
    be written on."""
    found, opened = {}, {}
    for issue in sorted(issues, key=lambda issue: issue["number"]):
        app = (issue.get("title") or "").strip()
        if not is_app(app) or issue.get("locked") or app.lower() in found:
            continue
        # (As with answers: one account does not fill the list.)
        who = (issue.get("user") or {}).get("id")
        opened[who] = opened.get(who, 0) + 1
        if opened[who] <= MOST:
            found[app.lower()] = (app, issue["number"])
    return found


def listed(issues, comments):
    issues = [issue for issue in issues if "pull_request" not in issue]
    counts = tally(issues + comments)
    apps = []
    where = places(issues)
    for key in sorted(counts.keys() | where.keys()):
        name, number = where.get(key, ("", 0))
        entry = counts.get(key, {"app": name, "said": []})
        apps.append({"app": entry["app"], "issue": number, "said": entry["said"]})
    return {"format": 1, "apps": apps}


def main():
    issues = gh(f"repos/{REPO}/issues?state=all&per_page=100")
    comments = gh(f"repos/{REPO}/issues/comments?per_page=100")
    made = listed(issues, comments)
    with open(sys.argv[1], "w", encoding="utf-8") as file:
        json.dump(made, file, separators=(",", ":"), ensure_ascii=False)
        file.write("\n")
    answers = sum(row[word] for app in made["apps"] for row in app["said"] for word in WORDS)
    print(f"{answers} answers about {len(made['apps'])} apps")


if __name__ == "__main__":
    main()
