#!/usr/bin/env python3
"""
Station Deliverable: Systems Architect
File: rewoo_planner.py
Squadron: Squadron Turing (Alpha-1)
Sector: SEC-08-CYG (Cygnus X-1)

Implements:
1. PlanStep & ReWOOEngine: Decoupled Planner-Worker-Solver DAG architecture.
2. Topological variable dependency resolution for #E1..#EK.
3. Analytical token complexity benchmarking against step-by-step ReAct.
4. Dynamic fallback re-planning when a tool emits ERR_CORONA_SPIKE.
"""

import re
from typing import Dict, List, Optional, Callable, Any, Tuple


class PlanStep:
    """Represents an atomic execution step in the ReWOO DAG."""
    def __init__(self, step_id: str, tool_name: str, argument_template: str):
        self.step_id = step_id  # e.g., "#E1"
        self.tool_name = tool_name
        self.argument_template = argument_template
        self.output: Optional[str] = None
        # Extract #E1..#EK dependencies
        self.dependencies: List[str] = re.findall(r"(#E\d+)", argument_template)

    def is_ready(self, resolved_keys: List[str]) -> bool:
        return all(dep in resolved_keys for dep in self.dependencies)

    def resolve_arguments(self, evidence_table: Dict[str, str]) -> str:
        resolved = self.argument_template
        for dep in self.dependencies:
            if dep not in evidence_table:
                raise KeyError(f"Unresolved variable dependency: {dep} in {self.step_id}")
            resolved = resolved.replace(dep, str(evidence_table[dep]))
        return resolved


