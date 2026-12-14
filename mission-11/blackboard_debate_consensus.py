"""
=============================================================================
USSE NOOSPHERE — STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-11-M31)
Mission 11 — Part 3: Data & Payload Specialist Deliverable
File: blackboard_debate_consensus.py

Implements:
  1. VersionedBlackboard:
       - Stores (value, version, author_role) tuples with role-scoped
         namespace ACLs (astrogation.*, protocol.*, data.*, security.*)
       - Optimistic Concurrency Control (write_optimistic) raising
         ValueError("CONCURRENCY_CONFLICT") on stale parallel writes.
  2. DebateConsensusAggregator:
       - Exact Condorcet Jury Theorem P_maj(N, p) via binomial summation
       - Log-Odds reliability- & diversity-weighted quorum aggregation:
           w_i = ln(p_i / (1 - p_i)) * c_i * d_i,  y_hat = sign(sum w_i y_i)
       - Echo-chamber & Round-2 sycophantic conformity flip detection
         (WARNING_CORRELATED_ECHO_CHAMBER when rho >= 0.50 or conformity flip).
=============================================================================
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


@dataclass
class BlackboardEntry:
    """Versioned shared memory record (HEARSAY-II / ADK session.state)."""

    value: Any
    version: int
    author_role: str


class VersionedBlackboard:
    """
    Role-ACL protected shared blackboard with Optimistic Concurrency Control (OCC).
    """

    DEFAULT_NAMESPACE_ACL: Dict[str, List[str]] = {
        "astrogation": ["astrogation", "coordinator"],
        "protocol": ["protocol", "coordinator"],
        "data": ["data", "coordinator"],
        "security": ["security", "coordinator"],
    }

    def __init__(self, namespace_acl: Optional[Dict[str, List[str]]] = None) -> None:
        self.namespace_acl = namespace_acl or dict(self.DEFAULT_NAMESPACE_ACL)
        self._store: Dict[str, BlackboardEntry] = {}

    def _check_acl(self, key: str, author_role: str) -> None:
        namespace = key.split(".", 1)[0] if "." in key else ""
        if namespace in self.namespace_acl:
            if author_role not in self.namespace_acl[namespace]:
                raise PermissionError(
                    f"NAMESPACE_ACL_VIOLATION: role '{author_role}' cannot write to '{key}'."
                )

    def read(self, key: str) -> Optional[BlackboardEntry]:
        return self._store.get(key)

    def write_optimistic(
        self,
        key: str,
        value: Any,
        author_role: str,
        expected_version: int,
    ) -> BlackboardEntry:
        """
        Commit write iff expected_version matches current stored version (0 if new).
        Raises ValueError("CONCURRENCY_CONFLICT") on stale concurrent writes.
        """
        self._check_acl(key, author_role)
        current = self._store.get(key)
        curr_ver = current.version if current is not None else 0

        if expected_version != curr_ver:
            raise ValueError(
                f"CONCURRENCY_CONFLICT: key='{key}' expected_version={expected_version} "
                f"!= current_version={curr_ver}."
            )

        entry = BlackboardEntry(value=value, version=curr_ver + 1, author_role=author_role)
        self._store[key] = entry
        return entry


@dataclass
class AgentVote:
    """Calibrated agent ballot for Multi-Agent Debate quorum aggregation."""

    agent_id: str
    vote: int               # +1 or -1
    reliability_p: float    # Historical calibrated accuracy p_i in (0, 1)
    confidence_c: float     # Calibrated confidence c_i in [0, 1]
    diversity_d: float = 1.0  # Correlation discount factor d_i in (0, 1]


class DebateConsensusAggregator:
    """
    Exact Condorcet Jury Theorem evaluator, Log-Odds weighted quorum aggregator,
    and correlated echo-chamber / sycophancy flip detector.
    """

    @staticmethod
    def compute_condorcet_probability(n_voters: int, p_accuracy: float) -> float:
        """
        Compute exact Condorcet majority probability for odd jury size N:
          P_maj(N, p) = sum_{k=ceil(N/2)}^{N} C(N, k) p^k (1 - p)^(N - k)
        """
        if n_voters <= 0 or n_voters % 2 == 0:
            raise ValueError("Condorcet jury size N must be a positive odd integer.")
        majority = (n_voters // 2) + 1
        prob = 0.0
        for k in range(majority, n_voters + 1):
            prob += math.comb(n_voters, k) * (p_accuracy**k) * ((1.0 - p_accuracy) ** (n_voters - k))
        return round(prob, 6)

    @staticmethod
    def aggregate_weighted_quorum(votes: List[AgentVote]) -> Dict[str, Any]:
        """
        Compute Log-Odds reliability- & diversity-weighted quorum:
          w_i = ln(p_i / (1 - p_i)) * c_i * d_i
          y_hat = sign(sum_i w_i * y_i)
        """
        weighted_sum = 0.0
        breakdown: List[Dict[str, Any]] = []
        raw_sum = 0

        for v in votes:
            p_clamped = min(max(v.reliability_p, 1e-6), 1.0 - 1e-6)
            log_odds = math.log(p_clamped / (1.0 - p_clamped))
            w_i = log_odds * v.confidence_c * v.diversity_d
            contrib = w_i * v.vote
            weighted_sum += contrib
            raw_sum += v.vote
            breakdown.append(
                {
                    "agent_id": v.agent_id,
                    "vote": v.vote,
                    "log_odds": round(log_odds, 4),
                    "effective_weight": round(w_i, 4),
                    "contribution": round(contrib, 4),
                }
            )

        y_hat = 1 if weighted_sum > 0 else (-1 if weighted_sum < 0 else 0)
        unweighted_hat = 1 if raw_sum > 0 else (-1 if raw_sum < 0 else 0)
        return {
            "consensus_vote": y_hat,
            "weighted_score": round(weighted_sum, 4),
            "unweighted_majority": unweighted_hat,
            "rescued_specialist_minority": (y_hat != unweighted_hat),
            "breakdown": breakdown,
        }

    @staticmethod
    def detect_echo_chamber(
        round1_votes: Dict[str, int],
        round2_votes: Dict[str, int],
        pairwise_rho: float,
        new_evidence_introduced: bool = False,
    ) -> Dict[str, Any]:
        """
        Flag WARNING_CORRELATED_ECHO_CHAMBER whenever:
          1. Inter-agent pairwise error correlation rho >= 0.50, OR
          2. A Round-1 minority specialist flips to match unanimous peer pressure
             in Round 2 without new external evidence.
        """
        r1_vals = list(round1_votes.values())
        r2_vals = list(round2_votes.values())

        majority_r1 = 1 if sum(r1_vals) >= 0 else -1
        flipped_agents = [
            aid
            for aid in round1_votes
            if aid in round2_votes
            and round1_votes[aid] != majority_r1
            and round2_votes[aid] == majority_r1
        ]
        conformity_collapse = (
            len(flipped_agents) > 0
            and len(set(r2_vals)) == 1
            and not new_evidence_introduced
        )
        high_corr = pairwise_rho >= 0.50
        warning = high_corr or conformity_collapse

        reasons: List[str] = []
        if high_corr:
            reasons.append(f"HIGH_PAIRWISE_CORRELATION (rho={pairwise_rho:.2f} >= 0.50)")
        if conformity_collapse:
            reasons.append(f"SYCOPHANTIC_CONFORMITY_FLIP (flipped={flipped_agents}, new_evidence=False)")

        return {
            "warning": warning,
            "status": "WARNING_CORRELATED_ECHO_CHAMBER" if warning else "DIVERSE_INDEPENDENT_QUORUM",
            "pairwise_rho": pairwise_rho,
            "conformity_collapse": conformity_collapse,
            "flipped_agents": flipped_agents,
            "reasons": reasons,
        }


if __name__ == "__main__":
    print("=" * 72)
    print("TEST 3: blackboard_debate_consensus.py — OCC Blackboard & Condorcet Math")
    print("=" * 72)

    bb = VersionedBlackboard()
    e1 = bb.write_optimistic("astrogation.p1_orbit", {"clearance_pc": 0.42}, "astrogation", expected_version=0)
    print(f"[Blackboard Write v1]: key='astrogation.p1_orbit' -> version={e1.version}, author={e1.author_role}")

    # Concurrent stale write must raise CONCURRENCY_CONFLICT
    occ_caught = False
    try:
        bb.write_optimistic("astrogation.p1_orbit", {"clearance_pc": 0.11}, "astrogation", expected_version=0)
    except ValueError as exc:
        occ_caught = "CONCURRENCY_CONFLICT" in str(exc)
        print(f"[OCC Race Caught]:     caught={occ_caught} | {exc}")

    # Cross-namespace write must raise NAMESPACE_ACL_VIOLATION
    acl_caught = False
    try:
        bb.write_optimistic("security.deadlock_lock", True, "astrogation", expected_version=0)
    except PermissionError as exc:
        acl_caught = "NAMESPACE_ACL_VIOLATION" in str(exc)
        print(f"[ACL Guard Caught]:    caught={acl_caught} | {exc}")

    # Condorcet Jury Theorem verification
    agg = DebateConsensusAggregator()
    p3 = agg.compute_condorcet_probability(3, 0.70)
    p9 = agg.compute_condorcet_probability(9, 0.70)
    print(f"\n[Condorcet Jury Theorem]: P_maj(3, 0.70) = {p3:.4f} | P_maj(9, 0.70) = {p9:.4f}")

    # Log-Odds Weighted Quorum rescuing calibrated PhysicsSpecialist (+1) vs 3 correlated clones (-1)
    votes = [
        AgentVote("GeneralistClone-1", vote=-1, reliability_p=0.58, confidence_c=0.90, diversity_d=0.40),
        AgentVote("GeneralistClone-2", vote=-1, reliability_p=0.58, confidence_c=0.90, diversity_d=0.40),
        AgentVote("GeneralistClone-3", vote=-1, reliability_p=0.58, confidence_c=0.90, diversity_d=0.40),
        AgentVote("PhysicsSpecialist", vote=+1, reliability_p=0.92, confidence_c=0.95, diversity_d=1.00),
    ]
    quorum = agg.aggregate_weighted_quorum(votes)
    print(f"\n[Log-Odds Weighted Quorum]: unweighted={quorum['unweighted_majority']:+d} -> "
          f"weighted={quorum['consensus_vote']:+d} (score={quorum['weighted_score']:+.4f}, "
          f"rescued_minority={quorum['rescued_specialist_minority']})")

    # Echo-Chamber & Sycophantic Conformity Flip detection
    echo = agg.detect_echo_chamber(
        round1_votes={"Clone-1": -1, "Clone-2": -1, "Clone-3": -1, "PhysicsSpecialist": +1},
        round2_votes={"Clone-1": -1, "Clone-2": -1, "Clone-3": -1, "PhysicsSpecialist": -1},
        pairwise_rho=0.72,
        new_evidence_introduced=False,
    )
    print(f"[Echo-Chamber Audit]:  status={echo['status']} | reasons={echo['reasons']}")

    assert occ_caught is True and acl_caught is True
    assert abs(p3 - 0.784) < 1e-6 and abs(p9 - 0.901191) < 1e-4
    assert quorum["consensus_vote"] == +1 and quorum["rescued_specialist_minority"] is True
    assert echo["warning"] is True and echo["conformity_collapse"] is True
    print("✓ blackboard_debate_consensus.py unit tests PASSED successfully.")
