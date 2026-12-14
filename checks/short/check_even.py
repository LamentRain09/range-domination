"""Finite-width supplement for the analytical comparisons in Sections 4.5-4.9.
Run beside check_odd.py. No external libraries or original source needed.
"""
from check_odd import edge, steps, sub, mul, require
from itertools import product

def unit(k, index):
    return tuple(int(i==index) for i in range(k+1))

def cherry(v):
    return tuple(3*t-2*s for s,t in zip(v,edge(v)))

def C(k, length):
    e = (1,)*(k+1)
    if length==1:
        return edge(e)
    return steps(mul(edge(e),edge(e)),length-2)

def dot(v,w):
    return sum(a*b for a,b in zip(v,w))

def parity(v,j):
    k = len(v)-1
    def weight(d):
        if d<j or (d-j)%2:
            return 0
        if j==0:
            return 1 if d==0 else 2
        if j==1:
            return 3 if d==1 else 4
        return 1
    return sum(z*weight(min(i,k-i)) for i,z in enumerate(v))

def gradients(k):
    # Fold onto 0,...,r-1 of the narrow window, preserving multiplicities.
    r = k//2
    for s,coeff,d in [(3,(-3,-4,4),15),(4,(-1,-5,5),1),(4,(0,-1,-4,4),10)]:
        c = coeff+(0,)*(k-len(coeff))
        v = cherry(steps(c,d))
        for ell in range(r):
            ray = tuple(1+min(i,k-1-i,ell) for i in range(k))
            require(dot(ray,v)>=0, ('gradient',k,s,d,ell))
        for j in range(2,d+2):
            allowed = ((j%2==1 and j>=3) or j>=18) if s==3 else (
                       (j%2==0 and j>=4) or j>=13)
            if allowed:
                require(dot(c,C(k-1,j))>=0, ('short gradient',k,s,d,j))
    for j, bound in [(3,4),(8,4),(4,5),(9,5)]:
        a = C(k,j)
        require(a[:bound]==C(k-1,j)[:bound], ('initial difference', k,j))
        if bound==4:
            require(5*a[3]>=8*a[1], ('initial ratio',k,j))
        else:
            require(5*a[2]>=13*a[0] and 13*a[4]>=16*a[2], ('initial ratio',k,j))

def mixed(k):
    n=0
    for a,b in product(range(3,12,2),range(2,17,2)):
        def value(L):
            return sub(mul(C(L,a),C(L,b)),steps((1,)*(L+1),a+b))
        w,v = value(k),value(k-1)
        for j in range(k//2+1):
            require(parity(w,j)>=0, ('mixed parity',k,a,b,j))
            if j<k//2:
                require(sum(w[j:k+1-j])>=sum(v[j:k-j]), ('mixed interval',k,a,b,j))
        n+=1
    return n

def quotient(s,goal):
    # Section 4.7. Exact division by (2-X), ascending coefficients.
    p = [-2*(2**s),3*(2**s)]+[0]*(s+1)
    if goal=='C':
        p[s]+=2
        p[s+1]-=3
    else:
        p[s+2]-=1
    q=[]
    for a in p[:-1]:
        t = a+(q[-1] if q else 0)
        require(t%2==0, ('division',p,q))
        q.append(t//2)
    require(p[-1]==-q[-1], ('remainder',p,q))
    while q[-1]==0:
        q.pop()
    return q

def interval_rows(k,s,goal):
    q = quotient(s,goal)
    d = len(q)-1
    require(2*d<=k//2, (k,d))
    def row(L,j):
        def one(i):
            w = unit(L,i)
            y = (0,)*(L+1)
            for c in reversed(q):
                y = tuple(t+c*z for t,z in zip(edge(y),w))
            h,b = C(L,s),cherry(w)
            return y[j]-(y[j-1] if j else 0)+sum(
                    (h[x]-2**s)*b[x] for x in range(j,s))
        return [one(i) for i in range(L+1)]
    for j in range(d+1):
        a,b = row(k,j),row(k-1,j)
        require(a==b+[0] and not any(a[2*d+1:]), ('row',k,s,goal,j))
        if j==0 and goal=='C':
            if s==2:
                require(a[:3]==[5,-5,3] and not any(a[3:]),a)
            continue # Section 4.8 uses the unrooted identity for s=4.
        require(all(sum(a[t:])>=0 for t in range(2*d+1)), ('suffix',k,s,goal,j))
    # Laurent coefficients of Q(X+1/X) and their differences.
    v = unit(k,k//2)
    y = (0,)*(k+1)
    for c in reversed(q):
        y = tuple(t+c*z for t,z in zip(edge(y),v))
    a = y[k//2:k//2+d+2]
    b = sub(a,a[1:])
    require(min(b[1:])>=0 and sum(b)>=0, ('far',s,goal,b))

def profiles(k,s,goal,par):
    # L=e_b+e_(k-b) is realized by w_i=1+min(i,k-i,b).
    r=k//2
    n=0
    for b in range(par,r+1,2):
        w=tuple(1+min(i,k-i,b) for i in range(k+1))
        ell=tuple(int(i==b)+int(i==k-b) for i in range(k+1))
        require(sub(tuple(2*t for t in w),edge(w))==ell, (k,b))
        t=cherry(w)
        target=steps(t,s) if goal=='C' else steps(w,s+2)
        diff=sub(mul(C(k,s),t),target)
        post=(s==1 and par==0)
        if post:
            require(diff[r]>=0, ('centre',k,b))
            diff=edge(diff)
        for j in range(r+1):
            a=parity(diff,j)
            if post and j==1:
                require(a=={0:2,2:-2,4:6}.get(b,8), ('exception',k,b,a))
            else:
                require(a>=0, ('parity',k,s,goal,par,b,j))
        n+=1
    return n

if __name__=='__main__':
    m=p=0
    for k in range(20,60,2):
        gradients(k)
        m+=mixed(k)
        for s in range(1,5):
            for goal in (['P'] if s%2 else ['P','C']):
                interval_rows(k,s,goal)
                for par in ([0,1] if s%2 else [int(goal=='P')]):
                    p+=profiles(k,s,goal,par)
    print('k=20,22,...,58: gradient and interval checks OK')
    print(f'Short mixed pairs={m}, parity profiles={p} OK')
