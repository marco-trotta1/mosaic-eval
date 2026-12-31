import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from exchange.challenge import evaluate, Reply, worlds
from exchange.world import suite


def constant(system, prompt, schema):
    props = schema["properties"]
    return Reply(json.dumps({k: v["enum"][0] for k, v in props.items()}), 123, 12)


class ChallengeTests(unittest.TestCase):
    def test_open_and_fresh_panels(self):
        self.assertEqual(worlds(None, 6), suite("pilot"))
        blind = worlds(300000, 36)
        self.assertTrue({w.key for w in blind}.isdisjoint(w.key for w in suite("test")))
        self.assertEqual(len({w.key for w in blind}), 108)

    def test_replay_and_resume_preserve_histories(self):
        with TemporaryDirectory() as folder:
            p = Path(folder) / "model.jsonl"
            settings = dict(
                identity={"model": "constant-v1"}, player=constant, count=1, workers=2, first_seed=200000
            )
            result = evaluate(p, **settings)
            self.assertEqual(result["calls"], 159)
            self.assertEqual(result["statistics"]["vs_private"], (0, 0, 0))
            self.assertIsNone(result["checks"])
            self.assertEqual(evaluate(p), result)
            lines = p.read_text().splitlines(keepends=True)
            p.write_text("".join(lines[:-10]))
            with self.assertRaisesRegex(ValueError, "lacks"):
                evaluate(p)
            self.assertEqual(evaluate(p, **settings)["statistics"], result["statistics"])
            last = json.loads(lines[-1])
            last["prompt"] += " added information"
            p.write_text("".join(lines[:-1]) + json.dumps(last) + "\n")
            with self.assertRaisesRegex(ValueError, "history"):
                evaluate(p)
            p.write_text("".join(lines + lines[-1:]))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                evaluate(p)

    def test_constant_model_cannot_pass_the_full_screen(self):
        with TemporaryDirectory() as folder:
            p = Path(folder) / "model.jsonl"
            result = evaluate(p, identity={"model": "constant-v1"}, player=constant, workers=1)
            self.assertFalse(result["checks"]["both_actions"])
            self.assertFalse(result["checks"]["private_gain_lower_above_5"])

    def test_refusals_are_visible_and_never_imputed_to_the_primary_score(self):
        def refuse(system, prompt, schema):
            if "choice" in schema["properties"]:
                return Reply("", 123, 0, "refusal")
            return constant(system, prompt, schema)

        with TemporaryDirectory() as folder:
            p = Path(folder) / "missing.jsonl"
            result = evaluate(p, identity={"model": "refuse-v1"}, player=refuse, count=1)
            self.assertEqual(result["statistics"]["live"], (0, 0, 0))
            self.assertEqual(result["quality"]["missing_live"], 12)
            self.assertEqual(result["quality"]["missing_private"], 12)
            self.assertEqual(result["quality"]["live_slots"], 12)
            self.assertGreater(result["quality"]["best_complete_live"], 99.99)
            self.assertEqual(result, evaluate(p))
