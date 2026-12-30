"""What counts as somebody's word on an app. Run: python3 scripts/count_test.py"""
import unittest

from count import MOST, answer_in, listed

APP = "fdroid:org.example.sofa"


def said(who, *lines, app=APP, device="android-tv", version="2.0", day="2026-12-30", kind="User", **more):
    # As `Answer::body` in Crumpet Fetch writes it.
    body = "\n".join(["```", f"app: {app}", *lines, f"device: {device}", *([f"version: {version}"] if version else []),
                      "```", "Sent by Crumpet Fetch 0.13.0.", ""])
    return {"user": {"login": f"user{who}", "id": who, "type": kind}, "created_at": f"{day}T10:00:00Z", "body": body, **more}


def opened(number, title=APP, who=99, body="", **more):
    return {"number": number, "title": title, "user": {"login": "x", "id": who, "type": "User"},
            "created_at": "2026-12-01T00:00:00Z", "body": body, **more}


def rows(*comments, issues=()):
    apps = listed(list(issues), list(comments))["apps"]
    return [(row["control"], row["version"], row["yes"], row["partly"], row["no"]) for app in apps for row in app["said"]]


class Count(unittest.TestCase):
    def test_the_list_is_in_the_form_crumpet_fetch_reads(self):
        first = said(1, "tv-remote: yes", "gamepad: partly", day="2026-12-29")
        made = listed([opened(7, who=1, body=first["body"])], [said(2, "tv-remote: yes")])
        self.assertEqual(made, {"format": 1, "apps": [{"app": APP, "issue": 7, "said": [
            {"device": "android-tv", "control": "gamepad", "version": "2.0", "yes": 0, "partly": 1, "no": 0, "last": "2026-12-01"},
            {"device": "android-tv", "control": "tv-remote", "version": "2.0", "yes": 2, "partly": 0, "no": 0, "last": "2026-12-30"},
        ]}]})

    def test_a_persons_latest_word_counts_once(self):
        old, new = said(1, "tv-remote: no", version="1.0", day="2026-12-01"), said(1, "tv-remote: yes")
        self.assertEqual(rows(new, old), [("tv-remote", "2.0", 1, 0, 0)])
        # On another kind of device it is another word.
        self.assertEqual(len(rows(new, said(1, "gamepad: yes", device="linux-desk"))), 2)
        # With a controller, three devices of one system are still one person: the newest.
        three = [said(1, f"gamepad: {word}", device=f"linux-{use}", day=f"2026-12-0{day}")
                 for word, use, day in (("no", "tv", 1), ("yes", "desk", 3), ("no", "handheld", 2))]
        self.assertEqual(rows(*three), [("gamepad", "2.0", 1, 0, 0)])
        self.assertEqual(len(rows(*three, said(1, "gamepad: yes", device="android-tv"))), 2)
        # One with no answer in it takes theirs back.
        self.assertEqual(rows(old, said(1)), [])

    def test_one_account_cannot_fill_the_list(self):
        many = [said(1, "tv-remote: yes", app=f"github:a/b{n}", day=f"2026-{n // 600 + 1:02}-01") for n in range(700)]
        found = listed([], many + [said(2, "tv-remote: yes")])["apps"]
        self.assertEqual(len(found), MOST + 1)
        self.assertIn("github:a/b699", [app["app"] for app in found], "the newest are the ones kept")
        # Nor with issues that hold no answer.
        empty = [opened(n + 1, title=f"github:a/b{n}", who=1) for n in range(700)]
        found = listed(empty + [opened(900, who=2)], [])["apps"]
        self.assertEqual((len(found), found[0]["issue"]), (MOST + 1, 900))

    def test_only_a_person_and_only_the_known_form(self):
        self.assertEqual(rows(said(1, "tv-remote: yes", kind="Bot")), [])
        self.assertEqual(rows({"user": None, "body": said(1, "tv-remote: yes")["body"]}), [])
        for body in (None, "", "I like it", "app: sofa\ndevice: android-tv\ntv-remote: yes"):
            self.assertIsNone(answer_in(body))
        for wrong in (said(1, "tv-remote: maybe"), said(1, "tv-remote: yes", "tv-remote: no"),
                      said(1, "tv-remote: yes", device="toaster-tv"), said(1, "tv-remote: yes", app="own:nas/notes"),
                      said(1, "tv-remote: yes", app="apt:acme-vpn"), said(1, "tv-remote: yes", app="recipe:mine"),
                      said(1, "tv-remote: yes", app="github:a/" + "b" * 200),
                      said(1, "tv-remote: yes", app="github:a/<b>"), said(1, "tv-remote: yes", version="1|2")):
            self.assertIsNone(answer_in(wrong["body"]), wrong["body"])

    def test_an_answer_counts_for_the_app_it_names_wherever_it_is(self):
        other = said(1, "tv-remote: yes", app="github:A/B")
        made = listed([opened(4), opened(9, "github:a/b"), opened(12, "github:A/b")], [other, said(2, "tv-remote: yes", app="github:a/b")])
        self.assertEqual([(app["app"], app["issue"], len(app["said"])) for app in made["apps"]],
                         [(APP, 4, 0), ("github:A/B", 9, 1)])
        self.assertEqual(made["apps"][1]["said"][0]["yes"], 2)

    def test_a_locked_issue_a_pull_request_and_another_title_are_nowhere_to_send_to(self):
        made = listed([opened(1, locked=True), opened(2, pull_request={}), opened(3, "Hello"), opened(5)], [])
        self.assertEqual([app["issue"] for app in made["apps"]], [5])


if __name__ == "__main__":
    unittest.main()
