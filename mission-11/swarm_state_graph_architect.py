"""
=============================================================================
USSE NOOSPHERE — STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-11-M31)
Mission 11 — Part 1: Systems Architect Deliverable
File: swarm_state_graph_architect.py

Implements a LangGraph / Google ADK 2.0-inspired hybrid StateGraph runtime:
  1. StateSchema & apply_reduction(): Four deterministic associative channel
     reducers (OVERWRITE, APPEND_LIST, SUM_NUMERIC, MAX_CONFIDENCE) ensuring
     collision-free parallel state merges.
  2. AgentNode & SwarmStateGraph.execute_graph(): Supports sequential edges,
     conditional routers, parallel fan-out/gather groups, and hard max_steps
     circuit breakers against runaway cycles.
  3. calculate_amdahl_speedup(): Computes sequential baseline latency T_seq,
     critical-path wall-clock latency T_crit (max over parallel workers), and
     Agentic Amdahl speedup S = T_seq / T_crit.
=============================================================================
"""

from __future__ import annotations

import copy
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


VALID_REDUCERS = {"OVERWRITE", "APPEND_LIST", "SUM_NUMERIC", "MAX_CONFIDENCE"}


@dataclass
class StateSchema:
    """Typed state channel schema mapping state keys to deterministic reducer modes."""

    channels: Dict[str, str]

    def __post_init__(self) -> None:
        for k, mode in self.channels.items():
            if mode not in VALID_REDUCERS:
                raise ValueError(f"Unsupported reducer '{mode}' for key '{k}'. Valid: {VALID_REDUCERS}")


@dataclass
class AgentNode:
    """Executable node (LLM specialist or deterministic Python verifier) in SwarmStateGraph."""

    name: str
    fn: Callable[[Dict[str, Any]], Dict[str, Any]]
    latency_ms: float
    role: str = "worker"


@dataclass
class ParallelGroup:
    """Concurrent fan-out / gather worker group."""

    group_name: str
    worker_names: List[str]
    next_node: Optional[str]


@dataclass
class GraphExecutionResult:
    """Complete execution trace, merged state, and Agentic Amdahl telemetry."""

    final_state: Dict[str, Any]
    steps_executed: int
    execution_trace: List[str]
    t_seq_ms: float
    t_crit_ms: float
    amdahl_speedup: float


