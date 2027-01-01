"""Turn published household figures into figures per adult.

Each adult in a household holds an equal share of its net wealth. Where a statistics office publishes household tenths and, separately, how many
households of each type fall in each quarter of the distribution, the two can be combined:

1. Rebuild the household distribution from the published tenths and top groups. Inside each group the values form a curve that keeps the group's
   lowest value, highest value and mean.
2. Place the household types on it, quarter by quarter, so that each type has its published number of households in the quarter, with half of them
   below its published median there.
3. Split each household among its adults, and rank the adults.

Canada publishes no types by quarter, only each type's count, median and mean; place_by_type() does the placing from those. Great Britain publishes
each type's quarter points over the whole distribution; place_by_quartiles() uses those.
scripts/test_per_adult.py runs the same steps on household records, where the true answer can be counted, to show how far off they are.
Needs numpy.
"""
import site
import sys

sys.path.append(site.getusersitepackages())
import numpy as np  # noqa: E402

PER_TENTH = 400  # points standing for each tenth of households


def bounded(low, high, mean, u):
    """The values at the shares u of the most even spread on [low, high] that has this mean (a truncated exponential)."""
    target = min(max((mean - low) / (high - low), 0.002), 0.998)
    a, b = -600.0, 600.0
    for _ in range(100):
        k = (a + b) / 2
        expected = 0.5 if abs(k) < 1e-6 else -1 / np.expm1(-k) - 1 / k
        a, b = (k, b) if expected < target else (a, k)
    if abs(k) < 1e-6:
        x = u
    elif k > 0:
        x = 1 + np.log(u + (1 - u) * np.exp(-k)) / k
    else:
        x = np.log1p(u * np.expm1(k)) / k
    return low + (high - low) * x


def households(brackets, number):
    """The household distribution as points, poorest first.

    brackets: (from share, to share, mean, lowest value or None, highest value or None), covering 0 to 1 in order. The first has no lowest value
    (a tail that thins out downwards); the last no highest (a Pareto tail). The open top is cut ever finer upwards, so that small groups inside
    it can still be told apart.
    """
    wealth, weight = [], []
    for start, end, mean, low, high in brackets:
        if high is None:  # each step holds the Pareto tail's own mean for that step
            s = np.concatenate([1 - np.logspace(0, -5, 601), [1.0]])
            left = (1 - s) ** (low / mean)
            wealth.append(low * (left[:-1] - left[1:]) / (low / mean * np.diff(s)))
            weight.append(np.diff(s) * (end - start) * number)
            continue
        n = max(20, round((end - start) * 10 * PER_TENTH))
        u = (np.arange(n) + 0.5) / n
        if low is None:
            tail = -np.log(u)
            values = high - tail * (high - mean) / tail.mean()
        else:
            values = bounded(low, high, mean, u)
        wealth.append(values)
        weight.append(np.full(n, (end - start) * number / n))
    return np.concatenate(wealth), np.concatenate(weight)


def place(wealth, weight, cells):
    """How many households of each type stand at each point.

    cells: {type: [(households, median) for the four quarters, poorest first]}; a median may be None.
    Returns the type names and an array of points by types.
    """
    names = list(cells)
    share = (np.cumsum(weight) - weight / 2) / weight.sum()
    out = np.zeros((len(wealth), len(names)))
    for q in range(4):
        here = np.where((share >= q / 4) & (share < (q + 1) / 4))[0]
        w, size = wealth[here], weight[here]
        count = np.array([cells[t][q][0] for t in names], dtype=float)
        count *= size.sum() / count.sum()
        sides = []  # (type, which points, how many households belong there)
        for j, name in enumerate(names):
            median = cells[name][q][1]
            below = np.zeros(len(w), dtype=bool) if median is None else w < median
            if median is None or below.all() or not below.any():
                sides.append((j, np.ones(len(w), dtype=bool), count[j]))
            else:
                sides.append((j, below, count[j] / 2))
                sides.append((j, ~below, count[j] / 2))
        x = np.outer(size, count / count.sum())
        for _ in range(3000):
            for j, mask, target in sides:
                held = x[mask, j].sum()
                if held > 0:
                    x[mask, j] *= target / held
            x *= (size / x.sum(axis=1))[:, None]
            if max(abs(x[mask, j].sum() - target) for j, mask, target in sides) < 1e-4 * size.sum():
                break
        out[here] = x
    return names, out


