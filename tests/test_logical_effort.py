import math
import unittest
from vlsi_toolkit.logical_effort import GateSpec, optimize_path, elmore_delay_rc


class TestLogicalEffortToolkit(unittest.TestCase):
    def test_inverter_chain_fo4(self):
        # 3-stage inverter chain driving H = 64 -> f* = 4, D = 3*4 + 3 = 15 tau, sizes = [1, 4, 16]
        chain = [GateSpec.from_library("INV") for _ in range(3)]
        res = optimize_path(chain, c_in=1.0, c_out=64.0)
        self.assertAlmostEqual(res.f_hat, 4.0, places=5)
        self.assertAlmostEqual(res.min_delay_D, 15.0, places=5)
        self.assertAlmostEqual(res.gate_sizes[0], 1.0, places=4)
        self.assertAlmostEqual(res.gate_sizes[1], 4.0, places=4)
        self.assertAlmostEqual(res.gate_sizes[2], 16.0, places=4)

    def test_mixed_branching_path(self):
        path = [
            GateSpec.from_library("NAND2"),
            GateSpec.from_library("NOR2", branching=2.0),
            GateSpec.from_library("INV"),
        ]
        res = optimize_path(path, c_in=1.0, c_out=12.0)
        expected_F = (4.0 / 3.0) * (5.0 / 3.0) * 1.0 * 2.0 * 12.0
        self.assertAlmostEqual(res.F, expected_F, places=5)
        self.assertAlmostEqual(res.gate_sizes[0], 1.0, places=3)
        self.assertAlmostEqual(res.min_delay_D, 3 * (expected_F ** (1 / 3)) + 5.0, places=5)

    def test_elmore_rc_ladder(self):
        # 3 identical RC segments: R*C + 2R*C + 3R*C = 6 RC
        d = elmore_delay_rc([(100.0, 1e-12), (100.0, 1e-12), (100.0, 1e-12)])
        self.assertAlmostEqual(d, 600e-12, places=15)


if __name__ == "__main__":
    unittest.main()
