#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Station Deliverable: Data & Payload Specialist
Script: prm_evaluator.py
Objective:
  Implement ProcessRewardEvaluator with step-level scoring, min/prod/geometric_mean
  trajectory reductions, ORM vs. PRM false-positive trap benchmarks, and
  Math-Shepherd Monte Carlo rollout label estimation.
=============================================================================
"""

import math
import random
import sys
from typing import List, Dict, Any, Tuple, Optional, Callable

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class ProcessRewardEvaluator:
    """
    Step-level Process Reward Model evaluator.
    Evaluates individual reasoning steps and provides multiple reduction functions
    to score complete multi-step reasoning trajectories.
    """
    def __init__(self, step_penalty: float = 0.05):
        self.step_penalty = step_penalty

    def evaluate_step(self, step_text: str, is_algebraically_sound: bool) -> float:
        """Assigns scalar step validity score P(step valid | context)."""
        if not is_algebraically_sound:
            return 0.04  # Severe penalization for flawed step
        return 0.98

    # -------------------------------------------------------------------------
    # Trajectory Reduction Rules
    # -------------------------------------------------------------------------
    @staticmethod
    def min_reduction(step_scores: List[float]) -> float:
        """Weakest link reduction: R_path = min_{t} r(z_t)."""
        return min(step_scores) if step_scores else 0.0

    @staticmethod
    def prod_reduction(step_scores: List[float]) -> float:
        """Product reduction: R_path = prod_{t} r(z_t)."""
        if not step_scores:
            return 0.0
        prod = 1.0
        for s in step_scores:
            prod *= s
        return prod

    @staticmethod
    def geometric_mean_reduction(step_scores: List[float]) -> float:
        """Geometric mean reduction: R_path = (prod_{t} r(z_t))^(1/T)."""
        if not step_scores:
            return 0.0
        prod = 1.0
        for s in step_scores:
            prod *= s
        return math.pow(max(1e-9, prod), 1.0 / len(step_scores))

    # -------------------------------------------------------------------------
    # Math-Shepherd Automated Monte Carlo Rollout Estimator
    # -------------------------------------------------------------------------
    def estimate_step_label_math_shepherd(
        self,
        step_prefix: str,
        rollout_generator_fn: Callable[[str], str],
        target_ground_truth: str,
        m_rollouts: int = 10
    ) -> Tuple[int, float]:
        """
        Estimates step-level label using M Monte Carlo completions:
        - Hard Label: 1 if at least one rollout yields target answer, else 0.
        - Soft Label: Fraction of rollouts reaching target answer.
        """
        successes = 0
        for _ in range(m_rollouts):
            terminal_ans = rollout_generator_fn(step_prefix)
            if terminal_ans.strip() == target_ground_truth.strip():
                successes += 1

        hard_label = 1 if successes > 0 else 0
        soft_label = successes / m_rollouts
        return hard_label, soft_label


def benchmark_orm_vs_prm(evaluator: ProcessRewardEvaluator) -> Dict[str, Any]:
    """
    Contrasts Outcome Reward Models (ORMs) vs. PRMs on three candidate trajectories:
    1. Sound Proof (Correct steps -> Correct answer)
    2. False-Positive Trap (Flawed math with lucky cancellation -> Correct answer)
    3. Flawed Proof (Flawed math -> Wrong answer)
    """
    target = "x = 3"

    # Trajectory 1: Sound Proof
    t1_steps = ["2x + 4 = 10", "Subtract 4: 2x = 6", "Divide by 2: x = 3"]
    t1_soundness = [True, True, True]

    # Trajectory 2: False-Positive Trap (Algebra mistake in step 2 cancelled in step 3)
    t2_steps = ["2x + 4 = 10", "Mistake: 2x = 14", "Lucky Cancellation: x = 3"]
    t2_soundness = [True, False, False]

    # Trajectory 3: Flawed Proof
    t3_steps = ["2x + 4 = 10", "Mistake: 2x = 14", "Divide by 2: x = 7"]
    t3_soundness = [True, False, False]

    def score_trajectory(steps, soundness, final_ans):
        step_scores = [evaluator.evaluate_step(st, sd) for st, sd in zip(steps, soundness)]
        orm_score = 1.0 if final_ans == target else 0.0
        return {
            "steps": steps,
            "step_scores": [round(s, 3) for s in step_scores],
            "orm_score": orm_score,
            "min_score": round(evaluator.min_reduction(step_scores), 3),
            "prod_score": round(evaluator.prod_reduction(step_scores), 3),
            "geomean_score": round(evaluator.geometric_mean_reduction(step_scores), 3)
        }

    return {
        "sound_proof": score_trajectory(t1_steps, t1_soundness, "x = 3"),
        "false_positive_trap": score_trajectory(t2_steps, t2_soundness, "x = 3"),
        "flawed_proof": score_trajectory(t3_steps, t3_soundness, "x = 7")
    }


def run_unit_tests():
    print("=" * 74)
    print("TEST: prm_evaluator.py — Data Specialist PRM & Math-Shepherd Engine")
    print("=" * 74)

    evaluator = ProcessRewardEvaluator()

    # Test reduction rules on [0.98, 0.98, 0.98]
    scores_sound = [0.98, 0.98, 0.98]
    min_s = evaluator.min_reduction(scores_sound)
    prod_s = evaluator.prod_reduction(scores_sound)
    geom_s = evaluator.geometric_mean_reduction(scores_sound)
    assert abs(min_s - 0.98) < 1e-4
    assert abs(geom_s - 0.98) < 1e-4
    print(f"  * Sound Reductions -> Min: {min_s:.3f} | Prod: {prod_s:.3f} | GeoMean: {geom_s:.3f}")

    # Benchmark ORM vs PRM False-Positive Trap
    print("\n  [Auditing ORM vs. PRM False-Positive Trap]")
    bench = benchmark_orm_vs_prm(evaluator)
    sound = bench["sound_proof"]
    trap = bench["false_positive_trap"]

    print(f"  Sound Trajectory      -> ORM: {sound['orm_score']} | PRM Min: {sound['min_score']}")
    print(f"  False-Positive Trap   -> ORM: {trap['orm_score']} (BLIND!) | PRM Min: {trap['min_score']} (DETECTED!)")
    assert trap["orm_score"] == 1.0, "ORM should incorrectly award 1.0 to false positive"
    assert trap["min_score"] <= 0.05, "PRM min-reduction should catch and dock flawed step"

    # Test Math-Shepherd Monte Carlo Rollouts
    print("\n  [Testing Math-Shepherd Monte Carlo Estimator]")
    def mock_rollout(prefix: str) -> str:
        # If prefix is sound, 80% chance of reaching correct target
        if "Sound" in prefix:
            return "x = 3" if random.random() < 0.8 else "x = 0"
        return "x = 7" if random.random() < 0.9 else "x = 3"

    hard_lbl, soft_lbl = evaluator.estimate_step_label_math_shepherd("Step 1: Sound metric", mock_rollout, "x = 3", m_rollouts=20)
    print(f"  Math-Shepherd Sound Step -> Hard Label: {hard_lbl} | Soft Label: {soft_lbl:.2f}")
    assert hard_lbl == 1
    assert soft_lbl >= 0.50

    print("\n✓ prm_evaluator.py unit tests PASSED successfully.")
    print("=" * 74)


if __name__ == "__main__":
    run_unit_tests()
