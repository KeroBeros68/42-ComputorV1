"""
Reducer package: turns the AST of an equation into its reduced
polynomial.

Public API: reduce() and ReductionError.
"""

from .reducer import reduce, ReductionError

__all__ = ["reduce", "ReductionError"]
