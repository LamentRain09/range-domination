"""Alternative proof of all the boundary tests, using only Python integers.
Affine forms (constant,x,y,z) are evaluated on the whole nonnegative orthant.
Min and max MUST have a single valid affine branch on each region. If they
do not, an assertion fails. Floor division requires even slopes.
"""
from functools import lru_cache
from itertools import product
from collections import Counter
from time import perf_counter
if not __debug__: raise RuntimeError('Run without -O')
class A(tuple):
    __slots__=()
    def __new__(cls,c,x=0,y=0,z=0):
        return tuple.__new__(cls,(c,x,y,z))
    def __add__(s,t):
        if type(t) is int:return A(s[0]+t,*s[1:])
        return A(s[0]+t[0],s[1]+t[1],s[2]+t[2],s[3]+t[3])
    __radd__=__add__
    def __neg__(s):return A(-s[0],-s[1],-s[2],-s[3])
    def __sub__(s,t):return s+(-t)
    def __rsub__(s,t):return -s+t
    def __mul__(s,t):
        assert type(t) is int
        return A(s[0]*t,s[1]*t,s[2]*t,s[3]*t)
    __rmul__=__mul__
    def half(s):
        assert all(x%2==0 for x in s[1:]),s
        return A(*(x//2 for x in s))
    def nn(s):
        return min(s)>=0

def low(*args):
    # The componentwise minimum is itself an argument or we stop.
    ans=A(*map(min,zip(*args)))
    assert ans in args,('no common minimum',args)
    return ans
def high(*args):
    ans=A(*map(max,zip(*args)))
    assert ans in args,('no common maximum',args)
    return ans
O=A(0)
def gaps(c):
    for a,b,d in product(range(c+2),repeat=3):
        yield A(a,2*int(a>=c)), A(b,0,2*int(b>=c)), A(d,0,0,2*int(d>=c))

def ge(x,c):
    if x[0]>=c:
        assert min(x[1:])>=0
        return True
    assert max(x[1:])<=0,(x,c)
    return False

def count(B,j,t,b):
    # Number of elements of F_B(t,b) in [j,B-j].
    lo=high(t-b,b-t,j)
    hi=low(t+b,2*B-t-b,B-j)
    return high(O,1+(hi-t-b).half()+(t+b-lo).half())

def verify(k,i,b,mid=None):
    # mid is an unbounded folded q and its far-end flag, or None
    @lru_cache(None)
    def R(e,h,u):
        # h is a threshold, u is a folded input index.
        B=k-e;a=i-e
        assert (B-a-u).nn()
        last=low(a,u)
        assert last==A(last[0]) and 0<=last[0]<=5
        return sum((count(B,h,a+u-2*z,b) for z in range(last[0]+1)),O)
    @lru_cache(None)
    def D(e,C):
        return sum((R(e,high(i,A(h)),A(x))
                    for x in range(C) if ge(i,x+1) for h in range(x+1,C+1)),O)
    def score(j,wide=False):
        def value(e):
            if mid is None:
                C=j if j>=0 else -j-e
                u=A(C)
            else:
                C=3
                u=mid[0]-e*mid[1]
            return D(e,C),R(e,i,u),R(e,i-1,u),R(e,i+1,u)
        diff=[x-y for x,y in zip(value(0),(O,)*4 if wide else value(1))]
        g,z,m,p=diff
        x=1+low(i,A(abs(j))) if mid is None else 1+i
        return g+z-x,2*g+m+p-2*x,4*g+2*z+m+p
    def prove(x):
        assert x.nn(),('lower bound',x,k,i,b,mid)
    if mid is not None:
        l,h,_=score(0)
        prove(l);prove(h)
        return
    if ge(i,2):prove(R(0,i,A(1))-R(1,i,A(1))-2)
    at_one=not ge(i,2)
    for j,L,H in [(0,-1,-1),(1,0,-4),(2,0 if at_one else -1,0),
                  (3,0,0),(-1,0,0),(-2,0,0),(-3,0,0)]:
        l,h,_=score(j)
        prove(l-L);prove(h-H)
    for wide in (False,True):
        l,h,_=score(4,wide)
        prove(l-(1 if at_one else 2));prove(h-2)
        if ge(i,3) and not ge(i,5):prove(score(5,wide)[1]-4)
    if at_one:
        prove(score(3,True)[1]-4)
        prove(score(0)[2]+score(2)[2]-10)

def fixed(cap=21):
    for x,y,z in gaps(cap):
        for mode in (0,1,2):
            if mode==0:lo,hi,b=x+y,x+y+z,x
            if mode==1:lo,hi,b=x,x+y+z,x+y
            if mode==2:lo,hi,b=x+y,x+y+z,x+2*y+z
            # lo=min(2*i,k-2*i), hi=max(...), k=lo+hi.
            k=lo+hi
            if k[0]%2!=1 or b[0]%2!=1:continue
            a,c=(lo,hi) if lo[0]%2==0 else (hi,lo)
            if ge(k,21) and ge(a,2) and ge(c,1) and ge(b,1) and ge(k-b,2):
                yield k,a.half(),b,None
def middle(cap=12):
    for x,y,z in gaps(cap):
        r=x+y+z
        if not ge(r,10):continue
        k=2*r+1
        for v,w in [(x,x+y),(x+y,x)]:
            # v and w are b and q folded in the wide window.
            b=v if v[0]%2==1 else k-v
            if not ge(b,1) or not ge(k-b,2):continue
            for far in [0,1]:
                q=k-w if far else w
                if not ge(q,5) or not ge(k-q,4):continue
                for i in [1,2]:yield k,A(i),b,(w,far)

def run(groups=(fixed,middle)):
    for gen in groups:
        calls=Counter()
        for args in gen():
            try:verify(*args)
            except Exception:
                print('failed region',args,flush=True)
                raise
            calls['unbounded' if any(any(t[1:]) for t in args[:3]) else 'finite']+=1
        print(gen.__name__,dict(calls),'OK',flush=True)
if __name__=='__main__':run()
