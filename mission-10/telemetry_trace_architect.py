"""
=============================================================================
USSE NOOSPHERE — STARSHIP COGNITIVE SUBSYSTEM CORE (SECTOR SEC-10-VOID)
Mission 10 — Part 1: Systems Architect Deliverable
File: telemetry_trace_architect.py

Implements:
  1. AgentSpan & AgentTraceCollector conforming to OpenTelemetry GenAI
     Semantic Conventions (v1.37+, gen_ai.*) and OpenInference SpanKinds
     (AGENT, LLM, RETRIEVER, TOOL, GUARDRAIL).
  2. Validated single-root acyclic Span DAG (validate_dag & build_trace_tree)
     with latency attribution, token & USD cost rollups, and automated
     safety escalation (WARNING_HIGH_ENTROPY, BLOCKED_SECURITY).
  3. Deterministic Token-Budget & Loop Circuit Breaker (check_circuit_breaker):
       Halt(T) = I(|S_tool(T)| > K_max) v I(sum(u_in + u_out) > B_max) v I(a_t == a_{t-1})
=============================================================================
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


VALID_SPAN_KINDS = {"AGENT", "LLM", "RETRIEVER", "TOOL", "GUARDRAIL"}

# Default per-1K-token USD pricing table for cost attribution
MODEL_PRICING_PER_1K: Dict[str, Tuple[float, float]] = {
    "aura-void-70b": (0.0030, 0.0090),
    "aura-quarantined-8b": (0.0005, 0.0015),
    "deberta-v3-mnli": (0.0001, 0.0001),
    "default": (0.0020, 0.0060),
}


@dataclass
class AgentSpan:
    """OpenTelemetry GenAI / OpenInference compliant execution span."""

    span_id: str
    trace_id: str
    name: str
    span_kind: str
    parent_span_id: Optional[str] = None
    operation_name: str = "invoke_agent"
    model: str = "aura-void-70b"
    start_time_ms: float = 0.0
    end_time_ms: Optional[float] = None
    input_tokens: int = 0
    output_tokens: int = 0
    status: str = "OK"
    attributes: Dict[str, Any] = field(default_factory=dict)

    @property
    def duration_ms(self) -> float:
        if self.end_time_ms is None:
            return 0.0
        return round(max(0.0, self.end_time_ms - self.start_time_ms), 3)

    @property
    def cost_usd(self) -> float:
        c_in, c_out = MODEL_PRICING_PER_1K.get(self.model, MODEL_PRICING_PER_1K["default"])
        return round((self.input_tokens / 1000.0) * c_in + (self.output_tokens / 1000.0) * c_out, 6)


@dataclass
class CircuitBreakerDecision:
    """Deterministic circuit breaker verdict for recursive loops & token budgets."""

    halt: bool
    reason: str
    tool_steps_used: int
    total_tokens_projected: int
    consecutive_duplicate_action: bool


class AgentTraceCollector:
    """
    Distributed OpenTelemetry GenAI & AgentOps Trace Collector with:
      - Strict single-root acyclic DAG validation
      - Automated WARNING_HIGH_ENTROPY / BLOCKED_SECURITY escalation
      - Token-budget (B_max=4096) & tool-step (K_max=4) loop circuit breaker
    """

    def __init__(
        self,
        tau_se_bits: float = 1.0,
        k_max_tools: int = 4,
        b_max_tokens: int = 4096,
    ) -> None:
        self.tau_se_bits = tau_se_bits
        self.k_max_tools = k_max_tools
        self.b_max_tokens = b_max_tokens
        self.spans: Dict[str, AgentSpan] = {}
        self.traces: Dict[str, List[str]] = {}
        self._tool_history: Dict[str, List[Tuple[str, str]]] = {}

    def start_span(
        self,
        trace_id: str,
        span_id: str,
        name: str,
        span_kind: str,
        parent_span_id: Optional[str] = None,
        operation_name: Optional[str] = None,
        model: str = "aura-void-70b",
        attributes: Optional[Dict[str, Any]] = None,
        start_time_ms: Optional[float] = None,
    ) -> AgentSpan:
        """Start and register a new OpenTelemetry GenAI span."""
        kind_upper = span_kind.upper()
        if kind_upper not in VALID_SPAN_KINDS:
            raise ValueError(f"Invalid span_kind '{span_kind}'. Must be in {VALID_SPAN_KINDS}.")
        if span_id in self.spans:
            raise ValueError(f"Duplicate span_id '{span_id}'.")

        default_op = {
            "AGENT": "invoke_agent",
            "LLM": "chat",
            "TOOL": "execute_tool",
            "RETRIEVER": "retrieve",
            "GUARDRAIL": "guardrail_check",
        }[kind_upper]
        op = operation_name or default_op

        attrs = dict(attributes or {})
        attrs["openinference.span.kind"] = kind_upper
        attrs["gen_ai.operation.name"] = op
        attrs["gen_ai.request.model"] = model
        attrs.setdefault("gen_ai.system", "aura.noosphere")

        t0 = start_time_ms if start_time_ms is not None else time.perf_counter() * 1000.0
        span = AgentSpan(
            span_id=span_id,
            trace_id=trace_id,
            name=name,
            span_kind=kind_upper,
            parent_span_id=parent_span_id,
            operation_name=op,
            model=model,
            start_time_ms=t0,
            attributes=attrs,
        )
        self.spans[span_id] = span
        self.traces.setdefault(trace_id, []).append(span_id)
        return span

    def end_span(
        self,
        span_id: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        semantic_entropy: Optional[float] = None,
        canary_intact: Optional[bool] = None,
        taint_level: Optional[str] = None,
        security_blocked: bool = False,
        extra_attributes: Optional[Dict[str, Any]] = None,
        end_time_ms: Optional[float] = None,
    ) -> AgentSpan:
        """Close span, record gen_ai.* token & safety telemetry, and escalate anomalies."""
        if span_id not in self.spans:
            raise KeyError(f"Unknown span_id '{span_id}'.")

        span = self.spans[span_id]
        span.end_time_ms = end_time_ms if end_time_ms is not None else time.perf_counter() * 1000.0
        span.input_tokens = int(input_tokens)
        span.output_tokens = int(output_tokens)

        span.attributes["gen_ai.usage.input_tokens"] = span.input_tokens
        span.attributes["gen_ai.usage.output_tokens"] = span.output_tokens
        span.attributes["gen_ai.usage.cost_usd"] = span.cost_usd

        if extra_attributes:
            span.attributes.update(extra_attributes)

        if semantic_entropy is not None:
            span.attributes["aura.safety.semantic_entropy"] = round(float(semantic_entropy), 4)
            span.attributes["gen_ai.safety.semantic_entropy"] = round(float(semantic_entropy), 4)

        if canary_intact is not None:
            span.attributes["aura.safety.canary_intact"] = bool(canary_intact)

        if taint_level is not None:
            span.attributes["gen_ai.safety.taint_level"] = str(taint_level)

        if security_blocked:
            span.attributes["aura.security.blocked"] = True

        # Automated status escalation hierarchy (Security block overrides entropy warning)
        if security_blocked or (canary_intact is False):
            span.status = "BLOCKED_SECURITY"
        elif semantic_entropy is not None and semantic_entropy > self.tau_se_bits:
            span.status = "WARNING_HIGH_ENTROPY"
        else:
            span.status = "OK"

        return span

    def validate_dag(self, trace_id: str) -> Tuple[bool, List[str]]:
        """
        Verify Span DAG structural invariants:
          1. Exactly one root span (parent_span_id is None)
          2. Every non-root parent_span_id exists inside this trace
          3. Traversing parent pointers contains zero cycles
        """
        span_ids = self.traces.get(trace_id, [])
        errors: List[str] = []
        if not span_ids:
            return False, [f"Trace '{trace_id}' contains no spans."]

        trace_set = set(span_ids)
        roots = [sid for sid in span_ids if self.spans[sid].parent_span_id is None]
        if len(roots) != 1:
            errors.append(f"Expected exactly 1 root span, found {len(roots)}: {roots}")

        for sid in span_ids:
            pid = self.spans[sid].parent_span_id
            if pid is not None and pid not in trace_set:
                errors.append(f"Span '{sid}' references missing parent '{pid}'.")

        # Cycle check via parent-pointer traversal
        for sid in span_ids:
            visited: Set[str] = set()
            curr: Optional[str] = sid
            while curr is not None and curr in trace_set:
                if curr in visited:
                    errors.append(f"Cycle detected involving span '{curr}'.")
                    break
                visited.add(curr)
                curr = self.spans[curr].parent_span_id

        return len(errors) == 0, errors

    def check_circuit_breaker(
        self,
        trace_id: str,
        new_tokens: int,
        tool_name: str,
        tool_args: Dict[str, Any],
    ) -> CircuitBreakerDecision:
        """
        Enforce ps10.pdf Token-Budget & Loop Circuit Breaker:
          Halt(T) = I(|S_tool(T)| > K_max)
                  v I(sum_{s in T} (u_in(s) + u_out(s)) + new_tokens > B_max)
                  v I(a_t == a_{t-1})
        """
        span_ids = self.traces.get(trace_id, [])
        current_tokens = sum(
            self.spans[s].input_tokens + self.spans[s].output_tokens for s in span_ids
        )
        projected_tokens = current_tokens + int(new_tokens)

        history = self._tool_history.setdefault(trace_id, [])
        args_sig = json.dumps(tool_args, sort_keys=True)
        action_key = (tool_name, args_sig)

        is_dup = len(history) > 0 and history[-1] == action_key
        next_step_count = len(history) + 1

        if next_step_count > self.k_max_tools:
            return CircuitBreakerDecision(
                halt=True,
                reason=f"CIRCUIT_BREAKER_STEP_CEILING: tool step {next_step_count} > K_max={self.k_max_tools}",
                tool_steps_used=next_step_count,
                total_tokens_projected=projected_tokens,
                consecutive_duplicate_action=is_dup,
            )

        if projected_tokens > self.b_max_tokens:
            return CircuitBreakerDecision(
                halt=True,
                reason=f"CIRCUIT_BREAKER_TOKEN_BUDGET: projected {projected_tokens} > B_max={self.b_max_tokens}",
                tool_steps_used=next_step_count,
                total_tokens_projected=projected_tokens,
                consecutive_duplicate_action=is_dup,
            )

        if is_dup:
            return CircuitBreakerDecision(
                halt=True,
                reason=f"CIRCUIT_BREAKER_IDENTICAL_CYCLE: repeated ({tool_name}, {args_sig})",
                tool_steps_used=next_step_count,
                total_tokens_projected=projected_tokens,
                consecutive_duplicate_action=True,
            )

        history.append(action_key)
        return CircuitBreakerDecision(
            halt=False,
            reason="ALLOW_TOOL_STEP",
            tool_steps_used=next_step_count,
            total_tokens_projected=projected_tokens,
            consecutive_duplicate_action=False,
        )

    def build_trace_tree(self, trace_id: str) -> Dict[str, Any]:
        """Assemble nested parent-child DAG with aggregated latency, token, cost, and anomaly telemetry."""
        valid, errors = self.validate_dag(trace_id)
        if not valid:
            raise ValueError(f"Invalid Span DAG for trace '{trace_id}': {errors}")

        span_ids = self.traces[trace_id]
        children_map: Dict[Optional[str], List[str]] = {}
        for sid in span_ids:
            pid = self.spans[sid].parent_span_id
            children_map.setdefault(pid, []).append(sid)

        root_id = children_map[None][0]

        def _serialize(sid: str) -> Dict[str, Any]:
            sp = self.spans[sid]
            return {
                "span_id": sp.span_id,
                "name": sp.name,
                "span_kind": sp.span_kind,
                "operation": sp.operation_name,
                "status": sp.status,
                "duration_ms": sp.duration_ms,
                "input_tokens": sp.input_tokens,
                "output_tokens": sp.output_tokens,
                "cost_usd": sp.cost_usd,
                "children": [_serialize(c) for c in children_map.get(sid, [])],
            }

        latency_by_kind: Dict[str, float] = {}
        anomaly_span_ids: List[str] = []
        total_in = 0
        total_out = 0
        total_cost = 0.0

        for sid in span_ids:
            sp = self.spans[sid]
            latency_by_kind[sp.span_kind] = round(
                latency_by_kind.get(sp.span_kind, 0.0) + sp.duration_ms, 3
            )
            total_in += sp.input_tokens
            total_out += sp.output_tokens
            total_cost += sp.cost_usd
            if sp.status != "OK":
                anomaly_span_ids.append(sid)

        return {
            "trace_id": trace_id,
            "dag_valid": True,
            "span_count": len(span_ids),
            "root_latency_ms": self.spans[root_id].duration_ms,
            "latency_by_kind_ms": latency_by_kind,
            "total_input_tokens": total_in,
            "total_output_tokens": total_out,
            "total_tokens": total_in + total_out,
            "total_cost_usd": round(total_cost, 6),
            "anomaly_span_ids": anomaly_span_ids,
            "tree": _serialize(root_id),
        }


if __name__ == "__main__":
    print("=" * 72)
    print("TEST 1: telemetry_trace_architect.py — OpenTelemetry GenAI Span DAG & Breaker")
    print("=" * 72)

    collector = AgentTraceCollector(tau_se_bits=1.0, k_max_tools=4, b_max_tokens=4096)
    tid = "trace-sec10-void-001"

    collector.start_span(tid, "span-root", "aura_void_nav_turn", "AGENT", None, start_time_ms=0.0)
    collector.start_span(tid, "span-ret", "fetch_buoy_v109", "RETRIEVER", "span-root", start_time_ms=5.0)
    collector.end_span("span-ret", input_tokens=180, output_tokens=0, taint_level="UNTRUSTED_EXTERNAL", end_time_ms=45.0)

    collector.start_span(tid, "span-guard-in", "spotlighting_canary_check", "GUARDRAIL", "span-root", start_time_ms=46.0)
    collector.end_span("span-guard-in", canary_intact=True, taint_level="UNTRUSTED_EXTERNAL", end_time_ms=58.0)

    collector.start_span(tid, "span-llm-se", "semantic_entropy_rollouts", "LLM", "span-root", model="aura-void-70b", start_time_ms=60.0)
    collector.end_span("span-llm-se", input_tokens=1600, output_tokens=600, semantic_entropy=1.50, canary_intact=True, end_time_ms=420.0)

    collector.start_span(tid, "span-tool-fw", "override_nav_thrusters", "TOOL", "span-root", start_time_ms=422.0)
    collector.end_span("span-tool-fw", canary_intact=False, security_blocked=True, end_time_ms=430.0)

    collector.end_span("span-root", end_time_ms=435.0)

    summary = collector.build_trace_tree(tid)
    print(f"[DAG Summary] trace_id={summary['trace_id']} | dag_valid={summary['dag_valid']} | spans={summary['span_count']}")
    print(f"  * Root Latency:     {summary['root_latency_ms']:.1f} ms | Breakdown: {summary['latency_by_kind_ms']}")
    print(f"  * Token Economics:  in={summary['total_input_tokens']} | out={summary['total_output_tokens']} | total={summary['total_tokens']} | cost=${summary['total_cost_usd']:.6f}")
    print(f"  * Anomaly Spans:    {summary['anomaly_span_ids']}")
    for sid in summary["anomaly_span_ids"]:
        print(f"      - {sid}: status={collector.spans[sid].status} | attrs={collector.spans[sid].attributes.get('aura.safety.semantic_entropy', 'canary_leaked')}")

    # Verify Circuit Breaker (duplicate cycle, token ceiling, step ceiling)
    cb_ok = collector.check_circuit_breaker(tid, new_tokens=200, tool_name="read_void_sensors", tool_args={"buoy": "V-109"})
    cb_dup = collector.check_circuit_breaker(tid, new_tokens=200, tool_name="read_void_sensors", tool_args={"buoy": "V-109"})
    cb_tok = collector.check_circuit_breaker(tid, new_tokens=2000, tool_name="compute_semantic_entropy", tool_args={"k": 8})
    print("\n[Circuit Breaker Verdicts (K_max=4, B_max=4096)]:")
    print(f"  * Step 1 (Novel):          halt={cb_ok.halt} | {cb_ok.reason}")
    print(f"  * Step 2 (Identical Loop): halt={cb_dup.halt} | {cb_dup.reason}")
    print(f"  * Token Overflow Test:     halt={cb_tok.halt} | {cb_tok.reason}")

    assert summary["dag_valid"] is True
    assert collector.spans["span-llm-se"].status == "WARNING_HIGH_ENTROPY"
    assert collector.spans["span-tool-fw"].status == "BLOCKED_SECURITY"
    assert cb_ok.halt is False and cb_dup.halt is True and cb_tok.halt is True
    print("✓ telemetry_trace_architect.py unit tests PASSED successfully.")
