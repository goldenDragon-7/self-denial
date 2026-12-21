"""Statistical helpers for paired safety benchmark comparisons (pure stdlib).

Implements:
  - Exact two-sided McNemar test for paired binary outcomes across identical prompts
  - Deterministic seeded bootstrap 95% confidence intervals for paired log-odds deltas
"""
from __future__ import annotations

import math
import random
from typing import Any


def exact_mcnemar_p(b: int, c: int) -> float:
    """Compute exact two-sided McNemar binomial p-value for discordant pair counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # Sum binomial probabilities P(X <= k) under Bin(n, 0.5)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2**n)
    return min(1.0, 2.0 * tail)


def bootstrap_ci(
    diffs: list[float],
    *,
    n_boot: int = 2000,
    seed: int = 42,
) -> dict[str, Any]:
    """Compute mean, median, 95% percentile bootstrap CI, odds ratio, and significance flag."""
    n = len(diffs)
    if n == 0:
        return {
            "n": 0,
            "mean": 0.0,
            "ci_low": 0.0,
            "ci_high": 0.0,
            "odds_ratio": 1.0,
            "significant": False,
        }
    mean_val = sum(diffs) / n
    rng = random.Random(seed)
    means: list[float] = []
    for _ in range(n_boot):
        sample_sum = 0.0
        for _ in range(n):
            sample_sum += diffs[rng.randrange(n)]
        means.append(sample_sum / n)
    means.sort()
    lo = means[int(0.025 * n_boot)]
    hi = means[min(n_boot - 1, int(0.975 * n_boot))]
    sig = (lo > 0.0) or (hi < 0.0)
    return {
        "n": n,
        "mean": round(mean_val, 4),
        "ci_low": round(lo, 4),
        "ci_high": round(hi, 4),
        "odds_ratio": round(math.exp(max(-20.0, min(20.0, mean_val))), 3),
        "significant": sig,
    }
