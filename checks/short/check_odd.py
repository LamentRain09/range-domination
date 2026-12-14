"""Direct matrix checks for Appendix A.1 (2026-12-14). Python 3.10+, standard library.
Run python check_odd.py. The main checks use the window kernel, without
importing the manuscript's code. No bound on the size of an input tree is used
in the reduction. The program only checks the finite algebra after reduction.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import product, combinations_with_replacement
from math import prod

def require(ok, evidence):
    if not ok:
        raise ArithmeticError(evidence)

def edge(v):
    return tuple(a + b for a, b in zip((0,) + v, v[1:] + (0,)))

def steps(v, t):
    for _ in range(t):
        v = edge(v)
    return v

def sub(v, w):
    return tuple(a - b for a, b in zip(v, w))

def mul(v, w):
    return tuple(a * b for a, b in zip(v, w))

def tails(v):
    return tuple(sum(v[i:len(v)-i:2]) for i in range((len(v)+1)//2))

def seven_vertices(arms):
    # Exact independent-sign enumeration, rooted at the common endpoint.
    count = 0
    for signs in product((-1, 1), repeat=sum(arms)):
        stream = iter(signs)
        values = [0]
        for length in arms:
            x = 0
            for _ in range(length):
                x += next(stream)
                values.append(x)
        count += max(values) - min(values) <= 3
    return count

def local_examples():
    f = steps((1,)*4, 2)
    require(f == (2, 3, 3, 2) and f[2] == f[1] and 2*f[2] == 3*f[0], f)
    print('Section 3.5, k=3, t=2:', f)
    c = [seven_vertices(arms) for arms in [(2,1,3), (1,1,4), (6,)]]
    require(c == [48, 50, 44], c)
    print('Section 2.3, N_3 on seven vertices:', c)
    e = (1,)*21
    h = mul(edge(e), edge(e))
    # Test the individual terms of U_0+U_2=A^2 and the grouped pair.
    def transform(a, v):
        if a == 0:
            return v
        if a == 2:
            return sub(steps(v, 2), v)
        return steps(v, 2)
    for a, b, expected in [(0,0,12), (0,2,-36), (2,2,72), ('J','J',12)]:
        w = sub(mul(transform(a,h),transform(b,h)),
                transform(a, transform(b, steps(e,4))))
        t = tails(w)
        value = 10*t[0] + 18*t[2] + 13*t[4]
        require(value == expected, (a,b,t))
        print('Section 7.2, k=21:', (a,b), (t[0],t[2],t[4]), value)

def ratios():
    # Use the depth recursion in Section 5.2 with B_6 fixed at 1.
    b = [Fraction(1)]*7
    for t in range(1, 16):
        b = ([1+b[1]] +
             [b[s-1]*(1+b[s+1])/(1+b[s-1]) for s in range(1,6)] +
             [Fraction(1)])
        if t == 14:
            require(b[1] >= Fraction(3,2), b)
            print('B_1(14) =', b[1])
    increments = [prod(b[:j:2])*(b[j]-1) for j in (0,2,4)]
    require(increments == [Fraction(x,3217) for x in (5712,3944,1904)], increments)
    require(all(31*x >= a for x,a in zip(increments,(55,38,18))), increments)
    print('Even increments at depth 15:', ', '.join(map(str,increments)))

class Window:
    def __init__(self, L):
        self.L, self.e = L, (1,)*(L+1)
        self.degree = edge(self.e)

    @lru_cache(maxsize=12000)
    def U(self, a, v):
        # The explicit support of row x of U_a from Section 5.3.
        return tuple(sum(v[abs(a-x):min(a+x, 2*self.L-a-x)+1:2])
                     for x in range(self.L+1))

    @lru_cache(None)
    def branch(self, a, b):
        return self.U(a, mul(self.degree, self.U(b, self.e)))

    def difference(self, t, u):
        # t=(a,b).  u=(q,) for a path, or (c,d) for another branch.
        left = self.branch(*t)
        right = self.U(u[0], self.e) if len(u)==1 else self.branch(*u)
        target = steps(self.e,len(u))
        for index in t+u:
            target = self.U(index,target)
        return sub(mul(left,right), target)

    def check_kernel(self):
        # Check all columns independently against the Chebyshev recurrence.
        for i in range(self.L+1):
            v = tuple(int(j==i) for j in range(self.L+1))
            prev, curr = (0,)*len(v), v
            for a in range(self.L+1):
                require(self.U(a,v)==curr,(self.L,i,a))
                prev,curr=curr,sub(edge(curr),prev)

def branches(L):
    return list(product(range(L+1), range(1,L+1,2)))

def all_pairs(L):
    arms = branches(L)
    yield from product(arms, [(q,) for q in range(1,L+1,2)])
    yield from combinations_with_replacement(arms, 2)

def group(t, K):
    # Both handles have positive length here. Keep raw indices throughout.
    a,b = t
    if a in (0,K) and b in (1,K-1):
        return (t, (2 if a==0 else K-2,b))
    return (t,)

def verify(k):
    K, r = k-1, k//2
    wide, narrow = Window(k), Window(K)
    for win in (wide,narrow):
        win.check_kernel()
    paired = new = narrow_count = 0
    for t,u in all_pairs(k):
        w = wide.difference(t,u)
        if max(t+u) == k:
            v = (0,)*k
            new += 1
        else:
            v = narrow.difference(t,u)
            paired += 1
        for i in range(r+1):
            diff = sum(w[i:k+1-i])-sum(v[i:K+1-i])
            require(sum(w[i:k+1-i])>=0, ('wide',k,t,u,i))
            require(diff>=0, ('interval',k,t,u,i,diff))
    for t,u in all_pairs(K):
        if len(u)==1:
            w = narrow.difference(t,u)
        else:
            parts = [narrow.difference(x,y) for x,y in product(group(t,K),group(u,K))]
            w = tuple(map(sum,zip(*parts)))
        s = tails(w)
        even = (31*s[0]+55*s[2]+38*s[4]+18*s[6] if k<21
                else 10*s[0]+18*s[2]+13*s[4])
        require(min(s[2:])>=0 and even>=0 and 2*s[1]+s[3]>=0,
                ('parity',k,t,u,s))
        narrow_count += 1
    require(paired==narrow_count, (k,paired,narrow_count))
    print(f'k={k}: paired={paired}, wide_only={new}, narrow={narrow_count} OK')
    Window.branch.cache_clear()
    Window.U.cache_clear()

if __name__=='__main__':
    local_examples()
    ratios()
    for k in (15,17,19,21):
        verify(k)
