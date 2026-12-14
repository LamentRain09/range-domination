"""Supplementary integer tests of the large-range formula and Section 2.3, independent of the main certificates."""
from math import comb

def move(v):
    return [a+b for a,b in zip([0]+v[:-1],v[1:]+[0])]

def multiply(a,b):
    return [x*y for x,y in zip(a,b)]

def path(L,s):
    v=[1]*(L+1)
    for _ in range(s):v=move(v)
    return v

def endpoint(s,j):
    return 0 if j>s or (s-j)%2 else comb(s,(s+j)//2)

def tail(s,h):
    # Integer numerator over 2**s.
    return 2*sum((1 if j==h else 3 if j==h+1 else 4)*endpoint(s,j) for j in range(h,s+1))

def boundary(k,d):
    # Pair of spiders (2,1,d+1) and (1,1,d+2).
    def difference(L):
        a=path(L,1)
        b=path(L,2)
        return sum(multiply(multiply(a,b),path(L,d+1)))-sum(multiply(multiply(a,a),path(L,d+2)))
    v=[1]+[0]*k
    for _ in range(d):v=move(v)
    gap=difference(k)-difference(k-1)
    assert gap==-2*v[k-1]<0
    return gap

def main():
    assert __debug__
    n=0
    for h in range(3,81):
        a,b=[1]*h,[1]*(h-1)
        for s in range(2*h-1):
            p=tail(s,h)
            assert (1<<s)-sum(a)+sum(b)==p
            if s and 9*h*h>=5*s*s+4*s:
                assert 14*tail(s-1,h)<=6*p
                if s>=2:assert 36*tail(s-2,h)<=4*p
            n+=1
            a,b=move(a),move(b)
    print('Exact tail tests:',n)
    n=0
    for k in range(3,62,2):
        for d in range(k-1,k+18,2):
            boundary(k,d)
            n+=1
    print('Odd boundary tests:',n)
    print('k=21, d=158, signed difference:',boundary(21,158))
if __name__=='__main__':main()
