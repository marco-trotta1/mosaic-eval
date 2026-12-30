import json
import tempfile
import unittest
from pathlib import Path

from mosaic.audit import independent, replay
from mosaic.run import FORMAT, OPTIONS, collect, source_id
from mosaic.tasks import Channel, Task, generate


class Audit(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = Path(folder.name) / "test.jsonl"
        self.rows = [dict(model="fixture", source=source_id(), options=OPTIONS, format=FORMAT, seeds=[7])]
        seen = set()

        def ask(prompt):
            if prompt not in seen:
                self.rows.append(dict(prompt=prompt, answer="B", raw='"B"', input_tokens=100,
                                      output_tokens=4, ms=1, server_ns=1000000))
            seen.add(prompt)
            return "B"

        list(collect(seeds=[7], ask=ask))

    def read(self):
        self.log.write_text("".join(json.dumps(r) + "\n" for r in self.rows))
        return replay(self.log)[2]

    def test_constant_policy_has_zero_peer_effect(self):
        trials = self.read()
        self.assertEqual(len(trials), 36)
        live = [r.earned for r in trials if r.channel == Channel.LIVE]
        silent = [r.earned for r in trials if r.channel == Channel.SILENT]
        self.assertEqual(live, silent)

    def test_missing_calls_fail_closed(self):
        self.rows.pop()
        with self.assertRaisesRegex(ValueError, "lacks the prompt"):
            self.read()

    def test_replay_rejects_an_edited_choice(self):
        self.rows[2]["answer"] = "C"
        with self.assertRaisesRegex(ValueError, "inconsistent answer"):
            self.read()

    def test_independent_rule_solves_singletons(self):
        for task in Task:
            for seed in range(32):
                self.assertEqual(independent(generate(task=task, seed=seed), size=1).units, 1)


if __name__ == "__main__":
    unittest.main()
