"""
Solver package: finds the roots of the reduced polynomial.

Public API: solve(), and the SolverResult, SolutionKind and ComplexRoot
types it returns.
"""

from .solver import (
    ComplexRoot,
    SolutionKind,
    SolverResult,
    compute_discriminant,
    solve,
)

__all__ = [
    "ComplexRoot",
    "SolutionKind",
    "SolverResult",
    "compute_discriminant",
    "solve",
]
