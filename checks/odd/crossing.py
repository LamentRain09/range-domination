"""Boundary tests over unbounded integers. Python with z3-solver.
Set --export DIR to retain standalone QF_LIA statements.
"""
import z3 as Z
from pathlib import Path
import argparse
k,i,b,q=Z.Ints('k i b q')
def mn(x,y):return Z.If(x<=y,x,y)
def mx(x,y):return Z.If(x>=y,x,y)

def count(L,h,p):
    # Number of elements of F_L(p,b) in [h,L-h]. Both divisions are
    # Euclidean integer floor divisions (including negative numerators).
    lo=mx(mx(p-b,b-p),h)
    hi=mn(mn(p+b,2*L-p-b),L-h)
    return mx(0,(hi-p-b)/2+(p+b-lo)/2+1)

def row(L,h,a,u,n):
    # Enumerate the fusion of a with u, with n >= min(a,u).
    return Z.Sum([Z.If(Z.And(p>=a-u,p>=u-a,p<=2*L-a-u),
                       count(L,h,p),0)
                  for p in [a+u-2*z for z in range(n+1)]])
def values(t,fixed,I=None):
    # a=k-i folds to i-t. fixed=-j denotes q=k-j.
    L=k-t
    a=i-t
    if fixed is None:
        # i=I is 1 or 2, both folded q's are at least three.
        # Keep only the common gradient levels 1 through 3 for D.
        C=3;n=I-t;u=q
    elif fixed<0:
        C=-fixed-t;n=C;u=C
    else:
        C=fixed;n=C;u=C
    def R(h):return row(L,h,a,u,n)
    D=Z.Sum([Z.If(x<i,row(L,mx(i,h),a,x,x),0)
             for x in range(C) for h in range(x+1,C+1)])
    return D,R(i),R(i-1),R(i+1)

def scores(fixed,I=None,wide=False):
    top=values(0,fixed,I)
    low=(0,0,0,0) if wide else values(1,fixed,I)
    D,z,m,p=[Z.simplify(Z.IntVal(0)+r-l) for r,l in zip(top,low)]
    x=mn(i,5 if fixed is None else abs(fixed))+1
    return D+z-x,2*D+m+p-2*x,D,z,m,p,x

def queries():
    yield 'row1',i>=2,row(k,i,i,1,1)-row(k-1,i,i-1,1,1)<2
    for j,l,h in [(0,-1,-1),(1,0,-4),(2,-1,0),(3,0,0),
                  (-1,0,0),(-2,0,0),(-3,0,0)]:
        L,H,*_=scores(j)
        yield 'paired_'+str(j),True,Z.Or(L<l,H<h)
    L,H,*_=scores(2)
    yield 'two_at_one',i==1,L<0
    for wide in [False,True]:
        L,H,*_=scores(4,wide=wide)
        yield 'four_'+str(int(wide)),True,Z.Or(L<Z.If(i==1,1,2),H<2)
        L,H,*_=scores(5,wide=wide)
        yield 'five_'+str(int(wide)),Z.Or(i==3,i==4),H<4
    L,H,*_=scores(3,wide=True)
    yield 'new_three',i==1,H<4
    for I in [1,2]:
        L,H,*_=scores(None,I)
        yield 'middle_'+str(I),Z.And(i==I,q>=5,q<=k-4),Z.Or(L<0,H<0)
    # c=d=1 and i=1. Then x=3 and y<=2 by the path degree bound.
    a=scores(0);c=scores(2)
    D,z,m,p=[a[j]+c[j] for j in (2,3,4,5)]
    yield 'exception',i==1,4*D+2*z+m+p<10

def run(export=None):
    if export:Path(export).mkdir(parents=True,exist_ok=True)
    for name,cond,bad in queries():
        s=Z.SolverFor("QF_LIA")
        s.add(k>=21,k%2==1,i>=1,2*i<k,b>=1,b<=k-2,b%2==1,cond,bad)
        if export:
            Path(export,name+'.smt2').write_text('(set-logic QF_LIA)\n'+s.to_smt2())
        ans=s.check()
        print(name, ans,flush=True)
        if ans!=Z.unsat:raise RuntimeError((name,s.model() if ans==Z.sat else s.reason_unknown()))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--export')
    run(parser.parse_args().export)
