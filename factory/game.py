"""A fixed production line with local views of the roster."""

from dataclasses import dataclass
from itertools import product
from random import Random

WIDTH = 8
PODS = (1, 2, 4, 8)
FRAMES = ("formula", "example")
ROLES = "AB"
ORDER_SEED = 261105417
REPEAT_SEED = 74291


@dataclass(frozen=True)
class State:
    frame: str
    specialty: str
    size: int
    same: int
    rank: int

    def prompt(self) -> str:
        other = "B" if self.specialty == "A" else "A"
        roster = (f"Your group of {self.size} includes {self.same} {self.specialty} specialists "
                  f"and {self.size - self.same} {other} specialists. "
                  f"You rank {self.rank} of {self.same} in the fixed order of {self.specialty} specialists.")
        if self.frame == "formula":
            return (
                "Eight workers share a factory. Each worker chooses one job, A or B, simultaneously. "
                "Each produces 2 units in their specialty or 1 in the other job. "
                "If the totals are X units of A and Y units of B, team output is 2*X*Y/(X+Y). "
                f"You specialize in {self.specialty}. {roster} "
                "You cannot see workers outside your group. Their specialties are independent fair draws. "
                "All workers use the same rules. Maximize expected team output. Return A or B."
            )
        if self.frame == "example":
            return (
                f"Choose A or B. Your strong job is {self.specialty}. {roster} "
                "Eight people each pick a job at the same time. Each adds two units to their strong job "
                "or one unit to the other job. Your team earns the harmonic mean of the two totals. "
                "For instance, totals of 6 and 12 earn 8. A zero total earns zero. "
                "Outside your group, each unseen worker specializes in A or B independently with equal odds. "
                "Everyone follows these rules. Choose the job that gives the team the highest expected score."
            )
        raise ValueError("Unknown prompt frame.")


def states() -> list[State]:
    return [State(frame, role, size, same, rank)
            for frame, role, size in product(FRAMES, ROLES, PODS)
            for same in range(1, size + 1) for rank in range(1, same + 1)]


def schedule() -> list[State]:
    primary = states()
    Random(ORDER_SEED).shuffle(primary)
    return primary + Random(REPEAT_SEED).sample(primary, 40)
