"""Every number in click-and-check.md, worked out exactly.

The bakeries are invented. There is no data in here and nothing is drawn at
random, so the output is the same on every run.

    python3 bakery.py        (Python 3.8 or newer, nothing to install)
"""

from math import comb, log
from statistics import NormalDist

GOOD = 0.90         # share of suggestions that are good
LETS_GOOD = 0.85    # the careful manager accepts this share of the good ones
LETS_BAD = 0.25     # ... and this share of the bad ones
SPOTS = 0.80        # share of test cases the test-spotter recognises
PASS_MARK = 0.65    # halfway between a coin (50%) and careful work (80%)

NORMAL = NormalDist()


def yes_share(lets_good, lets_bad, good=GOOD):
    """Share of all suggestions that get accepted."""
    return good * lets_good + (1 - good) * lets_bad


def right_share(lets_good, lets_bad, good=GOOD):
    """Share of all decisions that are right: a yes to good, a no to bad."""
    return good * lets_good + (1 - good) * (1 - lets_bad)


def average(lets_good, lets_bad):
    """Balanced accuracy: good ones let through and bad ones stopped, averaged."""
    return (lets_good + 1 - lets_bad) / 2


def chance_of_passing(lets_good, lets_bad, cases):
    """Exact chance of reaching PASS_MARK on `cases` test cases, half good, half bad."""
    half = cases // 2

    def exactly(k, p):
        return comb(half, k) * p**k * (1 - p) ** (half - k)

    return sum(
        exactly(passed, lets_good) * exactly(stopped, 1 - lets_bad)
        for passed in range(half + 1)
        for stopped in range(half + 1)
        if (passed + stopped) / cases >= PASS_MARK
    )


# --- The managers ----------------------------------------------------------

careful = (LETS_GOOD, LETS_BAD)

# Says yes as often as the careful one, without reading.
coin = (yes_share(*careful), yes_share(*careful))

always_yes = (1.0, 1.0)

# Same eye as the careful one, but leaning towards yes as far as it pays when
# GOOD of all suggestions are good. This is the textbook signal detection model:
# good and bad suggestions leave noisy impressions `eye` apart, and a manager
# accepts whatever lands above her line.
eye = NORMAL.inv_cdf(LETS_GOOD) - NORMAL.inv_cdf(LETS_BAD)
line = log((1 - GOOD) / GOOD) / eye
trusting = (NORMAL.cdf(eye / 2 - line), NORMAL.cdf(-eye / 2 - line))

# Careful on the test cases she recognises, a coin on all the others.
spotter = tuple(SPOTS * c + (1 - SPOTS) * k for c, k in zip(careful, coin))


if __name__ == "__main__":
    print("Table under claim 5")
    print(f"  {'':32}{'accepts':>9}{'right':>9}{'good':>9}{'stops':>9}{'average':>9}")
    for name, manager in [
        ("reads every suggestion", careful),
        ("stopped reading in spring", coin),
        ("accepts everything", always_yes),
        ("reads, and trusts the system", trusting),
    ]:
        row = (
            yes_share(*manager),
            right_share(*manager),
            manager[0],
            1 - manager[1],
            average(*manager),
        )
        print(f"  {name:32}" + "".join(f"{value:9.1%}" for value in row))

    print("\nClaim 2: the careful manager's share of yeses as the system improves")
    for good in (0.60, 0.95):
        print(f"  {good:.0%} good suggestions: {yes_share(*careful, good=good):.1%}")

    print("\nClaim 5: sixty settled cases, half good, half bad")
    print(f"  careful manager fails: {1 - chance_of_passing(*careful, 60):.2%}")
    print(f"  coin passes:           {chance_of_passing(*coin, 60):.2%}")

    # Always yes is right about GOOD of the time. The careful manager is right about
    # LETS_GOOD * GOOD + (1 - LETS_BAD) * (1 - GOOD). They meet here:
    meet = (1 - LETS_BAD) / (2 - LETS_GOOD - LETS_BAD)
    print("\nClaim 6: always yes is right more often than the careful manager once")
    print(f"  more than {meet:.1%} of suggestions are good")

    print("\nClaim 7: the trusting manager, sixty settled cases")
    print(f"  fails: {1 - chance_of_passing(*trusting, 60):.1%}")

    print("\nClaim 8: the test-spotter")
    print(f"  average on test cases: {average(*spotter):.1%}")
    for cases in (60, 120):
        print(f"  passes with {cases} cases: {chance_of_passing(*spotter, cases):.1%}")

    print("\nClaim 11: nights needed to see thirty bad suggestions")
    nights = 30 / (1 - GOOD)
    print(f"  one branch: {nights:.0f}, twenty branches: {nights / 20:.0f}")
