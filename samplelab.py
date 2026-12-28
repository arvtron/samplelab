"""Sample rows from a CSV and compare sampling methods."""
import argparse, csv, math, random, statistics as st

Z = 1.96  # for 95% intervals

def sample_size(margin, population, p=0.5):
    # p=0.5 is the worst case, so it gives the biggest n
    n0 = Z**2 * p * (1 - p) / margin**2
    return math.ceil(n0 / (1 + (n0 - 1) / population))

def group(rows, column):
    groups = {}
    for row in rows:
        groups.setdefault(row[column] if column else "all", []).append(row)
    return dict(sorted(groups.items()))

def allocate(sizes, n):
    # every group gets at least 2, otherwise there is no variance to compute
    alloc = {h: min(2, size) for h, size in sizes.items()}
    total = sum(sizes.values())
    if not sum(alloc.values()) <= n <= total:
        raise ValueError(f"n must be between {sum(alloc.values())} and {total}")
    for _ in range(n - sum(alloc.values())):
        h = max((h for h in sizes if alloc[h] < sizes[h]),
                key=lambda h: n * sizes[h] / total - alloc[h])
        alloc[h] += 1
    return alloc

def draw(rows, n, rng, strata=None):
    groups = group(rows, strata)
    alloc = allocate({h: len(g) for h, g in groups.items()}, n)
    return [row for h, g in groups.items() for row in rng.sample(g, alloc[h])]

def estimate(rows, sample, value, strata=None):
    # weight each group by its share of the population
    population, picked = group(rows, strata), group(sample, strata)
    mean = variance = 0.0
    for h, members in population.items():
        data = [float(r[value]) for r in picked.get(h, [])]
        if len(data) < 2:
            raise ValueError(f"need at least 2 sampled values in stratum {h!r}")
        weight = len(members) / len(rows)
        mean += weight * st.fmean(data)
        variance += weight**2 * (1 - len(data) / len(members)) * st.variance(data) / len(data)
    return mean, Z * math.sqrt(variance)

def simulate(rows, n, value, strata, trials=2000, seed=1):
    truth = st.fmean(float(r[value]) for r in rows)
    results = {}
    for name, column in (("simple", None), ("stratified", strata)):
        rng = random.Random(seed)
        runs = [estimate(rows, draw(rows, n, rng, column), value, column) for _ in range(trials)]
        results[name] = {
            "rmse": math.sqrt(st.fmean((m - truth) ** 2 for m, _ in runs)),
            "coverage": st.fmean(abs(m - truth) <= e for m, e in runs),
            "means": [m for m, _ in runs],
        }
    return truth, results

def plot(truth, results, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.figure(figsize=(8, 4.5))
    for name, r in results.items():
        plt.hist(r["means"], bins=40, alpha=0.6, label=name)
    plt.axvline(truth, color="black", linestyle="--", label="true mean")
    plt.xlabel("estimated mean")
    plt.ylabel("number of samples")
    plt.legend()
    plt.savefig(path, dpi=130, bbox_inches="tight")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["sample", "simulate"])
    ap.add_argument("csv")
    ap.add_argument("--value", help="numeric column (optional for sample)")
    ap.add_argument("--strata", help="group column")
    ap.add_argument("--n", type=int, help="default: size for a 5%% margin on a proportion")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    n = a.n or sample_size(0.05, len(rows))
    if a.command == "sample":
        sample = draw(rows, n, random.Random(a.seed), a.strata)
        with open("sample.csv", "w", newline="", encoding="utf-8") as f:
            out = csv.DictWriter(f, fieldnames=rows[0].keys())
            out.writeheader()
            out.writerows(sample)
        print(f"saved {n} rows to sample.csv")
        if a.value:
            mean, margin = estimate(rows, sample, a.value, a.strata)
            print(f"mean={mean:.2f} +/- {margin:.2f}")
    else:
        if not (a.strata and a.value):
            ap.error("simulate needs --strata and --value")
        truth, results = simulate(rows, n, a.value, a.strata, seed=a.seed)
        print(f"n={n}  true mean={truth:.3f}")
        for name, r in results.items():
            print(f"{name:11} RMSE={r['rmse']:.3f}  CI coverage={r['coverage']:.1%}")
        plot(truth, results, "comparison.png")

if __name__ == "__main__":
    main()