def place_by_type(wealth, weight, stats, shift):
    """How many households of each type stand at each point, where each type's count, median and mean are published but not its place in the
    ranking (Canada).

    stats: {type: (households, median, mean)}. Each type starts as a lognormal curve through its median and mean, moved up by `shift` so that
    values below zero have a place, and is then fitted until every type has its count, half of it below its median, and every point its weight.
    Returns the type names and an array of points by types.
    """
    names = list(stats)
    count = np.array([stats[t][0] for t in names], dtype=float)
    count *= weight.sum() / count.sum()
    curves = []
    for name in names:
        _, median, mean = stats[name]
        middle, average = max(median + shift, 1.0), max(mean + shift, 2.0)
        spread = max(2 * np.log(average / middle), 0.05)
        moved = np.maximum(wealth + shift, 1.0)
        curves.append(np.exp(-(np.log(moved) - np.log(middle)) ** 2 / (2 * spread)) / (moved * np.sqrt(spread)))
    x = np.array(curves).T * count + 1e-300
    x *= (weight / x.sum(axis=1))[:, None]
    sides = []  # (type, which points, how many households belong there)
    for j, name in enumerate(names):
        below = wealth < stats[name][1]
        sides += [(j, below, count[j] / 2), (j, ~below, count[j] / 2)]
    for _ in range(3000):
        for j, mask, target in sides:
            held = x[mask, j].sum()
            if held > 0:
                x[mask, j] *= target / held
        x *= (weight / x.sum(axis=1))[:, None]
        if max(abs(x[mask, j].sum() - target) for j, mask, target in sides) < 1e-4 * weight.sum():
            break
    return names, x


def place_by_quartiles(wealth, weight, stats):
    """How many households of each type stand at each point, where each type's quarter points over the whole distribution are published
    (Great Britain).

    stats: {type: (households, 25th percentile, median, 75th percentile)}. Each type is fitted until it has a quarter of its households between
    each pair of points, and every point its weight. Returns the type names and an array of points by types.
    """
    names = list(stats)
    count = np.array([stats[t][0] for t in names], dtype=float)
    count *= weight.sum() / count.sum()
    sides = []  # (type, which points, how many households belong there)
    for j, name in enumerate(names):
        limits = [-np.inf, *stats[name][1:], np.inf]
        sides += [(j, (wealth >= low) & (wealth < high), count[j] / 4) for low, high in zip(limits, limits[1:])]
    x = np.outer(weight, count / count.sum())
    for _ in range(3000):
        for j, mask, target in sides:
            held = x[mask, j].sum()
            if held > 0:
                x[mask, j] *= target / held
        x *= (weight / x.sum(axis=1))[:, None]
        if max(abs(x[mask, j].sum() - target) for j, mask, target in sides) < 1e-4 * weight.sum():
            break
    return names, x


def adults_by_type(base, open_types, counts, total):
    """Adults in a household of each type.

    base: the adults a type's name settles. open_types: types where the number of grown children or further people is open; each gets the same
    number on top, set so that all households together hold `total` adults. Returns the figures and that number.
    """
    extra = (total - sum(counts[t] * base[t] for t in counts)) / sum(counts[t] for t in open_types)
    return {t: base[t] + (extra if t in open_types else 0) for t in base}, extra


def adults(wealth, placed, names, per_type):
    """Every adult's share, poorest first: (values, number of adults at each).

    per_type: the adults in a household of each type, as {type: number}, or as an array of points by types where it differs along the way."""
    size = per_type if isinstance(per_type, np.ndarray) else np.array([[per_type[t] for t in names]], dtype=float)
    values = (wealth[:, None] / size).ravel()
    number = (placed * size).ravel()
    order = np.argsort(values, kind="stable")
    return values[order], number[order]


def between(values, number, edges):
    """The wealth held between the population shares in `edges`, and the lowest value at each edge. Points on an edge are split."""
    share = np.concatenate([[0.0], np.cumsum(number)]) / number.sum()
    held = np.concatenate([[0.0], np.cumsum(values * number)])
    at = np.searchsorted(share, edges, side="right") - 1
    return np.diff(np.interp(edges, share, held)), values[np.clip(at, 0, len(values) - 1)]


def summary(values, number):
    """Tenths, the top groups and the poorest half, as per cent of all wealth, with each group's mean and lowest value."""
    total = (values * number).sum()
    people = number.sum()
    edges = [i / 10 for i in range(11)]
    held, lowest = between(values, number, edges)
    rows = {f"tenth {i + 1}": (100 * held[i] / total, held[i] / (people / 10), lowest[i]) for i in range(10)}
    for name, start in (("top 5%", 0.95), ("top 1%", 0.99), ("top 0.1%", 0.999)):
        held, lowest = between(values, number, [start, 1.0])
        rows[name] = (100 * held[0] / total, held[0] / (people * (1 - start)), lowest[0])
    held, lowest = between(values, number, [0.0, 0.5])
    rows["bottom half"] = (100 * held[0] / total, held[0] / (people / 2), lowest[0])
    return rows


def above(values, number, line):
    """Adults with more than `line`, and how much they hold beyond it."""
    over = values > line
    return number[over].sum(), ((values[over] - line) * number[over]).sum()
