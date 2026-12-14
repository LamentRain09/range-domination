"""Rigorous rational bounds for the path eigenvectors and constants."""
from fractions import Fraction as F
from math import factorial
import sys
def atan(x):
    s=sum((-1)**i*x**(2*i+1)/(2*i+1) for i in range(36))
    return s,s+x**73/73
a,b=atan(F(1,5))
c,d=atan(F(1,239))
pl=16*a-4*d
pu=16*b-4*c
# Machin's identity for pi, then reduce denominator with outward rounding
Q=10**35
pl=F(int(pl*Q),Q)
pu=F(int(pu*Q)+1,Q)
def trig(x,off,n):
    return sum((-1)**i*x**(2*i+off)/factorial(2*i+off) for i in range(n))
def cos_bounds(K,t=1):
    return trig(pu*t/K,0,20),trig(pl*t/K,0,21)
def sine_floor(K,t):
    assert 0<2*t<=K
    l=trig(pl*t/K,1,20)
    u=trig(pu*t/K,1,21) if 2*t<K else F(1)
    n=int(l*10**24)
    if 2*t==K:return 10**24
    if 6*t==K:return 10**24//2
    assert n<=l*10**24<=u*10**24<n+1
    return n
def emit(k,B):
    print(k,B,*(sine_floor(K,t) for K in (k+2,k+1) for t in range(1,K//2+1)))
if __name__=='__main__':
    for i in sys.argv[1:]:
        k,b=map(int,i.split(','))
        emit(k,b)
