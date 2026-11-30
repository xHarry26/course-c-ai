#!/usr/bin/env python3
"""
Alias / Compatibility Redirect for sandbox_guardian.py
"""
from sandbox_guardian import (
    ASTSandboxGuard,
    AMemGuardSanitizer,
    run_security_sentinel_test,
)

# Compatibility alias for earlier naming
ASTSecurityInspector = ASTSandboxGuard
AMemGuardDefense = AMemGuardSanitizer
run_security_guard_test = run_security_sentinel_test

if __name__ == "__main__":
    run_security_sentinel_test()
