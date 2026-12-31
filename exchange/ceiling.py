"""An upper bound when the unaffected workers cannot learn about the revision."""

from functools import cache
from itertools import product

from .analysis import earned
from .world import best


@cache
def bounds(w):
    prior = w.before()
    old = earned(prior, best(prior, size=4))
    new = earned(w, best(w, size=4))
    i = w.changed

    def search(alphabet):
        possible = []
        for letters in product(alphabet, repeat=3):
            peers = "".join(letters)
            choices = [peers[:i] + action + peers[i:] for action in alphabet]
            a = max(choices, key=lambda p: earned(prior, p))
            b = max(choices, key=lambda p: earned(w, p))
            x, y = earned(prior, a), earned(w, b)
            possible.append((x * new + y * old, a, b, x, y))
        numerator, a, b, _, _ = max(possible)
        return dict(
            ceiling=50 * numerator / (old * new),
            before=a,
            after=b,
            prior_max=100 * max(r[3] for r in possible) / old,
            current_max=100 * max(r[4] for r in possible) / new,
        )

    return dict(binary=search("AB")["ceiling"], **search("AB?"))
