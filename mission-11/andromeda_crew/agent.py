"""
=============================================================================
MISSION 11 — PART 5 REFERENCE SHOWCASE (TRACK A: GOOGLE ADK 2.0)
File: andromeda_crew/agent.py

Reference Google ADK 2.0 multi-agent crew demonstrating:
  - AndromedaNexusCoordinator (LlmAgent) wrapping AstrogationSpecialist and
    SafetyCritic as AgentTool subroutines (stack-disciplined isolation)
  - Deterministic Python verification helper matching ADK 2.0 @node design
  - Launch locally with: `adk web` from `week-11/05_mission/`
=============================================================================
"""

from __future__ import annotations

from typing import Any, Dict


def verify_orbital_clearance(periapsis_pc: float, threshold_pc: float = 0.35) -> Dict[str, Any]:
    """Deterministic orbital clearance verifier (zero LLM cost)."""
    safe = periapsis_pc >= threshold_pc
    return {
        "periapsis_pc": periapsis_pc,
        "threshold_pc": threshold_pc,
        "clearance_safe": safe,
        "status": "CLEARANCE_NOMINAL" if safe else "TIDAL_HAZARD_ABORT",
    }


def build_andromeda_adk_crew() -> Any:
    """
    Instantiate the Google ADK 2.0 AndromedaNexusCoordinator if google-adk
    is installed; otherwise return a declarative Agent Spec dictionary.
    """
    try:
        from google.adk.agents import LlmAgent  # type: ignore
        from google.adk.tools import AgentTool  # type: ignore

        astrogation_specialist = LlmAgent(
            name="AstrogationSpecialist",
            model="gemini-2.5-flash",
            instruction=(
                "Compute P1/P2 apsidal clearance around M31* (1.4e8 M_sun) in Sector SEC-11-M31. "
                "Always call verify_orbital_clearance before reporting."
            ),
            tools=[verify_orbital_clearance],
            output_key="astrogation_clearance",
        )

        safety_critic = LlmAgent(
            name="SafetyCritic",
            model="gemini-2.5-flash",
            instruction=(
                "Audit {astrogation_clearance} for circular-wait dependencies, "
                "unverified claims, or Byzantine outliers."
            ),
            output_key="safety_verdict",
        )

        root_agent = LlmAgent(
            name="AndromedaNexusCoordinator",
            model="gemini-2.5-flash",
            instruction=(
                "Coordinate Squadron Wallace's navigation across Andromeda's Double Nucleus (P1/P2). "
                "Invoke AstrogationSpecialist first, then SafetyCritic via AgentTool subroutines."
            ),
            tools=[
                AgentTool(agent=astrogation_specialist),
                AgentTool(agent=safety_critic),
            ],
        )
        return root_agent
    except ImportError:
        return {
            "framework": "google-adk-2.0",
            "root_agent": "AndromedaNexusCoordinator",
            "delegation_mode": "AgentTool (SUBROUTINE_TOOL)",
            "sub_tools": ["AstrogationSpecialist", "SafetyCritic", "verify_orbital_clearance"],
            "note": "Install `google-adk` and set GOOGLE_API_KEY to launch `adk web`.",
        }


root_agent = build_andromeda_adk_crew()
