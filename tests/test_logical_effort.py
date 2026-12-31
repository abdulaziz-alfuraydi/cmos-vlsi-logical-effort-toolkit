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

    def test_single_stage_and_monotonic_load_scaling(self):
        single = [GateSpec.from_library("NAND2", branching=1.0)]
        r1 = optimize_path(single, c_in=1.0, c_out=3.0)
        self.assertAlmostEqual(r1.min_delay_D, (4.0 / 3.0) * 3.0 + 2.0, places=5)
        self.assertAlmostEqual(r1.gate_sizes[0], 1.0, places=4)

        # Delay must strictly increase with load capacitance (monotonicity check)
        chain = [GateSpec.from_library("INV") for _ in range(4)]
        delays = [optimize_path(chain, c_in=1.0, c_out=c).min_delay_D for c in (4.0, 16.0, 64.0, 256.0)]
        self.assertTrue(all(b > a for a, b in zip(delays, delays[1:])))

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            GateSpec.from_library("XOR99")
        with self.assertRaises(ValueError):
            GateSpec.from_library("INV", branching=0.5)
        with self.assertRaises(ValueError):
            optimize_path([], c_in=1.0, c_out=10.0)
        with self.assertRaises(ValueError):
            optimize_path([GateSpec.from_library("INV")], c_in=0.0, c_out=10.0)
        with self.assertRaises(ValueError):
            optimize_path([GateSpec.from_library("INV")], c_in=1.0, c_out=-5.0)
        with self.assertRaises(ValueError):
            elmore_delay_rc([(-10.0, 1e-12)])

    def test_elmore_rc_ladder_and_dimensional_scaling(self):
        # 3 identical RC segments: R*C + 2R*C + 3R*C = 6 RC
        d_base = elmore_delay_rc([(100.0, 1e-12), (100.0, 1e-12), (100.0, 1e-12)])
        self.assertAlmostEqual(d_base, 600e-12, places=15)
        # Doubling R and halving C leaves Elmore RC delay invariant
        d_scaled = elmore_delay_rc([(200.0, 0.5e-12), (200.0, 0.5e-12), (200.0, 0.5e-12)])
        self.assertAlmostEqual(d_base, d_scaled, places=15)


if __name__ == "__main__":
    unittest.main()
