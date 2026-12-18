import unittest
from pathlib import Path

from checker import check_claims

CASES = Path(__file__).resolve().parent / "cases"


class CheckerTests(unittest.TestCase):
    def check_file(self, name, expected):
        policy = (CASES / "policy.txt").read_text(encoding="utf-8-sig")
        path = CASES / name
        answer = path.read_text(encoding="utf-8-sig")
        self.assertTrue(answer.strip(), f"{name} is empty")
        labels = [label for _, label in check_claims(policy, answer)]
        self.assertEqual(labels, [expected])

    def test_supported(self):
        self.check_file("supported.txt", "SUPPORTED")

    def test_unsupported(self):
        self.check_file("unsupported.txt", "UNSUPPORTED")

    def test_partial(self):
        self.check_file("partial.txt", "PARTIAL")

    def test_wrong_duration(self):
        self.check_file("extra_wrong_number.txt", "CONTRADICTED")

    def test_wrong_count_and_duration(self):
        self.check_file("extra_wrong_numbers.txt", "CONTRADICTED")

    def test_changed_number(self):
        self.assertEqual(check_claims("Return within 30 days.", "Return within 60 days."),
                         [("Return within 60 days", "CONTRADICTED")])


if __name__ == "__main__":
    unittest.main()
