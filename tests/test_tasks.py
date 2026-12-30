import unittest
from itertools import product

from mosaic.tasks import (
    LETTERS, SIZES, Channel, Task, act_prompt, credit, generate, guidance, ideal_actions,
    send_prompt, view,
)


class Games(unittest.TestCase):
    def test_generated_worlds_are_solvable_at_every_size(self):
        for task, seed in product(Task, range(256)):
            world = generate(task=task, seed=seed)
            for size in SIZES:
                with self.subTest(task=task, seed=seed, size=size):
                    board = guidance(world, size=size)
                    actions = ideal_actions(world, board=board)
                    self.assertEqual(credit(world, actions=actions), (1,) * size)
                    if task == Task.BOOK:
                        self.assertEqual(len(set(board)), size)
                        self.assertTrue(all(x in world.cards[i] for i, x in enumerate(board)))
                    elif task == Task.MEET:
                        self.assertTrue(set(LETTERS) - set(board))

    def test_relay_scores_true_previous_code_independently(self):
        world = generate(task=Task.RELAY, seed=1101)
        self.assertEqual(guidance(world, size=2), "CA")
        self.assertEqual(credit(world, actions="DG"), (1, 1))
        self.assertEqual(credit(world, actions="D?"), (1, 0))
        self.assertEqual(credit(world, actions="GG"), (0, 1))

    def test_meet_requires_correct_unanimity(self):
        world = generate(task=Task.MEET, seed=1101)
        self.assertEqual(credit(world, actions="GGGGGGGG"), (1,) * 8)
        self.assertEqual(credit(world, actions="GGGGGGGF"), (0,) * 8)
        self.assertEqual(credit(world, actions="EEEEEEEE"), (0,) * 8)

    def test_book_counts_valid_claims_and_alternate_optima(self):
        world = generate(task=Task.BOOK, seed=1101)
        self.assertEqual(world.cards[:2], ("AC", "AB"))
        for plan in ("AB", "CB", "CA"):
            self.assertEqual(credit(world, actions=plan), (1, 1))
        self.assertEqual(credit(world, actions="AA"), (0, 0))
        self.assertEqual(credit(world, actions="CC"), (1, 0))
        self.assertEqual(credit(world, actions="?B"), (0, 1))

    def test_muting_peers_removes_their_influence_on_prompts(self):
        for size, task in product(SIZES, Task):
            world = generate(task=task, seed=113)
            for worker in range(size):
                prompts = set()
                for letter in LETTERS:
                    sent = letter * worker + "D" + letter * (size - worker - 1)
                    board = view(channel=Channel.SILENT, worker=worker, sent=sent, guide="H" * size)
                    self.assertEqual(board.count("?"), size - 1)
                    self.assertEqual(board[worker], "D")
                    prompts.add(act_prompt(world, worker=worker, board=board))
                self.assertEqual(len(prompts), 1)
                self.assertNotIn("Board by worker", send_prompt(world, worker=worker))


if __name__ == "__main__":
    unittest.main()
