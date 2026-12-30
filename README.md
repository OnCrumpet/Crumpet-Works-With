# What works with a remote or a controller

[Crumpet Market](https://github.com/OnCrumpet/Crumpet-Market) is an app store for desktops,
phones, handhelds and TVs. Hardly any app says whether it can be used from the sofa, so Crumpet
Market asks the people who have it: *Can you use it with just the remote? With a game
controller?* This repository is where their answers are kept and counted.

**The easiest way to answer is in Crumpet Market:** Make Crumpet better, For everyone. It posts
your answer here for you. (That is coming in a later version: no release has it yet.)

## How it works

1. Each app has an issue, named after its listing (`fdroid:org.example.sofa`). An answer is a
   comment on it, under the GitHub name of whoever gave it.
2. Within minutes, as a rule, [`scripts/count.py`](scripts/count.py) counts each person's latest answer for each
   app and kind of device.
3. The counts are published as one file,
   [`works-with.json`](https://raw.githubusercontent.com/OnCrumpet/Crumpet-Works-With/published/works-with.json).
   Every copy of Crumpet Market fetches the whole file once a day, so nobody learns which app
   you are looking at.

Crumpet Market says "People say: works with just the remote" once at least three people agree and
they are at least three times as many as those who say otherwise. An answer about an older version
still counts, and is marked as that. No answer ever hides an app.

## An answer by hand

    app: fdroid:org.example.sofa
    tv-remote: yes
    gamepad: partly
    device: android-tv
    version: 21.1

| Line | |
|---|---|
| `app` | The listing, as in the issue's title |
| `tv-remote`, `gamepad` | `yes`, `partly` or `no`. Leave out what you haven't tried |
| `device` | `android`, `linux`, `windows` or `macos`, then `-tv`, `-desk`, `-phone` or `-handheld` |
| `version` | The version you have. Leave it out if you don't know |

What you say of an app on one kind of device takes the place of what you said before. (With a
controller, your newest word counts once for all your devices of one system.) Anything else you
write is read by people and not counted.

Apps from someone's own lists, stores and files are not counted, nor the packages of a system's
package manager: their names can be private.

## Taking an answer back

In Crumpet Market, answer "Haven't tried". By hand, send one without an answer. It no longer counts
from the next count on, and Crumpet Market shows that within a day or so.

That leaves what you wrote before where it was. To remove it too, delete all your comments about
the app. The first answer about an app is the issue itself, which only the maintainers can delete:
ask them to in a comment on it.

## What is public

Your answer, its date and your GitHub name, as with any comment on GitHub, and the version of
Crumpet Fetch that sent it. Nothing else about you or your device is sent.

## Licence

The answers' counts and everything else here are [CC0](LICENSE): use them for anything. The names
of the controls are [AppStream's own](https://www.freedesktop.org/software/appstream/docs/chap-Metadata.html#tag-relations),
so what people found can be passed on to an app's makers as it is.
