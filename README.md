# CMOS VLSI Logical Effort & Elmore RC Delay Toolkit (`Python`)

[![CMOS VLSI CI](https://github.com/abdulaziz-alfuraydi/cmos-vlsi-logical-effort-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/abdulaziz-alfuraydi/cmos-vlsi-logical-effort-toolkit/actions/workflows/ci.yml)

**Author:** Abdulaziz Mohammed Alfuraydi — B.Sc. Electrical Engineering (Communications & Electronics), Majmaah University (Expected Jan 2027)  
**Stack:** `Python 3` (Zero External Dependencies) · `unittest` · `Static CMOS Timing`

---

## 1. Overview

Lightweight, zero-dependency Python toolkit for static CMOS combinational path sizing and delay estimation based on the **Sutherland–Sproull–Harris Logical Effort** method (`β = 2`) and **Elmore RC delay** modeling.

### Features
- Built-in static CMOS gate library (`INV`, `NAND2/3/4`, `NOR2/3/4`, `MUX2`) with standard logical effort (`g`) and parasitic delay (`p`).
- Automatic computation of path logical effort (`G`), branching effort (`B`), electrical effort (`H`), total path effort (`F = GBH`), optimal stage effort (`f* = F^(1/N)`), minimum delay (`D = N·f* + P`), and backward-pass gate sizing.
- Exact **Elmore RC ladder delay** evaluator for interconnect and transistor-stack estimation *(first-order RC upper bound; neglects input slew rate and short-channel velocity saturation)*.
- Verified automated unit-test suite (`unittest`, run on every push via GitHub Actions).

---

## 2. Quick Start & Verification

```bash
python -m vlsi_toolkit.logical_effort
python -m unittest discover -s tests -v
```