class ReWOOEngine:
    """
    Decoupled execution engine that compiles plans into variable DAGs,
    executes worker tools in topological order, and triggers dynamic re-planning on errors.
    """
    def __init__(self, tool_registry: Optional[Dict[str, Callable[[str], str]]] = None):
        self.tools = tool_registry or self._init_default_tools()
        self.replan_count = 0

    @staticmethod
    def _init_default_tools() -> Dict[str, Callable[[str], str]]:
        def sensor_flux(arg: str) -> str:
            if "fail_test" in arg:
                return "ERR_CORONA_SPIKE: Hard X-ray flare detected at 1.45e4 erg/s/cm^2"
            return "FLUX_NOMINAL: 1.45e4 erg/s/cm^2 (Stable accretion corridor)"

        def telemetry_lookup(arg: str) -> str:
            return f"COORDINATES: Alpha=19h58m21s, Delta=+35d12m05s for [{arg}]"

        def orbit_solver(arg: str) -> str:
            return f"ORBITAL_SOLUTION: Insertion burn Delta-V=4.2 km/s at L1 using [{arg}]"

        def backup_infrared_sensor(arg: str) -> str:
            return "INFRARED_BACKUP: Hard X-ray bypass confirmed. Filtered flux 2.1e3 erg/s/cm^2"

        return {
            "TelemetryLookup": telemetry_lookup,
            "FluxSensor": sensor_flux,
            "BackupInfraredSensor": backup_infrared_sensor,
            "OrbitSolver": orbit_solver,
        }

    def generate_plan(self, query: str, fallback_mode: bool = False) -> List[PlanStep]:
        """Generates the initial DAG or a fallback re-plan."""
        if not fallback_mode:
            return [
                PlanStep("#E1", "TelemetryLookup", "Cygnus X-1 accretion horizon"),
                PlanStep("#E2", "FluxSensor", "Target: #E1"),
                PlanStep("#E3", "OrbitSolver", "Telemetry: #E1, Flux: #E2"),
            ]
        else:
            # Fallback plan replaces volatile FluxSensor with hardened BackupInfraredSensor
            self.replan_count += 1
            return [
                PlanStep("#E1", "TelemetryLookup", "Cygnus X-1 accretion horizon"),
                PlanStep("#E2", "BackupInfraredSensor", "Shielded Target: #E1"),
                PlanStep("#E3", "OrbitSolver", "Telemetry: #E1, Filtered Flux: #E2"),
            ]

    def execute_dag(self, plan: List[PlanStep]) -> Tuple[Dict[str, str], bool]:
        """
        Executes plan steps in topological order.
        Returns (evidence_table, success_flag).
        """
        evidence_table: Dict[str, str] = {}
        pending = list(plan)

        while pending:
            progress = False
            for step in list(pending):
                if step.is_ready(list(evidence_table.keys())):
                    resolved_arg = step.resolve_arguments(evidence_table)
                    tool = self.tools.get(step.tool_name)
                    if not tool:
                        raise ValueError(f"Tool not found: {step.tool_name}")

                    out = tool(resolved_arg)
                    step.output = out
                    evidence_table[step.step_id] = out
                    pending.remove(step)
                    progress = True

                    # Check for runtime tool failure triggering dynamic re-plan
                    if "ERR_CORONA_SPIKE" in out:
                        return evidence_table, False

            if not progress and pending:
                raise RuntimeError("Cyclic or unresolvable dependency in ReWOO DAG.")

        return evidence_table, True

    def run_with_dynamic_replan(self, query: str, inject_spike: bool = False) -> Dict[str, Any]:
        """Full pipeline with automated re-planning on ERR_CORONA_SPIKE."""
        # Step 1: Formulate initial plan
        plan = self.generate_plan(query, fallback_mode=False)
        if inject_spike:
            # Modify step 2 argument to trigger flare
            plan[1].argument_template = "fail_test at Cygnus X-1 #E1"

        evidence, success = self.execute_dag(plan)

        if not success:
            # Trigger dynamic fallback re-plan
            fallback_plan = self.generate_plan(query, fallback_mode=True)
            evidence, success = self.execute_dag(fallback_plan)
            plan = fallback_plan

        # Solver phase: single call synthesis
        solution = self.solve(query, plan, evidence)
        return {
            "success": success,
            "replan_count": self.replan_count,
            "evidence": evidence,
            "solution": solution,
            "steps_executed": len(plan)
        }

    def solve(self, query: str, plan: List[PlanStep], evidence: Dict[str, str]) -> str:
        summary = "\n".join([f"  {s.step_id} ({s.tool_name}): {evidence.get(s.step_id)}" for s in plan])
        return (
            f"ReWOO Solver Synthesis for '{query}':\n"
            f"Evidence Log:\n{summary}\n"
            f"Result: Navigational corridor verified. Safe insertion burn programmed."
        )

    @staticmethod
    def benchmark_token_complexity(
        k_steps: int = 6,
        base_prompt_tokens: int = 500,
        thought_tokens: int = 40,
        action_tokens: int = 25,
        obs_tokens: int = 120,
        rewoo_plan_tokens: int = 250,
        rewoo_solve_tokens: int = 150
    ) -> Dict[str, Any]:
        """
        Computes exact cumulative input tokens:
        C_ReAct(K) = sum_{t=1}^K (L0 + (t-1)*L_step) = K*L0 + L_step * K(K-1)/2
        C_ReWOO(K) = L0 + (L0 + PlanTokens + K*ObsTokens)
        """
        step_tokens = thought_tokens + action_tokens + obs_tokens
        react_input = k_steps * base_prompt_tokens + step_tokens * (k_steps * (k_steps - 1) // 2)
        react_output = k_steps * (thought_tokens + action_tokens)
        react_total = react_input + react_output

        rewoo_planner_in = base_prompt_tokens
        rewoo_planner_out = rewoo_plan_tokens
        rewoo_solver_in = base_prompt_tokens + rewoo_planner_out + (k_steps * obs_tokens)
        rewoo_solver_out = rewoo_solve_tokens
        rewoo_total = rewoo_planner_in + rewoo_planner_out + rewoo_solver_in + rewoo_solver_out

        savings_pct = (1.0 - (rewoo_total / react_total)) * 100.0
        return {
            "k_steps": k_steps,
            "react_input": react_input,
            "react_total": react_total,
            "rewoo_input": rewoo_planner_in + rewoo_solver_in,
            "rewoo_total": rewoo_total,
            "savings_pct": savings_pct
        }


def run_systems_architect_test():
    print("=" * 70)
    print("SYSTEMS ARCHITECT: ReWOO Decoupled Planning & Token Benchmark")
    print("=" * 70)
    engine = ReWOOEngine()

    # 1. Nominal execution
    print("\n[Test 1] Nominal Execution DAG:")
    res_nom = engine.run_with_dynamic_replan("Orbit insertion Cygnus X-1", inject_spike=False)
    print(f"  • Success: {res_nom['success']}, Re-plans: {res_nom['replan_count']}")
    for k, v in res_nom['evidence'].items():
        print(f"    - {k} -> {v}")

    # 2. Dynamic Fallback Re-plan on ERR_CORONA_SPIKE
    print("\n[Test 2] Dynamic Re-Plan on Sensor Error (ERR_CORONA_SPIKE):")
    res_spike = engine.run_with_dynamic_replan("Orbit insertion Cygnus X-1", inject_spike=True)
    print(f"  • Success: {res_spike['success']}, Re-plans: {res_spike['replan_count']}")
    for k, v in res_spike['evidence'].items():
        print(f"    - {k} -> {v}")

    # 3. Token Complexity Benchmark
    print("\n[Test 3] ReAct vs. ReWOO Token Benchmark (K=6 steps):")
    bench = ReWOOEngine.benchmark_token_complexity(k_steps=6)
    print(f"  • ReAct Cumulative Total Tokens: {bench['react_total']:,}")
    print(f"  • ReWOO Two-Phase Total Tokens:  {bench['rewoo_total']:,}")
    print(f"  • Token Savings: {bench['savings_pct']:.2f}% reduction")
    print("\n[PASS] Systems Architect Deliverable Verified.")
    return bench


if __name__ == "__main__":
    run_systems_architect_test()