class SwarmStateGraph:
    """
    Hybrid State-Graph Engine supporting sequential hops, conditional routing,
    parallel fan-out/gather groups, deterministic reducers, and max_steps bounds.
    """

    def __init__(self, schema: StateSchema) -> None:
        self.schema = schema
        self.nodes: Dict[str, AgentNode] = {}
        self.edges: Dict[str, str] = {}
        self.conditional_edges: Dict[str, Callable[[Dict[str, Any]], Optional[str]]] = {}
        self.parallel_groups: Dict[str, ParallelGroup] = {}

    def add_node(self, node: AgentNode) -> None:
        self.nodes[node.name] = node

    def add_edge(self, src: str, dst: str) -> None:
        self.edges[src] = dst

    def add_conditional_edge(
        self, src: str, router_fn: Callable[[Dict[str, Any]], Optional[str]]
    ) -> None:
        self.conditional_edges[src] = router_fn

    def add_parallel_group(
        self, group_name: str, worker_names: List[str], next_node: Optional[str]
    ) -> None:
        self.parallel_groups[group_name] = ParallelGroup(
            group_name=group_name, worker_names=worker_names, next_node=next_node
        )

    @staticmethod
    def apply_reduction(channel_mode: str, current_value: Any, update_value: Any) -> Any:
        """
        Apply associative reducer semantics:
          - OVERWRITE:      replaces value directly
          - APPEND_LIST:    concatenates lists (collision-free parallel append)
          - SUM_NUMERIC:    adds numeric deltas
          - MAX_CONFIDENCE: keeps the maximum confidence score (or tuple with higher confidence)
        """
        if channel_mode == "OVERWRITE":
            return copy.deepcopy(update_value)
        if channel_mode == "APPEND_LIST":
            base = list(current_value) if current_value is not None else []
            delta = list(update_value) if isinstance(update_value, (list, tuple)) else [update_value]
            return base + delta
        if channel_mode == "SUM_NUMERIC":
            return (current_value or 0) + update_value
        if channel_mode == "MAX_CONFIDENCE":
            if current_value is None:
                return update_value
            return max(current_value, update_value)
        raise ValueError(f"Unknown channel_mode '{channel_mode}'")

    def _merge_update(self, state: Dict[str, Any], partial_update: Dict[str, Any]) -> None:
        for key, val in partial_update.items():
            mode = self.schema.channels.get(key, "OVERWRITE")
            state[key] = self.apply_reduction(mode, state.get(key), val)

    @staticmethod
    def calculate_amdahl_speedup(t_seq_ms: float, t_crit_ms: float) -> float:
        """Compute Agentic Amdahl speedup S = T_seq / T_crit."""
        if t_crit_ms <= 0.0:
            return 1.0
        return round(t_seq_ms / t_crit_ms, 4)

    def execute_graph(
        self,
        entry_node: str,
        initial_state: Dict[str, Any],
        max_steps: int = 20,
    ) -> GraphExecutionResult:
        """
        Execute sequential, conditional, and parallel fan-out/gather transitions
        with hard max_steps circuit-breaker protection.
        """
        state = copy.deepcopy(initial_state)
        current: Optional[str] = entry_node
        trace: List[str] = []
        steps = 0
        t_seq = 0.0
        t_crit = 0.0

        while current is not None and current != "END":
            steps += 1
            if steps > max_steps:
                raise RuntimeError(
                    f"MAX_STEPS_EXCEEDED: execution surpassed max_steps={max_steps} at '{current}'."
                )

            if current in self.parallel_groups:
                pg = self.parallel_groups[current]
                snapshot = copy.deepcopy(state)  # All parallel workers read same pre-fan-out snapshot
                worker_updates: List[Tuple[str, Dict[str, Any], float]] = []

                for wname in pg.worker_names:
                    wnode = self.nodes[wname]
                    upd = wnode.fn(copy.deepcopy(snapshot))
                    worker_updates.append((wname, upd, wnode.latency_ms))

                # Deterministically reduce all parallel worker updates into shared state
                for wname, upd, lat in worker_updates:
                    self._merge_update(state, upd)
                    t_seq += lat
                branch_crit = max((lat for _, _, lat in worker_updates), default=0.0)
                t_crit += branch_crit
                trace.append(
                    f"PARALLEL[{pg.group_name}: {', '.join(pg.worker_names)}] "
                    f"(seq={sum(l for _, _, l in worker_updates):.1f}ms, crit={branch_crit:.1f}ms)"
                )
                current = pg.next_node
            else:
                node = self.nodes[current]
                upd = node.fn(copy.deepcopy(state))
                self._merge_update(state, upd)
                t_seq += node.latency_ms
                t_crit += node.latency_ms
                trace.append(f"NODE[{node.name}] ({node.latency_ms:.1f}ms)")

                if current in self.conditional_edges:
                    current = self.conditional_edges[current](state)
                else:
                    current = self.edges.get(current)

        speedup = self.calculate_amdahl_speedup(t_seq, t_crit)
        return GraphExecutionResult(
            final_state=state,
            steps_executed=steps,
            execution_trace=trace,
            t_seq_ms=round(t_seq, 2),
            t_crit_ms=round(t_crit, 2),
            amdahl_speedup=speedup,
        )


