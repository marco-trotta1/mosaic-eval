import unittest

from factory.probe import completion, parse, queries


class Format(unittest.TestCase):
    def test_parser_only_accepts_single_choices(self):
        for role in ("A", "B"):
            self.assertEqual(parse(f" {role}\n"), role)
            self.assertEqual(parse(f'"{role}"'), role)
        for sentence in ("", "A or B", "BA", "A.", "B because", "I choose A", "C"):
            self.assertEqual(parse(sentence), "?")

    def test_extra_instruction_preserves_the_underlying_problem(self):
        original = list(queries(direct=False))
        explicit = list(queries(direct=True))
        self.assertEqual(explicit[:4], original[:4])
        self.assertEqual(len(original), 44)
        for (a, _), (b, _) in zip(original[4:], explicit[4:], strict=True):
            self.assertEqual(b, a + " Reply with only one letter, A or B. Do not explain.")

    def test_followup_has_no_missing_or_duplicate_views(self):
        original = list(queries(direct=True))[4:]
        added = list(completion())
        control = {p for p, forced in added if forced}
        scored = [p for p, forced in original + added if not forced]
        self.assertEqual(len(scored), 200)
        self.assertEqual(len(set(scored)), 200)
        self.assertEqual(control, {p for p, _ in original})
