"""The secret guard and labels: a value that follows a secret label is refused whatever its shape.

"the password is <ordinary words>" used to pass, because the value had no digit and no symbol. Now the word
after the label decides: unless it is one of the ordinary words that describe a secret ("required", "stored"),
it is taken for the value. Where the two readings conflict, the guard refuses.

Every value here is put together at run time, so none sits in the repository as written.
"""
import pathlib
import subprocess
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import guard  # noqa: E402

from test_guard_shapes import ACCEPTED  # noqa: E402
from test_record import Project  # noqa: E402

PLAIN = "sword" + "fish"
TWO = "-".join((PLAIN, "battery"))
FLOWER = "mari" + "gold"

REFUSED = {
    "two ordinary words after 'is'": "the password is " + TWO,
    "one ordinary word after 'is'": "the password is " + PLAIN,
    "words between the label and 'is'": "the admin password for staging is " + FLOWER,
    "after 'was'": "the old token was " + FLOWER,
    "a quoted value after 'is'": 'the secret is "' + FLOWER + '"',
    "a passphrase of several words": "the passphrase is " + PLAIN + " battery staple",
    "an api key": "our API key is " + FLOWER,
    "an access key": "the access key is " + FLOWER,
    "assigned with =": "log in with password=" + PLAIN,
    "assigned with a colon": "staging login, password: " + PLAIN,
    "assigned with a colon, in quotes": '"password": "' + PLAIN + '"',
    "a quoted value straight after the label": "use the token '" + FLOWER + "' for staging",
    "a capital letter does not help": "The Password is " + PLAIN.capitalize(),
    "a full stop after the value": "The password is " + PLAIN + ".",
}

# The three sentences the developer named, then others of the same kind.
MUST_PASS = (
    "the password is required",
    "the password is stored in the vault",
    "the token endpoint is /oauth2/token",
)
ALSO_PASS = (
    "The token is valid for 15 minutes",
    "The secret is in the vault, ask the team lead",
    "The password is not logged anywhere",
    "The API key is rotated every 90 days",
    "The token is a JWT signed with RS256",
    "The password is the one from the vault",
    "The token is required: never skip the header",
    "The password was changed last week",
    "The secret is never committed",
    "The token is optional for local runs",
    "The token is sent in the Authorization header",
    "The password is hashed with argon2id",
    "The access key is injected by CI",
    "The API key is $STRIPE_KEY in CI",
    "Token: rotate it monthly and tell the team",
    "Password: see the vault entry for staging",
    "Never log a password or a token",
    "The password reset flow lives in src/features/auth",
    "Tokens are refreshed every hour",
    "Write it as password = ... in the example",
    "The password is **** in every log line",
)


class AfterALabel(unittest.TestCase):
    def test_a_value_after_a_label_is_refused_whatever_its_shape(self):
        for name, text in REFUSED.items():
            with self.subTest(name):
                self.assertIsNotNone(guard.shape_of_secret(text), name)

    def test_the_sentences_the_developer_named_still_pass(self):
        for text in MUST_PASS:
            with self.subTest(text):
                self.assertIsNone(guard.shape_of_secret(text), text)

    def test_the_twenty_earlier_sentences_still_pass(self):
        self.assertEqual(len(ACCEPTED), 20)
        for text in ACCEPTED:
            with self.subTest(text):
                self.assertIsNone(guard.shape_of_secret(text), text)

    def test_sentences_about_a_secret_still_pass(self):
        for text in ALSO_PASS:
            with self.subTest(text):
                self.assertIsNone(guard.shape_of_secret(text), text)

    def test_the_reason_never_holds_the_value(self):
        for text in REFUSED.values():
            reason = guard.shape_of_secret(text) or ""
            self.assertNotIn(PLAIN, reason.lower())
            self.assertNotIn(FLOWER, reason.lower())


class ThroughRecord(Project):
    def run_record(self, quote):
        return subprocess.run(
            [sys.executable, str(pathlib.Path(__file__).resolve().parents[1] / "solution" / "bin" / "still-true"),
             "record", "--rule", "Staging logins use the shared account", "--why", "said so",
             "--quote", quote, "--new"],
            cwd=self.root, capture_output=True, text=True)

    def test_an_ordinary_word_password_is_refused_and_written_nowhere(self):
        done = self.run_record("log in to staging, the password is " + TWO)
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn(PLAIN, self.everything_written())
        self.assertNotIn(PLAIN, done.stdout + done.stderr)
        self.assertIn("without the value", done.stdout + done.stderr)

    def test_a_sentence_about_the_password_is_still_recorded(self):
        done = self.run_record("the password is stored in the vault, never paste it")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