if __name__ == "__main__":
    print("=" * 72)
    print("TEST 1: swarm_state_graph_architect.py — StateGraph, Reducers & Amdahl")
    print("=" * 72)

    schema = StateSchema(
        channels={
            "mission_plan": "OVERWRITE",
            "findings": "APPEND_LIST",
            "tokens_used": "SUM_NUMERIC",
            "peak_confidence": "MAX_CONFIDENCE",
            "verified": "OVERWRITE",
        }
    )
    graph = SwarmStateGraph(schema)

    graph.add_node(AgentNode(
        "coordinator_dispatch",
        lambda s: {"mission_plan": "P1/P2 Apsidal Clearance Sweep", "tokens_used": 180},
        latency_ms=45.0,
        role="coordinator",
    ))
    graph.add_node(AgentNode(
        "astrogation_worker",
        lambda s: {"findings": ["P1 periapsis clearance: 0.42 pc"], "tokens_used": 420, "peak_confidence": 0.91},
        latency_ms=260.0,
    ))
    graph.add_node(AgentNode(
        "spectroscopy_worker",
        lambda s: {"findings": ["M31* relativistic Doppler shift nominal"], "tokens_used": 390, "peak_confidence": 0.95},
        latency_ms=240.0,
    ))
    graph.add_node(AgentNode(
        "safety_critic_worker",
        lambda s: {"findings": ["Zero circular-wait hazards detected"], "tokens_used": 310, "peak_confidence": 0.88},
        latency_ms=210.0,
    ))
    graph.add_node(AgentNode(
        "deterministic_reducer",
        lambda s: {"verified": len(s.get("findings", [])) == 3, "tokens_used": 120},
        latency_ms=35.0,
        role="verifier",
    ))

    graph.add_edge("coordinator_dispatch", "m31_fanout_group")
    graph.add_parallel_group(
        "m31_fanout_group",
        ["astrogation_worker", "spectroscopy_worker", "safety_critic_worker"],
        next_node="deterministic_reducer",
    )
    graph.add_conditional_edge(
        "deterministic_reducer",
        lambda s: "END" if s.get("verified") else "coordinator_dispatch",
    )

    res = graph.execute_graph(
        "coordinator_dispatch",
        {"findings": [], "tokens_used": 0, "peak_confidence": 0.0, "verified": False},
        max_steps=10,
    )
    print(f"[Hybrid Fan-Out/Gather Execution]: steps={res.steps_executed}")
    for step in res.execution_trace:
        print(f"  * {step}")
    print(f"  * Merged Findings (APPEND_LIST):  {len(res.final_state['findings'])} items -> {res.final_state['findings']}")
    print(f"  * Total Tokens (SUM_NUMERIC):     {res.final_state['tokens_used']}")
    print(f"  * Peak Confidence (MAX_CONF):     {res.final_state['peak_confidence']}")
    print(f"  * Agentic Amdahl Telemetry:       T_seq={res.t_seq_ms:.1f}ms | T_crit={res.t_crit_ms:.1f}ms | Speedup S(N)={res.amdahl_speedup:.4f}x")

    # Test max_steps circuit breaker on an intentional infinite cycle
    loop_graph = SwarmStateGraph(StateSchema({"count": "SUM_NUMERIC"}))
    loop_graph.add_node(AgentNode("ping", lambda s: {"count": 1}, 10.0))
    loop_graph.add_node(AgentNode("pong", lambda s: {"count": 1}, 10.0))
    loop_graph.add_edge("ping", "pong")
    loop_graph.add_edge("pong", "ping")

    breaker_tripped = False
    try:
        loop_graph.execute_graph("ping", {"count": 0}, max_steps=6)
    except RuntimeError as exc:
        breaker_tripped = "MAX_STEPS_EXCEEDED" in str(exc)
        print(f"\n[Runaway Cycle Circuit Breaker]: tripped={breaker_tripped} | {exc}")

    assert len(res.final_state["findings"]) == 3
    assert res.final_state["tokens_used"] == 1420
    assert res.final_state["peak_confidence"] == 0.95
    assert res.amdahl_speedup > 2.0
    assert breaker_tripped is True
    print("✓ swarm_state_graph_architect.py unit tests PASSED successfully.")
