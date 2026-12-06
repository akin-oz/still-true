"""N14: `record --replaces ID` changes what it is given. Every other field comes from the old rule: paths,
words, runs, use, check, until. A field given on the new record wins, and an empty value clears it."""
import sys
import unittest

from test_record import Project

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import state  # noqa: E402

NEW_TEXT = "Run the unit tests before a release"


class ReplacingKeepsWhatIsNotGiven(Project):
    def setUp(self):
        super().setUp()
        for folder in ("src/api", "src/web"):
            (self.root / folder).mkdir(parents=True)
        done = self.record("--new", "--paths", "src/api/**", "--words", "release,deploy", "--runs", "npm run build",
                           "--use", "npm run test:unit", "--check", "absent:legacy.txt", "--until", "tag:v2")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.old = self.rules()[0]
        self.assertEqual(self.old["check"], [{"absent": "legacy.txt"}, {"path": "src/api"}])

    def replaced(self, *args, rule=NEW_TEXT):
        before = self.rules()[0]
        done = self.record("--replaces", before["id"], *args, rule=rule)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.rules()), 1)
        return self.rules()[0], done.stdout

    def test_a_reworded_rule_keeps_every_field(self):
        new, said = self.replaced()
        self.assertEqual(new["text"], NEW_TEXT)
        self.assertEqual(new["scope"], self.old["scope"])
        self.assertEqual(new["applies"], self.old["applies"])
        for field in ("use", "check", "until", "mode"):
            self.assertEqual(new[field], self.old[field], field)
        self.assertEqual(new["replaced"], [self.old["text"]])

    def test_record_says_what_it_kept(self):
        _, said = self.replaced()
        kept = [line for line in said.splitlines() if line.startswith("Kept from %s" % self.old["id"])]
        self.assertEqual(len(kept), 1, said)
        for piece in ("src/api/**", "release, deploy", "npm run build", "npm run test:unit", "absent:legacy.txt",
                      "tag:v2"):
            self.assertIn(piece, kept[0])
        _, said = self.replaced("--paths", "src/web/**", "--words", "x", "--runs", "npm test", "--use", "npm t",
                                "--check", "path:src", "--until", "tag:v3", rule="Another wording")
        self.assertNotIn("Kept from", said)

    def test_a_field_that_is_given_wins_and_the_others_stay(self):
        cases = (
            ("--paths", "src/web/**", lambda r: r["scope"]["paths"], ["src/web/**"]),
            ("--words", "hotfix", lambda r: r["scope"]["words"], ["hotfix"]),
            ("--runs", "npm run lint", lambda r: r["scope"]["runs"], [["npm", "run", "lint"]]),
            ("--use", "npm test", lambda r: r["use"], "npm test"),
            ("--until", "date:2031-01-01", lambda r: r["until"], [{"date": "2031-01-01"}]),
        )
        others = {"paths": lambda r: r["scope"]["paths"], "words": lambda r: r["scope"]["words"],
                  "runs": lambda r: r["scope"]["runs"], "use": lambda r: r["use"], "until": lambda r: r["until"]}
        for number, (option, value, read, expected) in enumerate(cases):
            with self.subTest(option):
                before = self.rules()[0]
                new, _ = self.replaced(option, value, rule="%s, wording %d" % (NEW_TEXT, number))
                self.assertEqual(read(new), expected)
                for name, other in others.items():
                    if name != option.lstrip("-"):
                        self.assertEqual(other(new), other(before), name)

    def test_new_paths_drop_the_check_that_came_from_the_old_paths(self):
        new, _ = self.replaced("--paths", "src/web/**")
        self.assertEqual(new["check"], [{"absent": "legacy.txt"}, {"path": "src/web"}])

    def test_a_stale_rule_given_its_new_folder_is_live_again(self):
        (self.root / "src" / "api").rename(self.root / "src" / "server")
        self.assertEqual(state.of(self.old, self.root)[0], state.STALE)
        kept, _ = self.replaced(rule="Same rule, other words")
        self.assertEqual(state.of(kept, self.root)[0], state.STALE)    # nothing about its place was said
        new, _ = self.replaced("--paths", "src/server/**")
        self.assertEqual(new["check"], [{"absent": "legacy.txt"}, {"path": "src/server"}])
        self.assertEqual(state.of(new, self.root)[0], state.LIVE)

    def test_a_check_that_is_given_replaces_the_old_ones(self):
        new, _ = self.replaced("--check", "path:src/web")
        self.assertEqual(new["check"], [{"path": "src/web"}, {"path": "src/api"}])   # the second from the kept paths
        self.assertEqual(new["until"], self.old["until"])

    def test_an_empty_value_clears_a_field(self):
        new, said = self.replaced("--paths", "", "--words", "", "--runs", "", "--use", "", "--check", "",
                                  "--until", "")
        self.assertEqual(new["scope"], {"commands": [], "paths": [], "words": [], "runs": []})
        self.assertEqual((new["use"], new["check"], new["until"]), ("", [], []))
        self.assertEqual(new["applies"], "everywhere in this project")
        self.assertNotIn("Kept from", said)

    def test_an_empty_check_is_still_refused_on_a_new_rule(self):
        done = self.record("--new", "--separate", "--check", "", rule="Commit messages are in English")
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(len(self.rules()), 1)

    def test_a_blocked_command_is_not_kept(self):
        # `--not` is not among the kept fields: whether a block goes on is said anew each time.
        done = self.record("--new", "--separate", "--not", "npm run lint:fix", "--use", "npm run lint",
                           rule="Never run the lint fixer")
        self.assertEqual(done.returncode, 0, done.stderr)
        block = [r for r in self.rules() if r["mode"] == "block"][0]
        done = self.record("--replaces", block["id"], rule="Leave lint fixes to the person")
        self.assertEqual(done.returncode, 0, done.stderr)
        new = [r for r in self.rules() if r["text"] == "Leave lint fixes to the person"][0]
        self.assertEqual((new["mode"], new["scope"]["commands"], new["use"]), ("tell", [], "npm run lint"))

    def test_a_kept_value_goes_through_the_secret_check_again(self):
        value = "zanzibar" + "77xq"
        done = self.record("--new", "--separate", "--use", "deploy-tool " + value, rule="Deploy with the deploy tool")
        self.assertEqual(done.returncode, 0, done.stderr)
        old = [r for r in self.rules() if r["text"] == "Deploy with the deploy tool"][0]
        (self.root / ".env").write_text("SERVICE_NAME=%s\n" % value)
        done = self.record("--replaces", old["id"], rule="Deploy only with the deploy tool")
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn(value, done.stdout + done.stderr)
        self.assertNotIn("Deploy only with the deploy tool", self.everything_written())

    def test_a_field_of_the_wrong_shape_in_the_old_file_is_not_kept(self):
        # A rule file changed by hand, or written by another version: only what has its shape is taken over.
        import json
        path = self.root / ".still-true" / "rules" / (self.old["id"] + ".json")
        odd = dict(self.old, use=["not", "text"], until="tag:v2", check=[{"path": "src/api"}, "absent:x", {"a": 1, "b": 2}],
                   scope={"commands": [], "paths": "src/api/**", "words": ["release", 7], "runs": [["npm", "test"], "x"]})
        path.write_text(json.dumps(odd))
        new, said = self.replaced()
        self.assertEqual(new["scope"], {"commands": [], "paths": [], "words": [], "runs": []})
        self.assertEqual((new["use"], new["check"], new["until"]), ("", [], []))
        self.assertNotIn("Kept from", said)

    def test_failure_rules_keep_their_runs(self):
        done = self.record("--new", "--separate", "--source", "failure", "--runs", "npm run e2e",
                           rule="The e2e run needs the dev server")
        self.assertEqual(done.returncode, 0, done.stderr)
        old = [r for r in self.rules() if r["text"] == "The e2e run needs the dev server"][0]
        done = self.record("--replaces", old["id"], "--source", "failure", rule="Start the dev server before e2e")
        self.assertEqual(done.returncode, 0, done.stderr)
        new = [r for r in self.rules() if r["text"] == "Start the dev server before e2e"][0]
        self.assertEqual(new["scope"]["runs"], [["npm", "run", "e2e"]])


if __name__ == "__main__":
    unittest.main()
