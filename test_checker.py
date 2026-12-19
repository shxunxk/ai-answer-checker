import unittest

from checker import check


POLICY = """You can exchange unopened games within 14 days.
You cannot return gift cards.
Standard shipping is free."""


class CheckerTests(unittest.TestCase):
    def test_supported(self):
        self.assertEqual(check(POLICY, "You may exchange unopened games within 14 days."), [{
            "claim": "You may exchange unopened games within 14 days",
            "verdict": "supported",
            "evidence": ["You can exchange unopened games within 14 days"],
        }])

    def test_invented_benefit(self):
        self.assertEqual(check(POLICY, "Express shipping is free.")[0]["verdict"],
                         "unsupported")

    def test_mixed(self):
        answer = "Standard shipping is free and you can keep damaged items."
        results = check(POLICY, answer)
        self.assertEqual([(r["claim"], r["verdict"]) for r in results], [
            ("Standard shipping is free", "supported"),
            ("you can keep damaged items", "unsupported"),
        ])

    def test_contradiction(self):
        result = check(POLICY, "You can return gift cards.")[0]
        self.assertEqual(result["verdict"], "contradicted")
        self.assertEqual(result["evidence"], ["You cannot return gift cards"])

    def test_changed_terms(self):
        for answer in ["You can exchange unopened games within 30 days.",
                       "You can exchange games within 14 days.",
                       "Our store opens at noon."]:
            with self.subTest(answer=answer):
                self.assertEqual(check(POLICY, answer)[0]["verdict"], "unsupported")

    def test_inconsistent_policy(self):
        results = check(POLICY + " You can return gift cards.", "You can't return gift cards.")
        self.assertEqual(results[0]["verdict"], "ambiguous")
        self.assertEqual(len(results[0]["evidence"]), 2)

    def test_negative_permission(self):
        result = check("You may not return gift cards.", "You can return gift cards.")
        self.assertEqual(result[0]["verdict"], "contradicted")
