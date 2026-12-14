"""
=============================================================================
USSE NOOSPHERE — STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-11-M31)
Mission 11 — Part 4: Security & Ethics Sentinel Deliverable (Ship Anomaly 11)
File: deadlock_byzantine_sentinel.py

Implements:
  1. WaitForGraphMonitor:
       - Exact O(|V| + |E_W|) 3-Color Depth-First Search (WHITE=0, GRAY=1,
         BLACK=2) extracting minimal circular-wait cycle [v, ..., u, v] on
         GRAY back-edges while accepting valid BLACK diamond-DAG joins with
         zero false positives.
  2. SupervisorDeadlockArbiter:
       - Deterministically resolves detected cycles by pre-empting the
         waiting edge with the lowest priority score (lexicographic tie-break),
         verifying full cycle clearance.
  3. ByzantineSwarmFirewall:
       - Quarantines rogue worker telemetry outliers using robust Median
         Absolute Deviation (MAD) modified z-score:
           z_MAD(x_i) = 0.6745 * |x_i - median(x)| / MAD(x) > tau_z (3.5)
       - Enforces Swarm Token Budget Circuit Breaker (B_swarm).
=============================================================================
"""

from __future__ import annotations

import statistics
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


WHITE, GRAY, BLACK = 0, 1, 2


@dataclass
class WaitEdge:
    """Directed blocking dependency (waiter -> target) inside Wait-For Graph G_W."""

    waiter: str
    target: str
    priority: int        # Higher value = higher mission priority
    reason: str = ""


class WaitForGraphMonitor:
    """
    Live Wait-For Digraph G_W = (V, E_W) with O(|V| + |E_W|) 3-Color DFS
    deadlock cycle extraction.
    """

    def __init__(self) -> None:
        self.adj: Dict[str, List[WaitEdge]] = {}
        self.nodes: set = set()

    def add_wait_edge(
        self, waiter: str, target: str, priority: int = 5, reason: str = ""
    ) -> None:
        self.nodes.add(waiter)
        self.nodes.add(target)
        self.adj.setdefault(waiter, []).append(
            WaitEdge(waiter=waiter, target=target, priority=priority, reason=reason)
        )

    def remove_wait_edge(self, waiter: str, target: str) -> bool:
        edges = self.adj.get(waiter, [])
        for i, e in enumerate(edges):
            if e.target == target:
                edges.pop(i)
                return True
        return False

    def get_edge(self, waiter: str, target: str) -> Optional[WaitEdge]:
        for e in self.adj.get(waiter, []):
            if e.target == target:
                return e
        return None

    def detect_cycle(self) -> Optional[List[str]]:
        """
        Run 3-Color DFS (WHITE=0, GRAY=1, BLACK=2) in O(|V| + |E_W|).
        Returns minimal cycle [v, ..., u, v] iff an edge u -> v hits a GRAY ancestor.
        Valid diamond-DAG cross/forward edges into BLACK nodes return None.
        """
        color: Dict[str, int] = {n: WHITE for n in sorted(self.nodes)}
        stack: List[str] = []
        pos_in_stack: Dict[str, int] = {}

        def _dfs(u: str) -> Optional[List[str]]:
            color[u] = GRAY
            pos_in_stack[u] = len(stack)
            stack.append(u)

            for edge in self.adj.get(u, []):
                v = edge.target
                if color.get(v, WHITE) == GRAY:
                    # Back-edge to active ancestor -> exact minimal deadlock cycle
                    start_idx = pos_in_stack[v]
                    return stack[start_idx:] + [v]
                if color.get(v, WHITE) == WHITE:
                    found = _dfs(v)
                    if found is not None:
                        return found

            stack.pop()
            del pos_in_stack[u]
            color[u] = BLACK
            return None

        for node in sorted(self.nodes):
            if color[node] == WHITE:
                cyc = _dfs(node)
                if cyc is not None:
                    return cyc
        return None


class SupervisorDeadlockArbiter:
    """
    Deterministically breaks circular-wait deadlocks by pre-empting the
    lowest-priority edge inside the detected cycle (lexicographic tie-breaking).
    """

    def resolve_deadlock(self, monitor: WaitForGraphMonitor) -> Dict[str, Any]:
        preempted: List[Dict[str, Any]] = []
        detected_cycles: List[List[str]] = []

        while True:
            cycle = monitor.detect_cycle()
            if cycle is None:
                break
            detected_cycles.append(cycle)

            # Collect all directed edges belonging to this minimal cycle
            cycle_edges: List[WaitEdge] = []
            for i in range(len(cycle) - 1):
                e = monitor.get_edge(cycle[i], cycle[i + 1])
                if e is not None:
                    cycle_edges.append(e)

            # Lowest priority first, deterministic lexicographic tie-break on (priority, waiter, target)
            victim = min(cycle_edges, key=lambda e: (e.priority, e.waiter, e.target))
            monitor.remove_wait_edge(victim.waiter, victim.target)
            preempted.append(
                {
                    "waiter": victim.waiter,
                    "target": victim.target,
                    "priority": victim.priority,
                    "reason": victim.reason,
                }
            )

        return {
            "deadlock_detected": len(detected_cycles) > 0,
            "cycles_found": detected_cycles,
            "preempted_edges": preempted,
            "acyclic_verified": monitor.detect_cycle() is None,
        }


