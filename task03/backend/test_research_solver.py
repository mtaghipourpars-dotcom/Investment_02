import unittest
from .research_solver import solve,FIXTURES,research
class Solver(unittest.TestCase):
    def test_missing(self):self.assertEqual(solve(None)['state'],'NO_RESULT_MISSING_DATA')
    def test_infeasible(self):self.assertEqual(solve(FIXTURES['infeasible'])['state'],'INFEASIBLE')
    def test_no_change(self):self.assertEqual(solve(FIXTURES['no-change'])['state'],'NO_CHANGE_DOMINANT')
    def test_constraints(self):
        s=FIXTURES['ordinary'];r=solve(s);w=r['weights'];self.assertEqual(sum(w),10000);self.assertGreaterEqual(w[0],s.minimum_fixed);self.assertLessEqual(w[3],s.max_equity)
        self.assertLessEqual(sum(a*b for a,b in zip(w,s.losses))+sum(abs(a-b) for a,b in zip(w,s.current))//2*s.fee,s.budget*10000)
        self.assertEqual(solve(s),r);self.assertEqual(research('ordinary')['live_state'],'BLOCKED_BY_GATE')
