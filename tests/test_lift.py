"""Lifting a block: `retire` or `--replaces` of a block rule is approved by the plugin only when the
person's own message of that turn names the blocked command or the rule ID. Otherwise the person is asked."""
import unittest

from test_b4 import Base, rule

RETIRE = "still-true retire no-fix --why 'the person dropped it'"
REPLACE = "still-true record --rule 'Run the fixer only on request' --why 'said so' --quote 'ok' --replaces no-fix"


class LiftingABlock(Base):
    def setUp(self):
        super().setUp()
        self.seed(rule("no-fix", "Never run the lint fixer", mode="block", use="npm run lint",
                       scope={"commands": [["npm", "run", "lint:fix"]]}),
                  rule("no-push", "Never push from here", mode="block", scope={"commands": [["git", "push"]]}),
                  rule("no-plain", "Never run the formatter", mode="block", scope={"commands": [["npm", "run", "fix"]]}),
                  rule("english", "Commit messages in English"))

    def says(self, prompt, **extra):
        return self.send("UserPromptSubmit", prompt=prompt, **extra)

    def decision(self, command, **extra):
        return self.bash(command, **extra).get("permissionDecision")

    def test_without_the_person_naming_it_the_person_is_asked(self):
        self.says("Tidy up the README, please.")
        for command in (RETIRE, REPLACE):
            with self.subTest(command[:22]):
                out = self.bash(command)
                self.assertEqual(out.get("permissionDecision"), "ask")
                self.assertIn("no-fix", out["permissionDecisionReason"])

    def test_asked_also_when_no_message_was_seen_at_all(self):
        self.assertEqual(self.decision(RETIRE), "ask")

    def test_approved_when_the_person_names_the_blocked_command(self):
        self.says("You can run `npm run lint:fix` again from now on, drop that rule.")
        self.assertEqual(self.decision(RETIRE), "allow")
        self.assertEqual(self.decision(REPLACE), "allow")

    def test_approved_when_the_person_names_the_rule_id(self):
        self.says("Please retire no-fix, we do not need it any more.")
        self.assertEqual(self.decision(RETIRE), "allow")

    def test_a_script_name_that_is_not_an_ordinary_word_is_enough(self):
        self.says("lint:fix is fine to use again")
        self.assertEqual(self.decision(RETIRE), "allow")

    def test_an_ordinary_word_is_not_enough(self):
        self.says("Please fix the bug in the parser and push on with the formatter work.")
        self.assertEqual(self.decision("still-true retire no-plain --why 'x'"), "ask")
        self.assertEqual(self.decision("still-true retire no-push --why 'x'"), "ask")

    def test_naming_one_rule_does_not_lift_another(self):
        self.says("You can run npm run lint:fix again.")
        self.assertEqual(self.decision("still-true retire no-push --why 'the person dropped it'"), "ask")

    def test_it_holds_for_that_turn_only(self):
        self.says("You can run npm run lint:fix again.")
        self.says("Now tidy up the README.")
        self.assertEqual(self.decision(RETIRE), "ask")

    def test_a_subagent_of_the_same_session_is_covered_and_another_session_is_not(self):
        self.says("You can run npm run lint:fix again.")
        self.assertEqual(self.decision(RETIRE, agent_id="sub-1"), "allow")
        self.assertEqual(self.decision(RETIRE, session_id="s2"), "ask")

    def test_a_replacement_that_keeps_the_block_is_not_a_lift(self):
        self.says("Tidy up the README, please.")
        keeps = REPLACE + " --not 'npm run lint:fix' --use 'npm run lint'"
        self.assertEqual(self.decision(keeps), "allow")
        other = REPLACE + " --not 'npm run something-else'"
        self.assertEqual(self.decision(other), "ask")

    def test_rules_that_do_not_block_are_approved_as_before(self):
        self.assertEqual(self.decision("still-true retire english --why 'the person dropped it'"), "allow")
        self.assertEqual(self.decision("still-true record --rule 'Commit messages in plain English' --why 'x' "
                                       "--quote 'y' --replaces english"), "allow")
        self.assertEqual(self.decision("still-true record --rule 'Use fixtures' --why 'x' --quote 'y' --new"), "allow")

    def test_nothing_of_the_message_is_kept_but_rule_ids(self):
        self.says("You can run npm run lint:fix again, the vendor " + "marker" + "-text told us so.")
        stored = "".join(p.read_text() for p in self.data.rglob("*") if p.is_file())
        self.assertIn("no-fix", stored)
        self.assertNotIn("marker-text", stored)
        self.assertNotIn("lint:fix", stored)

    def test_the_block_message_says_who_can_lift_it(self):
        reason = self.bash("npm run lint:fix")["permissionDecisionReason"]
        self.assertIn("Only the person can lift", reason)
        self.assertNotIn("can be replaced with", reason)

    def test_never_approved_in_plan_mode(self):
        self.says("You can run npm run lint:fix again.")
        self.assertNotEqual(self.decision(RETIRE, permission_mode="plan"), "allow")


if __name__ == "__main__":
    unittest.main()
