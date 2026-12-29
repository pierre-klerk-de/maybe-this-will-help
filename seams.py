"""Every number in seams.md, worked out exactly.

The examples are invented. The only outside data are the published failure
shares under "What's been counted so far". Nothing is drawn at random.

    python3 seams.py        (Python 3.8 or newer, nothing to install)
"""

from itertools import combinations
from math import comb, sqrt
from statistics import NormalDist

# --- Two ways to fail ------------------------------------------------------


def crossing(block, leak, needed=0.5):
    """Share of everything that gets across a seam, wanted or not."""
    return needed * (1 - block) + (1 - needed) * leak


# --- When a seam is worth having -------------------------------------------
# A and B differ by d. What was learned about each is off by a typical error s.
# All four functions return the average squared error on one of the two.


def one_shared_value(d, s=1.0):
    return d**2 / 4 + s**2 / 2


def two_values(d, s=1.0, wrong=0.0):
    """Two separate values, reaching for the wrong one with probability `wrong`."""
    return s**2 + wrong * d**2


def borrowing(d, w, s=1.0):
    """Two values, each borrowing a share w from the other."""
    return (w * d) ** 2 + ((1 - w) ** 2 + w**2) * s**2


def best_share(d, s=1.0):
    return s**2 / (d**2 + 2 * s**2)


# --- Plant and trace -------------------------------------------------------


def at_least(k, n, p):
    """Chance of k or more losses among n planted facts, each lost with chance p."""
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


# --- Collapse the seam -----------------------------------------------------


def tasks_per_version(success, margin, alpha=0.05, power=0.80):
    """Tasks needed to rule out a loss bigger than `margin` (usual approximation)."""
    z = NormalDist().inv_cdf(1 - alpha) + NormalDist().inv_cdf(power)
    return z**2 * 2 * success * (1 - success) / margin**2


# --- Map the dependencies --------------------------------------------------
# Three features, each designed, coded and tested. The numbers are facts that
# one subtask needs from the other.

FEATURES = "ABC"
JOBS = ("design", "code", "test")
SUBTASKS = [(feature, job) for feature in FEATURES for job in JOBS]
WITHIN_FEATURE = {("design", "code"): 5, ("code", "test"): 4, ("design", "test"): 3}
BETWEEN_FEATURES = {"design": 1, "code": 1}


def facts_between(x, y):
    (feature_x, job_x), (feature_y, job_y) = x, y
    if feature_x == feature_y:
        return WITHIN_FEATURE.get((job_x, job_y), 0) + WITHIN_FEATURE.get((job_y, job_x), 0)
    return BETWEEN_FEATURES.get(job_x, 0) if job_x == job_y else 0


def facts_crossing(groups):
    """Facts that have to cross from one group to another."""
    home = {task: i for i, group in enumerate(groups) for task in group}
    return sum(facts_between(x, y) for x, y in combinations(SUBTASKS, 2) if home[x] != home[y])


def splits_into_threes(tasks):
    """Every way to divide the tasks into groups of three."""
    if not tasks:
        yield []
        return
    first, rest = tasks[0], tasks[1:]
    for pair in combinations(rest, 2):
        left = [task for task in rest if task not in pair]
        for others in splits_into_threes(left):
            yield [(first, *pair)] + others


# --- What's been counted so far --------------------------------------------
# Cemri et al. 2025 (arXiv:2503.13657), inter-agent misalignment, per cent of
# all failures. The sorting into blocks and leaks is not theirs.

COUNTED = {
    "block between agents": {
        "conversation reset": 2.20,
        "fail to ask for clarification": 6.80,
        "information withholding": 0.85,
        "ignored other agent's input": 1.90,
    },
    "block inside one agent": {"reasoning-action mismatch": 13.2},
    "neither": {"task derailment": 7.40},
}


if __name__ == "__main__":
    print("Two ways to fail: share that gets across, half of it needed")
    for block, leak in ((0.10, 0.10), (0.50, 0.50)):
        print(f"  blocks {block:.0%}, leaks {leak:.0%}: {crossing(block, leak):.0%}")

    print("\nWhen a seam is worth having: average squared error, s = 1")
    print(f"  {'d':>3}{'shared':>9}{'two':>9}{'wrong 10%':>11}{'wrong 30%':>11}{'soft':>9}")
    for d in (0, 1, 2, 4):
        soft = borrowing(d, best_share(d))
        print(
            f"  {d:>3}{one_shared_value(d):>9.2f}{two_values(d):>9.2f}"
            f"{two_values(d, wrong=0.1):>11.2f}{two_values(d, wrong=0.3):>11.2f}{soft:>9.2f}"
        )
    print(f"  the seam pays once d is more than {sqrt(2):.2f} times s")
    for d in (2, 4, 100):
        print(f"  d = {d}: and only if the wrong value is picked less than {0.25 - 1 / (2 * d**2):.1%}")

    print("\nChains: share left after 3, 5 and 10 handovers")
    for p in (0.99, 0.95, 0.90):
        print(f"  {p:.0%} each: " + ", ".join(f"{p**k:.0%}" for k in (3, 5, 10)))

    print("\nPlant and trace: thirty facts, four or more lost counts as a failure")
    for p in (0.05, 0.20):
        print(f"  seam that loses {p:.0%}: fails {at_least(4, 30, p):.0%} of the time")

    print("\nCollapse the seam: tasks per version, 70% success, 10 points of margin")
    print(f"  {tasks_per_version(0.70, 0.10):.0f}")

    print("\nMap the dependencies: facts that have to cross")
    by_job = [[(f, j) for f in FEATURES] for j in JOBS]
    by_feature = [[(f, j) for j in JOBS] for f in FEATURES]
    every_split = [facts_crossing(groups) for groups in splits_into_threes(SUBTASKS)]
    print(f"  by job title: {facts_crossing(by_job)}, by feature: {facts_crossing(by_feature)}")
    print(
        f"  all {len(every_split)} splits: cheapest {min(every_split)}, "
        f"average {sum(every_split) / len(every_split):.1f}, dearest {max(every_split)}"
    )

    print("\nWhat's been counted so far: per cent of all failures")
    total = sum(sum(modes.values()) for modes in COUNTED.values())
    for kind, modes in COUNTED.items():
        share = sum(modes.values())
        print(f"  {kind:24}{share:6.2f}   {share / total:4.0%} of the group")
    print(f"  {'together':24}{total:6.2f}")

    print("\nDrift: 25 small bends, compared with one")
    print(f"  at random: {sqrt(25):.0f} times as far off, all the same way: 25 times")
