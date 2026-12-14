"""Finite affine check of the short parity tails in the even window.
All quantities are integers. The internal normalization is twice H.
Runs under plain Python 3.11+ without third-party packages.
"""
from functools import lru_cache
from itertools import product
from collections import Counter

@lru_cache(None)
def cell(r,p,q):
    assert 0 <= p <= r and 0 <= q <= r
    low, high = abs(p-q),p+q
    def m(j):
        j=max(0,j)
        return max(0,min(p,q)+1-max(0,(j-low+1)//2)-max(0,(j-(2*r-high)+1)//2))
    def g(x):
        return (1+min(p,x))*(1+min(q,x))-sum(m(j) for j in range(x+1))
    d = m(0) if p%2 and q%2 else 0
    G = [-d,d]
    for j in range(3):
        G.append(G[j]-2*g(j))
    def charge(j,path):
        if (p+q-j)%2==0:
            return 2*m(j)
        return 0 if path else m(j-1)+m(j+1)
    return tuple(tuple(2*G[j]+charge(j,path) for j in range(5)) for path in (0,1))

def core(r,mode,a):
    # R is an unpenalized summand, S a single penalty at zero,
    # T a shifted neighbor pair, J a joined zero and two, P a plain arm.
    if mode in 'RP':return [(None,(a,))]
    if mode=='S':return [(0,(a,))]
    if mode=='T':return [(a,(a-1,a+1 if a<r else r-1))]
    assert mode=='J'
    return [(0,(1,)),(2,(1,3))]

def ok(mode,a,path):
    if mode=='S':return a%2 and (path or a>=3)
    if mode=='T':return a>=1
    if mode=='J':return a==0 and not path
    if mode=='P':return a%2
    return True

def tests(r,u,a,v,c):
    path=v=='P'
    h=[0]*5
    for (b,ps),(d,qs) in product(core(r,u,a),core(r,v,c)):
        for p,q in product(ps,qs):
            w=cell(r,p,q)[path]
            for j in range(5):h[j]+=w[j]
        for j in range(5):
            if b is not None and b>=j and (b-j)%2==0:
                h[j]-=2*sum(1+min(b,q) for q in qs)
                if not path and b==d:h[j]+=1+(b==r)
            if d is not None and d>=j and (d-j)%2==0:
                h[j]-=2*sum(1+min(d,p) for p in ps)
    return h[2],h[3],h[4],10*h[0]+18*h[2]+13*h[4],2*h[1]+h[3]

def main():
    counts=Counter()
    for u,v in product('RSTJ','RSTJP'):
        for swap in [0,1]:
            def evaluate(g):
                lo,d,e=g
                r=lo+d+e
                a,c=lo,lo+d
                if swap:a,c=c,a
                if r<10 or not ok(u,a,v=='P') or not ok(v,c,v=='P'):return None
                return tests(r,u,a,v,c)
            for g in product(range(12),repeat=3):
                w=evaluate(g)
                if w is None:continue
                counts['base']+=1
                assert all(x>=0 for x in w),(u,v,swap,g,w)
                for t,y in enumerate(g):
                    if y<10:continue
                    a=list(g);a[t]+=2
                    z=evaluate(a)
                    assert z is not None and all(x>=y for x,y in zip(z,w)),(u,v,swap,g,t,z,w)
                    counts['slope']+=1
    print('narrow:',dict(counts),'OK')
if __name__=='__main__':main()
