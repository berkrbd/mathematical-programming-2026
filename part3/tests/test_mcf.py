"""Small, independently checkable LP cases. No benchmark data required."""
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mcf import read_dimacs, check_solution
from solvers import solve_highs


class TestMCF(unittest.TestCase):
    def parse(self, text):
        self.tmp = TemporaryDirectory()
        p = Path(self.tmp.name) / 'tiny.min'
        p.write_text(text)
        self.addCleanup(self.tmp.cleanup)
        return read_dimacs(p)

    def test_two_route_optimum_and_balance(self):
        inst = self.parse('''c Alternative paths of total cost 2 versus 5.
p min 3 3
n 1 5
n 3 -5
a 1 2 0 5 1
a 2 3 0 5 1
a 1 3 0 5 5
''')
        self.assertEqual((inst.n_nodes, inst.n_arcs), (3,3))
        for method in ('highs-ds', 'highs-ipm'):
            res = solve_highs(inst, method=method)
            self.assertTrue(res.success, res.message)
            self.assertAlmostEqual(res.objective, 10)
            self.assertTrue(check_solution(inst, res.flow)['feasible'])
            np.testing.assert_allclose(res.flow, [5,5,0], atol=1e-6)

    def test_lower_bounds_and_negative_cost_cycle(self):
        inst = self.parse('''p min 2 2
a 1 2 1 3 -2
a 2 1 1 3 0
''')
        res = solve_highs(inst)
        self.assertTrue(res.success)
        self.assertAlmostEqual(res.objective, -6)
        np.testing.assert_allclose(res.flow, [3,3])

    def test_infeasible(self):
        inst = self.parse('''p min 2 1
n 1 5
n 2 -5
a 1 2 0 3 2
''')
        res = solve_highs(inst)
        self.assertFalse(res.success)
        self.assertIsNone(res.objective)

    def test_bad_arc_count(self):
        with self.assertRaisesRegex(ValueError, 'declared 2 arcs'):
            self.parse('''p min 2 2
n 1 1
n 2 -1
a 1 2 0 1 2
''')

    def test_nonzero_supply_sum(self):
        with self.assertRaisesRegex(ValueError, 'do not sum to zero'):
            self.parse('''p min 2 1
n 1 5
n 2 -3
a 1 2 0 5 2
''')

    def test_parallel_arcs_kept_separately(self):
        inst = self.parse('''p min 2 2
n 1 3
n 2 -3
a 1 2 0 2 1
a 1 2 0 3 4
''')
        res = solve_highs(inst)
        self.assertTrue(res.success)
        self.assertAlmostEqual(res.objective, 6)
        np.testing.assert_allclose(res.flow, [2,1])

    def test_reject_bad_bounds(self):
        with self.assertRaisesRegex(ValueError,'lower bound exceeds'):
            self.parse('''p min 2 1
a 1 2 4 3 2
''')


if __name__ == '__main__':
    unittest.main()
