"""Independent finite cross-checks. This file is not the proof of the general case."""
from itertools import product
from fractions import Fraction
from functools import lru_cache
from narrow import cell
from collections import Counter
counts=Counter()

def A(v):
    return tuple(a+b for a,b in zip((0,)+v,v[1:]+(0,)))
def sub(v,w):return tuple(a-b for a,b in zip(v,w))
def mul(v,w):return tuple(a*b for a,b in zip(v,w))
@lru_cache(None)
def U(v,t):
    if t==0:return v
    if t==1:return A(v)
    return sub(A(U(v,t-1)),U(v,t-2))
def atoms(k):
    one=(1,)*(k+1)
    D=A(one)
    @lru_cache(None)
    def path(p):return U(one,p)
    @lru_cache(None)
    def fork(a,b):
        return U(mul(D,path(b)),a)
    def W(a,b,c,d):
        if d==-1:return sub(mul(fork(a,b),path(c)),A(U(U(path(c),b),a)))
        target=A(A(U(U(U(path(min(a,b,c,d)),sorted((a,b,c,d))[1]),
                                   sorted((a,b,c,d))[2]),max(a,b,c,d))))
        return sub(mul(fork(a,b),fork(c,d)),target)
    return W

def tails(v):
    K=len(v)-1
    return tuple(sum(v[i:K+1-i:2]) for i in range(K//2+1))
def narrowcheck():
    for r in range(10,26):
        one=(1,)*(2*r+1)
        for p,q in product(range(r+1),repeat=2):
            u,v=U(one,p),U(one,q)
            t=U(v,p)
            h=mul(u,v)
            a=tails(sub(tuple(4*x for x in h),A(A(t))))
            b=tails(sub(tuple(2*x for x in h),A(t)))
            c,e=cell(r,p,q)
            assert a[:5]==tuple(2*x for x in c)
            assert b[:5]==e
            G=tails(sub(h,t))
            for i in range(5,r+1):
                assert G[i]>=0
                if max(p,q)>=i-1 and min(p,q)>=2:assert G[i]>=min(p,q)
            counts['matrix cells']+=1
        U.cache_clear()

def full(k):
    K=k-1;r=K//2
    old=atoms(K); wide=atoms(k)
    def pair(t):
        w=wide(*t)
        v=old(*t) if max(t)<=K else (0,)*k
        total=0
        for i in range(r,-1,-1):
            total+=2*w[i]-(1 if i==r else 2)*v[i]
            assert total>=0,(k,t,i,total)
        counts['paired' if max(t)<=K else 'wide only']+=1
    for a,b in product(range(k+1),range(1,k+1,2)):
        for q in range(1,k+1,2):pair((a,b,q,-1))
        for c,d in product(range(k+1),range(1,k+1,2)):
            if (a,b)<=(c,d):pair((a,b,c,d))
    branches=[((a,b),) for a,b in product(range(r+1),range(1,r+1,2)) if (a,b)!=(0,1)]
    branches.append(((0,1),(2,1)))
    def test(t,u):
        v=[0]*k
        for (a,b),(c,d) in product(t,u):
            for j,x in enumerate(old(a,b,c,d)):v[j]+=x
        h=tails(v)
        assert min(h[2:])>=0 and 10*h[0]+18*h[2]+13*h[4]>=0 and 2*h[1]+h[3]>=0,(k,t,u,h)
        counts['narrow combinations']+=1
    for t,u in product(branches,repeat=2):
        if t<=u:test(t,u)
    for t,q in product(branches+[((0,1),)],range(1,r+1,2)):test(t,((q,-1),))
    U.cache_clear()
def main():
    v=[Fraction(1)]*10
    for _ in range(17):
        v=[1+v[1]]+[v[j-1]*(1+v[j+1])/(1+v[j-1]) for j in range(1,9)]+[Fraction(1)]
    assert v[:3]==[Fraction(14,5),Fraction(9,5),Fraction(9081,6188)]
    assert v[0]*(v[2]-1)>=Fraction(13,10)
    narrowcheck()
    for k in (21,23,25,27,29):full(k)
    print('direct checks:',dict(counts),'OK')
if __name__=='__main__':main()
