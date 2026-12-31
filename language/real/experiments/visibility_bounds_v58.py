#!/usr/bin/env python3
"""Exact-arithmetic check of the MQR 5.8 visibility bounds (2026-12-31 note).

Recomputes the recorded Proposition A / Proposition B numbers of
research/mqr_58_question_directed_access_20261129.md ("Endogenous visibility") using only Fraction.
"""
from __future__ import annotations

import json
from fractions import Fraction

F = Fraction
THRESHOLD = F(8, 100)
WORLD_LOW = (F(5, 100), F(8, 10))    # (p, q): retirement-optimal
WORLD_HIGH = (F(20, 100), F(2, 10))  # (p, q): preservation-optimal
PAIRED_TABLE = (F(35, 1000), F(5, 1000), F(5, 1000), F(955, 1000))  # 11, 10, 01, 00
CONDITIONAL = ((F(5, 100), (F(70, 100), F(10, 100), F(10, 100), F(10, 100))),
               (F(20, 100), (F(175, 1000), F(25, 1000), F(25, 1000), F(775, 1000))))
INTERVALS = {"q_in_0_1": (F(0), F(1)), "q_in_1_2_to_4_5": (F(1, 2), F(4, 5)),
             "q_in_0_to_4_5": (F(0), F(4, 5))}

def identified_interval(r: F, q_low: F, q_high: F):
    """Proposition A: sharp set of p with p*q = r for some q in [q_low, q_high]."""
    if not (0 <= r <= q_high <= 1 and 0 <= q_low <= q_high):
        raise ValueError("outside the frozen model: need 0 <= r <= q_high <= 1")
    if r == 0:
        return (F(0), F(1) if q_low == 0 else F(0))
    return (r / q_high, F(1) if q_low == 0 else min(F(1), r / q_low))

def iv(*args):
    return [str(x) for x in identified_interval(*args)]

def worst_error(preserve_probability: F) -> F:
    """Worst-world error of a passive rule that preserves with probability a."""
    return max(preserve_probability, 1 - preserve_probability)

def paired_lower_endpoint(table) -> F:
    """Proposition B: m = P(X=1 or Y=1) is the sharp lower endpoint; upper is 1."""
    return table[0] + table[1] + table[2]

def conditional_cell_masses(p: F, table):
    """Proposition B construction: conditional law on (11, 10, 01, 00) given Z=1."""
    m = paired_lower_endpoint(table)
    if p < m or p > 1:
        raise ValueError("p < m: union positivity forbids any conditional law")
    return (table[0] / p, table[1] / p, table[2] / p, 1 - m / p)

def reconstruct(p: F, cells):
    """Observable four-cell law implied by (p, conditional law); Z=0 lands in cell 00."""
    return (p * cells[0], p * cells[1], p * cells[2], p * cells[3] + 1 - p)

def conditional_covariance(cells) -> F:
    return cells[0] - (cells[0] + cells[1]) * (cells[0] + cells[2])

def build_results() -> dict:
    r = WORLD_LOW[0] * WORLD_LOW[1]
    table = PAIRED_TABLE
    m = paired_lower_endpoint(table)
    worlds = [{"p": str(p), "q": str(q), "passive_law": str(p * q),
               "action_at_threshold": "preserve" if p > THRESHOLD else "retire"}
              for p, q in (WORLD_LOW, WORLD_HIGH)]
    rx, ry = table[0] + table[1], table[0] + table[2]
    p_ci = rx * ry / table[0]
    q_ci = rx / p_ci
    ci_cells = (q_ci ** 2, q_ci * (1 - q_ci), (1 - q_ci) * q_ci, (1 - q_ci) ** 2)
    return {
        "proposition_A": {
            "shared_passive_law": str(r),
            "threshold": str(THRESHOLD),
            "worlds": worlds,
            "identified_interval": {
                **{key: iv(r, *qq) for key, qq in INTERVALS.items()},
                "r_0_q_low_0": iv(F(0), F(0), F(1)),
                "r_0_q_low_positive": iv(F(0), F(1, 2), F(1)),
            },
            "passive_rule_min_worst_error": str(min(worst_error(F(k, 100)) for k in range(101))),
        },
        "proposition_B": {
            "table_11_10_01_00": [str(x) for x in table],
            "m": str(m),
            "identified_set": [str(m), "1"],
            "frozen_worlds": {
                f"p={p}": {"conditional": [str(x) for x in cells],
                           "reconstructs_table": reconstruct(p, cells) == table,
                           "conditional_covariance": str(conditional_covariance(cells))}
                for p, cells in CONDITIONAL
            },
            "conditional_independence_inversion": {
                "p": str(p_ci), "q_x": str(q_ci), "q_y": str(ry / p_ci),
                "reproduces_table": reconstruct(p_ci, ci_cells) == table,
                "p_ge_m": p_ci >= m,
            },
            "renewed_access_cross_time": {
                "p=1/20": str(r * r / WORLD_LOW[0]), "p=1/5": str(r * r / WORLD_HIGH[0])},
            "shared_gate_alias_pa": str(r),
        },
    }

if __name__ == "__main__":
    print(json.dumps(build_results(), indent=2))
