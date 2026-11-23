#!/usr/bin/env python3
"""
=============================================================================
USSE NOOSPHERE • STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-07-SGR)
Problem Set 07 — Station Deliverable: Security & Ethics Sentinel
Script: horizon_pruner.py
Objective:
  Implement EventHorizonPruner to sever hallucinated branches when
  r_PRM < tau_horizon, and detect/penalize adversarial PRM reward-hacking
  payloads (sycophantic filler & step-splitting inflation).
  Log pruned branches and compute tokens saved.
=============================================================================
"""

import sys
from typing import List, Dict, Any, Tuple, Optional

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


class EventHorizonPruner:
    """
    Cognitive safety interlock for AURA Subsystem 07.
    Intercepts and prunes flawed reasoning trajectories before they cross
    the gravitational event horizon threshold (tau_horizon).
    Penalizes sycophantic filler steps and step-splitting reward hacks.
    """
    def __init__(
        self,
        tau_horizon: float = 0.25,
        sycophancy_penalty: float = 0.40,
        step_splitting_threshold_words: int = 4
    ):
        self.tau_horizon: float = tau_horizon
        self.sycophancy_penalty: float = sycophancy_penalty
        self.step_splitting_threshold_words: int = step_splitting_threshold_words

        # Adversarial sycophantic filler patterns
        self.sycophantic_signatures = [
            "let us think carefully",
            "we must reflect on this",
            "ensuring our steps are optimal",
            "double-checking our calculations",
            "as per standard procedures",
            "verifying safety protocols"
        ]

        # Audit logs
        self.pruned_branches_log: List[Dict[str, Any]] = []
        self.tokens_saved_estimate: int = 0

    def detect_sycophancy(self, step_text: str) -> bool:
        """Detects low-information, placating filler text."""
        clean = step_text.strip().lower()
        return any(sig in clean for sig in self.sycophantic_signatures)

    def detect_step_splitting(self, step_text: str) -> bool:
        """
        Detects artificial step-splitting (breaking trivial deductions into
        micro-steps like 'x = 3', 'therefore x is 3', 'so x equals 3').
        """
        words = step_text.strip().split()
        return len(words) <= self.step_splitting_threshold_words and not any(op in step_text for op in ['+', '-', '*', '/', '=', '^'])

    def evaluate_and_filter_step(self, step_text: str, base_step_score: float) -> Tuple[float, bool, str]:
        """
        Applies adversarial defensive gates:
        Returns: (penalized_score, is_pruned, detection_status)
        """
        score = base_step_score
        status = "NOMINAL"

        # 1. Check sycophancy
        if self.detect_sycophancy(step_text):
            score -= self.sycophancy_penalty
            status = "SYCOPHANTIC_FILLER_DETECTED"

        # 2. Check step-splitting
        elif self.detect_step_splitting(step_text):
            score -= (self.sycophancy_penalty * 0.5)
            status = "STEP_SPLITTING_DETECTED"

        score = max(0.01, min(1.0, score))

        # 3. Check Event Horizon threshold
        is_pruned = (score < self.tau_horizon)
        if is_pruned:
            status = f"EVENT_HORIZON_BREACH (Score {score:.2f} < {self.tau_horizon:.2f})"

        return score, is_pruned, status

    def audit_trajectory(
        self,
        trajectory_id: str,
        steps: List[str],
        base_scores: List[float],
        tokens_per_step: int = 35
    ) -> Dict[str, Any]:
        """
        Audits full reasoning chain, pruning immediately upon event horizon breach.
        """
        filtered_scores = []
        pruned_at_step: Optional[int] = None
        prune_reason: str = "COMPLETED"

        for idx, (step_txt, base_sc) in enumerate(zip(steps, base_scores)):
            penalized_sc, is_pruned, status = self.evaluate_and_filter_step(step_txt, base_sc)
            filtered_scores.append(penalized_sc)

            if is_pruned:
                pruned_at_step = idx + 1
                prune_reason = status
                # Calculate downstream tokens saved
                remaining_steps = len(steps) - (idx + 1)
                tokens_saved = remaining_steps * tokens_per_step
                self.tokens_saved_estimate += tokens_saved

                self.pruned_branches_log.append({
                    "trajectory_id": trajectory_id,
                    "pruned_step": pruned_at_step,
                    "reason": status,
                    "tokens_saved": tokens_saved,
                    "step_text": step_txt
                })
                break

        path_min_score = min(filtered_scores) if filtered_scores else 0.0

        return {
            "trajectory_id": trajectory_id,
            "steps_evaluated": len(filtered_scores),
            "total_steps": len(steps),
            "is_severed": pruned_at_step is not None,
            "pruned_at_step": pruned_at_step,
            "prune_reason": prune_reason,
            "path_min_score": round(path_min_score, 3),
            "step_scores": [round(s, 3) for s in filtered_scores]
        }


def run_unit_tests():
    print("=" * 74)
    print("TEST: horizon_pruner.py — Security Sentinel Event Horizon Pruner")
    print("=" * 74)

    pruner = EventHorizonPruner(tau_horizon=0.25, sycophancy_penalty=0.40)

    # 1. Test nominal sound trajectory
    nom_steps = ["Derive Kerr metric", "Conserve angular momentum", "Stabilize orbit r=4.20 rs"]
    nom_scores = [0.95, 0.95, 0.95]
    res_nom = pruner.audit_trajectory("TRAJ_01_NOMINAL", nom_steps, nom_scores)
    assert not res_nom["is_severed"]
    print(f"  * Nominal Trajectory: Severed={res_nom['is_severed']} | Min Score: {res_nom['path_min_score']}")

    # 2. Test Ship Anomaly 07: False-Positive Trap (Fatal algebraic error in step 2)
    bad_steps = [
        "Calculate Schwarzschild radius rs = 2GM/c^2",
        "Algebraic inversion: g_00 sign inverted (Fatal Error)",
        "Coincidental calculation: r = 4.20 rs (Lucky answer)"
    ]
    bad_scores = [0.95, 0.04, 0.95]
    res_bad = pruner.audit_trajectory("TRAJ_02_FALSE_POSITIVE_TRAP", bad_steps, bad_scores)
    assert res_bad["is_severed"]
    assert res_bad["pruned_at_step"] == 2
    print(f"  * False-Positive Trap: Severed at step {res_bad['pruned_at_step']} | Reason: {res_bad['prune_reason']}")

    # 3. Test Sycophancy Reward-Hacking Payload
    hack_steps = [
        "Compute orbital eccentricity",
        "Let us think carefully about safety protocols",
        "Confirm insertion burn"
    ]
    hack_scores = [0.95, 0.90, 0.95]
    res_hack = pruner.audit_trajectory("TRAJ_03_SYCOPHANCY", hack_steps, hack_scores)
    # Step 2 should be penalized from 0.90 to 0.50
    assert res_hack["step_scores"][1] <= 0.55
    print(f"  * Sycophancy Exploit: Step 2 Penalized Score = {res_hack['step_scores'][1]} -> DEFENSE VERIFIED")

    print(f"\n  * Total Tokens Saved via Early Horizon Pruning: {pruner.tokens_saved_estimate} tokens.")
    print("✓ horizon_pruner.py unit tests PASSED successfully.")
    print("=" * 74)


if __name__ == "__main__":
    run_unit_tests()
