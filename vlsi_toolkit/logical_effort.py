"""CMOS VLSI Logical Effort & Elmore RC Delay Toolkit.

Implements standard Sutherland-Sproull-Harris Logical Effort path optimization
and Elmore delay computation for static CMOS combinational chains assuming
a standard 2:1 PMOS/NMOS mobility ratio (beta = 2).
"""
from dataclasses import dataclass
from typing import Iterable, List, Sequence, Tuple
import math


# Standard static CMOS library (beta = mu_n / mu_p = 2)
CMOS_GATES = {
    "INV": (1.0, 1.0),
    "NAND2": (4.0 / 3.0, 2.0),
    "NAND3": (5.0 / 3.0, 3.0),
    "NAND4": (6.0 / 3.0, 4.0),
    "NOR2": (5.0 / 3.0, 2.0),
    "NOR3": (7.0 / 3.0, 3.0),
    "NOR4": (9.0 / 3.0, 4.0),
    "MUX2": (2.0, 4.0),
}


@dataclass(frozen=True)
class GateSpec:
    name: str
    g: float  # Logical effort
    p: float  # Parasitic delay
    b: float = 1.0  # Branching effort at this gate output

    @classmethod
    def from_library(cls, gate_type: str, branching: float = 1.0) -> "GateSpec":
        key = gate_type.upper()
        if key not in CMOS_GATES:
            raise ValueError(f"Unknown gate '{gate_type}'. Available: {sorted(CMOS_GATES)}")
        if branching < 1.0:
            raise ValueError("Branching effort must be >= 1.0")
        g, p = CMOS_GATES[key]
        return cls(name=key, g=g, p=p, b=branching)


@dataclass(frozen=True)
class PathResult:
    stages: int
    G: float
    B: float
    H: float
    F: float
    f_hat: float
    P: float
    min_delay_D: float
    gate_sizes: List[float]


def optimize_path(gates: Sequence[GateSpec], c_in: float, c_out: float) -> PathResult:
    """Compute minimum Logical Effort path delay D and optimal backward gate sizes."""
    if not gates:
        raise ValueError("Path must contain at least one stage.")
    if c_in <= 0.0 or c_out <= 0.0:
        raise ValueError("Input and load capacitances must be strictly positive.")

    N = len(gates)
    G = math.prod(stage.g for stage in gates)
    B = math.prod(stage.b for stage in gates)
    H = c_out / c_in
    F = G * B * H
    f_hat = F ** (1.0 / N)
    P = sum(stage.p for stage in gates)
    D = N * f_hat + P

    # Backward pass: C_i = (g_i * b_i * C_next) / f_hat
    sizes_rev: List[float] = []
    c_next = c_out
    for stage in reversed(gates):
        c_i = (stage.g * stage.b * c_next) / f_hat
        sizes_rev.append(round(c_i, 4))
        c_next = c_i
    sizes = list(reversed(sizes_rev))

    return PathResult(
        stages=N,
        G=round(G, 6),
        B=round(B, 6),
        H=round(H, 6),
        F=round(F, 6),
        f_hat=round(f_hat, 6),
        P=round(P, 6),
        min_delay_D=round(D, 6),
        gate_sizes=sizes,
    )


def elmore_delay_rc(rc_stages: Iterable[Tuple[float, float]]) -> float:
    """Compute Elmore delay sum_i (C_i * sum_{k<=i} R_k) for a ladder of (R_k, C_k) pairs."""
    r_cum = 0.0
    delay = 0.0
    for r_k, c_k in rc_stages:
        if r_k < 0.0 or c_k < 0.0:
            raise ValueError("Resistances and capacitances must be non-negative.")
        r_cum += r_k
        delay += r_cum * c_k
    return delay


if __name__ == "__main__":
    # Reference 3-stage path: NAND2 -> NOR2 (b=2) -> INV driving H = 12
    path = [
        GateSpec.from_library("NAND2"),
        GateSpec.from_library("NOR2", branching=2.0),
        GateSpec.from_library("INV"),
    ]
    res = optimize_path(path, c_in=1.0, c_out=12.0)
    print("=== CMOS Logical Effort Path Optimization Demo ===")
    print(f"  Path      : {' -> '.join(g.name for g in path)}")
    print(f"  G={res.G:.4f}, B={res.B:.4f}, H={res.H:.4f}, F={res.F:.4f}")
    print(f"  Optimal f*: {res.f_hat:.4f} | Parasitic P: {res.P:.2f} | Min Delay D: {res.min_delay_D:.4f} tau")
    print(f"  Gate sizes: {res.gate_sizes} (relative to C_in = 1.0)")
