"""The secret guard, both ways: values with no vendor prefix are refused, ordinary sentences are not.

Every secret-shaped value here is put together at run time, so none sits in the repository as written.
"""
import pathlib
import subprocess
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import guard  # noqa: E402

from test_b4 import Base  # noqa: E402
from test_record import Project  # noqa: E402

UUID = "-".join(("3f2b8c1e", "9d4a", "4b7c", "8e1f", "2a6d5c9b0e7f"))
LOWER_TOKEN = "zk81mmq02lapx77vbn3d" + "q7x9k2m4p8w3z5v1n6b0"
SHORT_TOKEN = "q7x9k2m4p8w3" + "z5v1n6b0c8d2"
UPPER_TOKEN = "K7Q2M9X4P8W3Z5V1" + "N6B0C8D2R4T6Y8U1"
BASE32 = "JBSWY3DPEHPK3PXP"
BASIC = "YWRtaW46aHVu" + "dGVyMg=="
PASSPHRASE = "-".join(("correct", "horse", "battery"))
HOOK_URL = "https://hooks.slack.com/" + "services/T00000000/B00000000/" + "abcdEFGHijklMNOPqrstUVWX"

REFUSED = {
    "a UUID key": "always deploy staging with the key " + UUID,
    "a long lower-case token": "Send the header X-Api-Key " + LOWER_TOKEN + " on every call",
    "a 24-character token": "use " + SHORT_TOKEN + " for the sandbox",
    "an upper-case token": "The licence code is " + UPPER_TOKEN,
    "a base32 seed": "2FA seed for the test user: " + BASE32,
    "a Basic header": "Call it with Authorization: Basic " + BASIC,
    "a passphrase after a label": "the password is " + PASSPHRASE,
    "a symbol password after a label": "the admin password is " + "Winter" + "!" + "Storm#",
    "a label then a bare value": "use token " + "abcd1234" + "efgh9 for staging",
    "a key in a query string": "curl https://api.example.com/v1/items?key=" + "a8f3k2m9" + "x7q1 works",
    "a webhook address": "post failures to " + HOOK_URL,
    "the classic": "the password for staging is " + "hunter" + "2",
    "an env-style assignment": "set API_" + "TOKEN=" + "plainwordsonly",
}

ACCEPTED = (
    "Password hashing is argon2id, never bcrypt",
    "The token endpoint is /oauth2/token and must not change",
    "Token lifetime is 15min; refresh tokens last 30 days",
    "Tests need TOKEN_TTL=604800 to pass",
    "Run e2e with PWDEBUG=console npx playwright test",
    "Always install with npm_config_legacy_peer_deps=true",
    "docker run -u 1000:1000 app npm test",
    "Set KEYCLOAK_URL=http://localhost:8080 for local auth",
    "The password field is maxlength=64 in the form",
    "The API key is read-only and the token is short-lived",
    "The password is case-sensitive",
    "Never commit secrets or .env files",
    "Use tox env py39-django42-postgres15-redis7 for the matrix",
    "Target x86_64-unknown-linux-gnu and aarch64-apple-darwin only",
    "Set PLAYWRIGHT_BROWSERS_PATH=0 in CI",
    "Collation is utf8mb4_unicode_520_ci everywhere",
    "Basic authentication is off; use the session cookie",
    "Name branches like feature-2026-12-05-short-description",
    "JWTs are signed with RS256 and the secret is stored in the vault",
    "Until we tag v2.0.0, do not edit anything under docs/adr/",
)


class Shapes(unittest.TestCase):
    def test_values_without_a_vendor_prefix_are_refused(self):
        for name, text in REFUSED.items():
            with self.subTest(name):
                self.assertIsNotNone(guard.shape_of_secret(text), name)

    def test_ordinary_sentences_are_not_refused(self):
        for text in ACCEPTED:
            with self.subTest(text):
                self.assertIsNone(guard.shape_of_secret(text), text)


class FromFilesAndTheEnvironment(Project):
    def env(self, name, text):
        (self.root / name).parent.mkdir(parents=True, exist_ok=True)
        (self.root / name).write_text(text)

    def test_other_env_file_names_are_read(self):
        value = "plain" + "wordsvalue"
        for name in ("secrets.env", "config/local.env", ".flaskenv"):
            with self.subTest(name):
                self.env(name, "SERVICE_PASSWORD=%s\n" % value)
                self.assertIsNotNone(guard.find_secret(["log in with %s today" % value], self.root))
                (self.root / name).unlink()

    def test_a_number_under_a_secret_name_is_refused(self):
        self.env(".env", "DOOR_PIN_SECRET=48151623\n")
        self.assertIsNotNone(guard.find_secret(["the door code is 48151623 for now"], self.root))

    def test_a_value_counts_only_as_a_whole_word(self):
        self.env(".env", "SECRET_KEY=secret\nSERVICE_PASSWORD=orchard\n")
        self.assertIsNone(guard.find_secret(["Never commit secrets or .env files"], self.root))
        self.assertIsNone(guard.find_secret(["Keep the orchards module small"], self.root))
        self.assertIsNotNone(guard.find_secret(["the db password here is orchard, as before"], self.root))

    def test_the_project_path_is_not_a_secret(self):
        done = self.record("--new", "--paths", str(self.root / "docs" / "adr" / "001.md"),
                           rule="Keep ADR 001 as it is", why="it is with a reviewer")
        self.assertEqual(done.returncode, 0, done.stderr)


class Refusal(Project):
    def test_a_refused_value_is_written_nowhere_and_the_message_says_how_to_go_on(self):
        done = subprocess.run(
            [sys.executable, str(pathlib.Path(__file__).resolve().parents[1] / "solution" / "bin" / "still-true"),
             "record", "--rule", "Deploys to staging use the team key", "--why", "said so", "--quote",
             "always deploy staging with the key " + UUID, "--new"],
            cwd=self.root, capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn(UUID, self.everything_written())
        self.assertNotIn(UUID, done.stdout + done.stderr)
        self.assertIn("without the value", done.stdout + done.stderr)
        self.assertNotIn("Do not retry", done.stdout + done.stderr)


class FailureMarker(Base):
    def test_an_argument_can_never_become_the_stored_name(self):
        self.send("SessionStart", source="startup")
        for command in ("npx --token " + LOWER_TOKEN[:20] + " deploy", "uv run --with " + SHORT_TOKEN + " tool",
                        "npx " + SHORT_TOKEN, "env KEY=" + SHORT_TOKEN + " " + SHORT_TOKEN[:12]):
            self.send("PostToolUseFailure", tool_name="Bash", tool_input={"command": command}, error="Exit code 1")
        stored = "".join(p.read_text() for p in self.data.rglob("*") if p.is_file())
        for piece in (LOWER_TOKEN[:20], SHORT_TOKEN, SHORT_TOKEN[:12]):
            self.assertNotIn(piece, stored)

    def test_a_wrapped_command_still_learns(self):
        self.send("SessionStart", source="startup")
        self.send("PostToolUseFailure", tool_name="Bash", tool_input={"command": "uv run pytest -q"},
                  error="Exit code 1")
        out = self.send("PostToolUse", tool_name="Bash", tool_input={"command": "uv run pytest -q"},
                        tool_response={})
        self.assertIn("--source failure", out.get("additionalContext", ""))


if __name__ == "__main__":
    unittest.main()
