"""Generate standalone QF_LIA checks, without running a solver."""
from pathlib import Path
from crossing import Z, k, i, b, queries
def main():
    dest=Path('SMT')
    dest.mkdir(exist_ok=True)
    for name,cond,bad in queries():
        s=Z.SolverFor('QF_LIA')
        s.add(k>=21,k%2==1,i>=1,2*i<k,b>=1,b<=k-2,b%2==1,cond,bad)
        (dest/(name+'.smt2')).write_text('(set-logic QF_LIA)\n'+s.to_smt2())
if __name__=='__main__':main()
