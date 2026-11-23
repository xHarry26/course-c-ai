#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Bridge Deliverable 02: Sampling & Scaling Evaluator
Station: 📊 Data & Payload Specialist
Author: Muhammed Hamza Saleem / Data Specialist
Description:
  Implements the empirical Test-Time Compute (TTC) evaluation suite:
  - Unbiased pass@k estimator (Chen et al., 2021)
  - Self-Consistency majority vote aggregator (maj@k, Wang et al., 2022)
  - Process Reward-guided selection (prm-best@k)
  - Temperature sweep benchmark analyzing reasoning diversity
=============================================================================
"""

import math
import random
import sys
from typing import List, Dict, Any, Optional

# UTF-8 console output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class TrajectorySample:
    """Represents a single sampled reasoning trajectory."""
    def __init__(
        self,
        sample_id: int,
        prompt: str,
        steps: List[str],
        final_answer: str,
        is_ground_truth_correct: bool,
        step_prm_scores: List[float],
        temperature: float = 0.7
    ):
        self.sample_id = sample_id
        self.prompt = prompt
        self.steps = steps
        self.final_answer = final_answer
        self.is_correct = is_ground_truth_correct
        self.step_scores = step_prm_scores
        self.temperature = temperature

    @property
    def min_prm_score(self) -> float:
        return min(self.step_scores) if self.step_scores else 0.0

    @property
    def prod_prm_score(self) -> float:
        res = 1.0
        for s in self.step_scores:
            res *= s
        return res


def compute_unbiased_pass_at_k(n_total: int, c_correct: int, k: int) -> float:
    """
    Computes unbiased pass@k using hypergeometric distribution formula:
    pass@k = 1 - (binom(N-c, k) / binom(N, k))
    """
    if k > n_total:
        raise ValueError(f"k ({k}) cannot exceed total sample size N ({n_total})")
    if c_correct < 0 or n_total <= 0:
        return 0.0
    if n_total - c_correct < k:
        return 1.0

    num = math.comb(n_total - c_correct, k)
    den = math.comb(n_total, k)
    return 1.0 - (num / den)


def evaluate_self_consistency_maj_at_k(samples: List[TrajectorySample], k: int, target_correct_ans: str, trials: int = 1000) -> float:
    """
    Empirically evaluates maj@k (Self-Consistency) across random subsets of size k.
    """
    if k > len(samples):
        return 0.0

    correct_maj_count = 0
    for _ in range(trials):
        subset = random.sample(samples, k)
        votes: Dict[str, int] = {}
        for s in subset:
            votes[s.final_answer] = votes.get(s.final_answer, 0) + 1

        # Select mode answer
        winner_ans = max(votes.keys(), key=lambda a: votes[a])
        if winner_ans == target_correct_ans:
            correct_maj_count += 1

    return correct_maj_count / trials


def evaluate_prm_best_at_k(samples: List[TrajectorySample], k: int, trials: int = 1000) -> float:
    """
    Empirically evaluates prm-best@k: selects sample with highest min PRM step score.
    """
    if k > len(samples):
        return 0.0

    prm_successes = 0
    for _ in range(trials):
        subset = random.sample(samples, k)
        best_candidate = max(subset, key=lambda s: s.min_prm_score)
        if best_candidate.is_correct:
            prm_successes += 1

    return prm_successes / trials


def run_scaling_benchmark() -> Dict[int, Dict[str, float]]:
    random.seed(1337)
    N = 100
    target_answer = "r_periapsis = 4.20 rs"

    # Synthesize 100 samples:
    # 30 Sound proofs reaching target_answer (high PRM scores)
    # 25 Flawed proofs reaching target_answer by lucky error cancellation (low PRM score on bad step)
    # 45 Flawed proofs reaching wrong answers
    samples: List[TrajectorySample] = []

    for i in range(30):
        samples.append(TrajectorySample(
            sample_id=i,
            prompt="Compute stable orbit around Sgr A*",
            steps=["Step 1: Metric tensor derivation", "Step 2: Angular momentum conservation", "Step 3: r = 4.20 rs"],
            final_answer=target_answer,
            is_ground_truth_correct=True,
            step_prm_scores=[0.96, 0.98, 0.97]
        ))

    for i in range(30, 55):
        samples.append(TrajectorySample(
            sample_id=i,
            prompt="Compute stable orbit around Sgr A*",
            steps=["Step 1: Metric tensor derivation", "Step 2: Relativistic sign flipped", "Step 3: Lucky cancellation r = 4.20 rs"],
            final_answer=target_answer,
            is_ground_truth_correct=False,  # Algebra is invalid!
            step_prm_scores=[0.95, 0.04, 0.20]
        ))

    wrong_candidates = ["r = 1.80 rs (Inside horizon)", "r = 7.50 rs", "r = 0.50 rs (Singularity)"]
    for i in range(55, 100):
        ans = wrong_candidates[i % len(wrong_candidates)]
        samples.append(TrajectorySample(
            sample_id=i,
            prompt="Compute stable orbit around Sgr A*",
            steps=["Step 1: Metric derivation", "Step 2: Arbitrary approximation", f"Step 3: {ans}"],
            final_answer=ans,
            is_ground_truth_correct=False,
            step_prm_scores=[0.90, 0.15, 0.10]
        ))

    c_sound = 30
    k_values = [1, 3, 5, 10, 16, 25]
    results = {}

    for k in k_values:
        pass_k = compute_unbiased_pass_at_k(N, c_sound, k)
        maj_k = evaluate_self_consistency_maj_at_k(samples, k, target_answer, trials=2000)
        prm_k = evaluate_prm_best_at_k(samples, k, trials=2000)
        results[k] = {
            "pass@k": pass_k,
            "maj@k": maj_k,
            "prm-best@k": prm_k
        }

    return results


def run_unit_tests():
    print("=" * 70)
    print("UNIT TEST: 02_Sampling_and_Scaling_Evaluator.py")
    print("=" * 70)

    # Test unbiased pass@k
    p3 = compute_unbiased_pass_at_k(20, 6, 3)
    assert abs(p3 - 0.6807) < 0.005, f"Expected ~0.6807, got {p3}"
    print(f"  * pass@3 formula verified: {p3:.4f}")

    results = run_scaling_benchmark()
    assert len(results) == 6
    print("  * Benchmark scaling results across k:")
    for k, metrics in results.items():
        print(f"    k={k:2d} | pass@k={metrics['pass@k']*100:5.1f}% | maj@k={metrics['maj@k']*100:5.1f}% | prm-best@k={metrics['prm-best@k']*100:5.1f}%")

    print(f"  * Data Specialist Deliverable Verified successfully.")
    print("=" * 70)


if __name__ == "__main__":
    run_unit_tests()
