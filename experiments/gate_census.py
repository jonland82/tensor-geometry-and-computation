"""All two-bit maps: exact recorded ranks and optimal protocol depths."""
from collections import Counter
from functools import lru_cache
from itertools import product
import csv
import math
import numpy as np
import matplotlib.pyplot as plt
from common import DATA, exact_rank, save, write_json

def protocol_cost(outputs):
    # A protocol node knows a rectangle of possible inputs. Each party must
    # determine its own output. A binary message partitions its own alphabet.
    @lru_cache(None)
    def solve(rows, cols):
        local_a = all(len({outputs[2*a+b] // 2 for b in cols}) == 1 for a in rows)
        local_b = all(len({outputs[2*a+b] % 2 for a in rows}) == 1 for b in cols)
        if local_a and local_b:
            return 0
        choices = []
        # With two input symbols these are all possible nontrivial partitions.
        if len(rows) == 2:
            choices.append(1 + max(solve((a,), cols) for a in rows))
        if len(cols) == 2:
            choices.append(1 + max(solve(rows, (b,)) for b in cols))
        return min(choices)
    return solve((0, 1), (0, 1))

def run():
    results = []
    for outputs in product(range(4), repeat=4):
        j = np.zeros((4, 4), dtype=int)
        for a, b in product(range(2), repeat=2):
            y = outputs[2*a+b]
            j[2*a+y//2, 2*b+y%2] += 1
        rank = exact_rank(j)
        price = math.log2(rank)
        cost = protocol_cost(outputs)
        assert cost == math.ceil(price)
        influence_ab = any(outputs[b] % 2 != outputs[2+b] % 2 for b in range(2))
        influence_ba = any(outputs[2*a] // 2 != outputs[2*a+1] // 2 for a in range(2))
        assert price <= cost + 1e-12
        assert not (influence_ab or influence_ba) or rank >= 2
        results.append(dict(outputs="".join(map(str, outputs)), rank=rank,
            price_over_L=price, binary_messages=cost,
            reversible=len(set(outputs)) == 4,
            influence_A_to_B=influence_ab, influence_B_to_A=influence_ba))
    with (DATA / "gate_census.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader(); writer.writerows(results)
    names = {"local identity": (0,1,2,3), "copy A to B": (0,0,3,3),
             "swap": (0,2,1,3), "CNOT": (0,1,3,2)}
    for name, f in names.items():
        r = next(r for r in results if r["outputs"] == "".join(map(str, f)))
        if name == "swap": assert r["rank"] == 4 and r["binary_messages"] == 2
        if name == "copy A to B": assert r["rank"] == 2 and r["binary_messages"] == 1
    counts = Counter((r["rank"], r["binary_messages"]) for r in results)
    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.plot([0,2], [0,2], "--", color="gray", label="price equals cost")
    for (rank, cost), count in sorted(counts.items()):
        x = math.log2(rank)
        ax.scatter(x, cost, s=70+count*8, alpha=.65, color="#2468a2")
        ax.annotate(f"{count} gates", (x,cost), xytext=(8,9), textcoords="offset points")
    for name, f in names.items():
        r = next(r for r in results if r["outputs"] == "".join(map(str, f)))
        offsets = {"local identity": (12,-25), "copy A to B": (-100,-25),
                   "swap": (-45,-27), "CNOT": (12,-40)}
        ax.annotate(name, (r["price_over_L"],r["binary_messages"]),
                    xytext=offsets[name], textcoords="offset points", fontsize=9)
    ax.set(xlabel="Recorded geometric price / L", ylabel="Minimum worst-case binary messages",
           title="All 256 two-bit maps: exact price versus communication", xlim=(-.15,2.65), ylim=(-.4,2.5))
    ax.set_yticks([0,1,2]); ax.legend(loc="upper left")
    save(fig, "01_gate_price_vs_communication")
    # Exact finite checks supplement the general transpose-rank argument.
    for entries in product((-1,0,1), repeat=4):
        a = np.array(entries).reshape(2,2)
        assert exact_rank(a) == exact_rank(a.T)
    fig, ax = plt.subplots(figsize=(6,4))
    ax.bar(["Without records", "With local records"], [0,2], color=["#999999", "#2468a2"])
    ax.set(ylabel="Maximum geometric price increase / L", ylim=(0,2.4),
           title="Swap becomes visible when its inputs leave records")
    ax.text(0,.08,"0", ha="center"); ax.text(1,2.06,"2L",ha="center")
    save(fig, "02_swap_records")
    summary = dict(total=len(results), reversible=sum(r["reversible"] for r in results),
        counts=[dict(rank=r, cost=c, count=n) for (r,c),n in sorted(counts.items())],
        tight=sum(abs(r["price_over_L"]-r["binary_messages"]) < 1e-12 for r in results),
        max_gap=max(r["binary_messages"]-r["price_over_L"] for r in results))
    write_json("gate_summary", summary)
    print("Gate census:", summary)

if __name__ == "__main__": run()
