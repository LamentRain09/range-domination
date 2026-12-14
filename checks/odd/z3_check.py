"""Evaluate a standalone instance via Z3."""
import z3
from pathlib import Path
import sys
def solve(f):
    s=z3.SolverFor('QF_LIA')
    s.from_file(str(f))
    result=s.check()
    print(f.name,result,flush=True)
    if result!=z3.unsat:raise ValueError(f)
if __name__=='__main__':
    for f in sorted(Path('SMT').glob('*.smt2')) if len(sys.argv)==1 else map(Path,sys.argv[1:]):
        solve(f)
