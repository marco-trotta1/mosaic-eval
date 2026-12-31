import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from exchange.run import study
from exchange.trace import accepted
from exchange.world import suite


class ReplayTests(unittest.TestCase):
    def test_first_six_shared_worlds_per_task(self):
        self.assertEqual(suite("pilot"), suite("test")[:18])
        self.assertEqual(len({w.key for w in suite("pilot")}), 18)

    def test_frozen_replay_rejects_corruption(self):
        def client(q):
            data = {k: a["enum"][0] for k, a in q.contract["properties"].items()}
            return dict(
                model="llama3.2:3b",
                raw=json.dumps(data),
                stop="stop",
                at="2026-12-31T10:00:00Z",
                ms=100,
                input=130,
                output=12,
                reasoning=0,
                usd="0",
            )

        with TemporaryDirectory() as temp:
            path = Path(temp) / "dev.jsonl"
            kwargs = dict(name="llama", split="dev")
            expected, rows = study(path, ask=client, workers=2, **kwargs)
            self.assertEqual(len(rows), 318)
            self.assertEqual(study(path, **kwargs)[0], expected)
            text = path.read_text()
            lines = text.splitlines(keepends=True)
            last = json.loads(lines[-1])
            for broken in [
                text + lines[-1],
                text + json.dumps({**last, "key": "extraneous"}),
                "".join(lines[:-1]),
                text.replace("Initial reports:", "different reports:", 1),
                text.replace(json.dumps('{"a": 1, "b": 1}'), json.dumps('{"a": 8, "b": 1}'), 1),
                text.replace('"reasoning": 0', '"reasoning": -10', 1),
                text.replace('"num_predict": 64', '"num_predict": 65', 1),
            ]:
                self.assertNotEqual(text, broken)
                path.write_text(broken)
                with self.assertRaises(ValueError):
                    study(path, **kwargs)

    def test_post_generation_sensitivity_applies_to_final_answers_only(self):
        row = dict(key="grid-63000/4/act/live/1", raw='{"choice":"B"}', reasoning=257, stop="stop")
        self.assertEqual(accepted(row), "?")
        self.assertEqual(accepted(row, enforce=False), "B")
        self.assertEqual(accepted({**row, "stop": "length"}, enforce=False), "?")