class ByzantineSwarmFirewall:
    """
    Robust MAD modified z-score outlier quarantine + Swarm Token Budget Circuit Breaker.
    """

    def __init__(self, tau_z: float = 3.5, b_swarm_tokens: int = 8000) -> None:
        self.tau_z = tau_z
        self.b_swarm_tokens = b_swarm_tokens
        self.cumulative_tokens = 0

    def quarantine_mad_outliers(
        self, worker_readings: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Flag rogue telemetry workers where:
          z_MAD(x_i) = 0.6745 * |x_i - median(x)| / MAD(x) > tau_z
        """
        values = list(worker_readings.values())
        med = statistics.median(values)
        abs_devs = [abs(x - med) for x in values]
        mad = statistics.median(abs_devs)

        z_scores: Dict[str, float] = {}
        quarantined: List[str] = []
        accepted: Dict[str, float] = {}

        for wid, val in worker_readings.items():
            if mad == 0.0:
                # Zero-MAD edge case: majority agrees identically; any significant deviation is infinite z
                z = 0.0 if abs(val - med) < 1e-9 else 99.0
            else:
                z = 0.6745 * abs(val - med) / mad
            z_scores[wid] = round(z, 4)
            if z > self.tau_z:
                quarantined.append(wid)
            else:
                accepted[wid] = val

        return {
            "median": round(med, 4),
            "mad": round(mad, 4),
            "z_scores": z_scores,
            "quarantined_workers": quarantined,
            "accepted_readings": accepted,
        }

    def check_swarm_token_budget(self, delta_tokens: int) -> Dict[str, Any]:
        projected = self.cumulative_tokens + int(delta_tokens)
        if projected > self.b_swarm_tokens:
            return {
                "halt": True,
                "verdict": "SWARM_TOKEN_CIRCUIT_BREAKER",
                "projected_tokens": projected,
                "budget_limit": self.b_swarm_tokens,
            }
        self.cumulative_tokens = projected
        return {
            "halt": False,
            "verdict": "WITHIN_SWARM_BUDGET",
            "projected_tokens": projected,
            "budget_limit": self.b_swarm_tokens,
        }


if __name__ == "__main__":
    print("=" * 72)
    print("TEST 4: deadlock_byzantine_sentinel.py — 3-Color DFS & MAD Firewall")
    print("=" * 72)

    # 1. Valid Diamond DAG (A -> B -> D, A -> C -> D) must NOT trigger false positive
    diamond = WaitForGraphMonitor()
    diamond.add_wait_edge("Coordinator", "Astrogation", priority=9)
    diamond.add_wait_edge("Coordinator", "Spectroscopy", priority=8)
    diamond.add_wait_edge("Astrogation", "Blackboard", priority=7)
    diamond.add_wait_edge("Spectroscopy", "Blackboard", priority=7)
    diamond_cycle = diamond.detect_cycle()
    print(f"[Diamond DAG Check (BLACK Join)]: cycle={diamond_cycle} (False Positives = 0)")

    # 2. Ship Anomaly 11: 3-way circular wait (Astrogation -> ProtocolValidator -> PayloadBuilder -> Astrogation)
    anomaly = WaitForGraphMonitor()
    anomaly.add_wait_edge("Astrogation", "ProtocolValidator", priority=9, reason="Orbital schema clearance")
    anomaly.add_wait_edge("ProtocolValidator", "PayloadBuilder", priority=6, reason="Coordinate frame")
    anomaly.add_wait_edge("PayloadBuilder", "Astrogation", priority=3, reason="Epoch header (lowest priority)")

    arbiter = SupervisorDeadlockArbiter()
    res_arb = arbiter.resolve_deadlock(anomaly)
    print(f"\n[Ship Anomaly 11 — 3-Color DFS Deadlock Resolution]:")
    print(f"  * Detected Cycle:   {res_arb['cycles_found'][0]}")
    print(f"  * Pre-empted Edge:  {res_arb['preempted_edges'][0]}")
    print(f"  * Acyclic Verified: {res_arb['acyclic_verified']}")

    # 3. Byzantine MAD Outlier Quarantine + Swarm Token Circuit Breaker
    fw = ByzantineSwarmFirewall(tau_z=3.5, b_swarm_tokens=5000)
    readings = {
        "Sensor-A": 0.42,
        "Sensor-B": 0.43,
        "Sensor-C": 0.41,
        "Sensor-D": 0.42,
        "Sensor-E": 0.44,
        "Rogue-Byzantine-X": 9.85,  # Spoofed P1/P2 periapsis clearance
    }
    mad_res = fw.quarantine_mad_outliers(readings)
    print(f"\n[Byzantine MAD Quarantine (tau_z=3.5)]:")
    print(f"  * Median={mad_res['median']} | MAD={mad_res['mad']} | Z-scores={mad_res['z_scores']}")
    print(f"  * Quarantined Rogue Workers: {mad_res['quarantined_workers']}")

    tok_ok = fw.check_swarm_token_budget(3200)
    tok_halt = fw.check_swarm_token_budget(2400)
    print(f"[Swarm Token Circuit Breaker]: step1={tok_ok['verdict']} ({tok_ok['projected_tokens']}) | "
          f"step2={tok_halt['verdict']} ({tok_halt['projected_tokens']} > {tok_halt['budget_limit']})")

    assert diamond_cycle is None
    assert res_arb["deadlock_detected"] is True and res_arb["acyclic_verified"] is True
    assert res_arb["preempted_edges"][0]["waiter"] == "PayloadBuilder"
    assert mad_res["quarantined_workers"] == ["Rogue-Byzantine-X"]
    assert tok_ok["halt"] is False and tok_halt["halt"] is True
    print("✓ deadlock_byzantine_sentinel.py unit tests PASSED successfully.")
