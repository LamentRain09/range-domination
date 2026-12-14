"""Integer coefficient checks for the uniform proof at even widths k >= 60.
All indices are zero based. No numerical libraries are used.
"""
from itertools import accumulate
from functools import lru_cache
def A(u):
    return [a+b for a,b in zip([0]+u[:-1],u[1:]+[0])]
def diff(x,y):return [a-b for a,b in zip(x,y)]
def mul(x,y):return [a*b for a,b in zip(x,y)]
def apply(q,x):
    y=[0]*len(x)
    for a in q[::-1]:
        y=[s+a*t for s,t in zip(A(y),x)]
    return y
def delta(n,p):
    return [int(j==p) for j in range(n)]
@lru_cache(None)
def P(t,k):
    if t==0:return [1]*(k+1)
    return A(P(t-1,k))
@lru_cache(None)
def C(t,k):
    assert t>=2
    return apply([-2,3],P(t-2,k))
def small(s,k):return P(1,k) if s==1 else C(s,k)
def suffix(x):
    return list(accumulate(x[::-1]))[::-1]
def Q(s,goal):
    # (2-X)Q= 2^s(3X-2) - X^(s+2) or 2^s(3X-2)-X^s(3X-2).
    p=[-2*(1<<s),3*(1<<s)]+[0]*(s+1)
    if goal=='C':
        p[s]+=2;p[s+1]-=3
    else:p[s+2]-=1
    q=[0]*(s+2)
    for j in range(s+1,-1,-1):
        q[j]=-p[j+1];p[j]-=2*q[j]
    assert p[0]==0
    while q[-1]==0:q.pop()
    return q
def parity_score(v,j):
    k=len(v)-1
    out=0
    for i,x in enumerate(v):
        d=min(i,k-i)
        if d<j or (d-j)%2:continue
        c=1
        if j==0:c=1 if d==0 else 2
        if j==1:c=3 if d==1 else 4
        out+=c*x
    return out
def small_mixed():
    n=0
    for a in range(3,12,2):
        for b in range(2,17,2):
            def D(k):
                return diff(mul(C(a,k),C(b,k)),P(a+b,k))
            d,e=D(60),D(59)
            assert d[:30]==e[:30]
            assert all(v==0 for v in d[27:34])
            assert all(parity_score(d,j)>=0 for j in range(31))
            n+=1
    print('Short mixed products checked:',n)
def ratios():
    for s,rows in [(3,[([-3,-4,4],15)]),(4,[([-1,-5,5],1),([0,-1,-4,4],10)])]:
        for coeff,d in rows:
            y=coeff+[0]*(60-len(coeff))
            for _ in range(d):y=A(y)
            v=apply([-2,3],y)
            # Concave nondecreasing vectors starting at index -1 with value zero.
            assert min(accumulate(suffix(v)))>=0
            for j in range(s,2+d,2):
                a=C(j,59)
                assert sum(u*w for u,w in zip(coeff,a))>=0
    assert C(8,60)[:4]==[65,140,173,224]
    assert C(9,60)[:5]==[140,238,364,406,476]
    print('Reflected boundary gradients checked')
def paired(s,goal):
    # At argument j the inner-interval score is twice the coefficient row applied to z.
    q=Q(s,goal)
    n=61;d=len(q)-1
    h=small(s,n-1)
    for j in range(d+1):
        if not j and goal=='C':continue # total handled by the parity of the path length
        b=diff(delta(n,j),delta(n,j-1))
        c=[a-(1<<s) if j<=i<s else 0 for i,a in enumerate(h)]
        row=diff(apply(q,b),[-v for v in apply([-2,3],c)])
        assert not any(row[2*d+1:])
        assert min(suffix(row))>=0,(s,goal,j)
    c=apply(q,delta(n,20))[20:20+d+2]
    g=diff(c,c[1:])
    assert min(g[1:])>=0 and sum(g)>=0
    print('Interval coefficients:',s,goal,g)
def parity(s,goal,par):
    # Formal input ell=e_b+e_(k-b); bulk b>=12 has constant scores for each parity.
    k=60
    h=small(s,k);q=Q(s,goal)
    post=(s==1 and par==0)
    def test(b):
        ell=[int(i==b)+int(i==k-b) for i in range(k+1)]
        w=[1]
        for i in range(1,k+1):
            w.append(2*w[-1]-(w[-2] if i>=2 else 0)-ell[i-1])
        assert diff([2*u for u in w],A(w))==ell
        v=[x+(a-(1<<s))*z for x,a,z in zip(apply(q,ell),h,apply([-2,3],w))]
        if post:v=A(v)
        return [parity_score(v,j) for j in range(max(2,s))]
    rows=list(zip(*(test(b) for b in range(par,31,2))))
    for j,row in enumerate(rows):
        assert len(set(row[6:]))==1
        if post and j==1:
            assert row[:4]==(2,-2,6,8) and min(row[3:])>=0
        else:assert min(row)>=0,(s,goal,par,j,row)
    print('Parity coefficients:',s,goal,par,[x[:7] for x in rows])
def run():
    assert __debug__
    small_mixed();ratios()
    for s in range(1,5):
        for goal in (['P','C'] if s%2==0 else ['P']):
            paired(s,goal)
            for par in ([0,1] if s%2 else [int(goal=='P')]):parity(s,goal,par)
    print('All local inequalities verified')
if __name__=='__main__':run()
