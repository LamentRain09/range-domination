"""Whole-region affine check of the short parity tails, via fusion intervals.
Uses cones.A; this alternative to narrow.py also tests branch validity.
"""
from cones import A,O,low,high,ge,count,gaps,product,lru_cache,Counter
def odd(x):
    assert all(x[j]%2==0 for j in range(1,4))
    return x[0]%2
def constant(x):
    assert not any(x[1:])
    return x[0]
def same(x,y):
    if x[0]==y[0]:
        assert x==y
        return True
    assert (x-y).nn() or (y-x).nn()
    return False
@lru_cache(None)
def basis(r,p,q,path):
    m=[count(2*r,A(j),p,q) for j in range(6)]
    d=m[0] if odd(p) and odd(q) else O
    G=[-d,d]
    for x in range(3):
        v=(1+constant(low(A(x),p)))*(1+constant(low(A(x),q)))
        G.append(G[x]-2*(v-sum(m[:x+1],O)))
    contrib=[]
    for j in range(5):
        extra=(O if path else m[max(j-1,0)]+m[j+1]) if odd(p+q-j) else 2*m[j]
        contrib.append(2*G[j]+extra)
    return contrib
def components(a,r,mode,path):
    # yield tuples (deduction position, list of terms)
    if mode=='R':return [(None,[a])]
    if mode=='P':return [(None,[a])] if odd(a) else []
    if mode=='S':
        return [(O,[a])] if odd(a) and (path or ge(a,3)) else []
    if mode=='J':
        return [(O,[A(1)]),(A(2),[A(1),A(3)])] if same(a,O) and not path else []
    assert mode=='T'
    return [(a,[a-1,low(a+1,2*r-a-1)])] if ge(a,1) else []
def verify(r,X,Y,path):
    v=[O]*5
    for (a,P),(c,Q) in product(X,Y):
        for p,q in product(P,Q):
            for j,h in enumerate(basis(r,p,q,path)):v[j]+=h
        for j in range(5):
            for x,terms in [(a,Q),(c,P)]:
                if x is not None and ge(x,j) and not odd(x-j):
                    v[j]-=2*sum((low(x,t)+1 for t in terms),O)
            if a is not None and c is not None and same(a,c) and ge(a,j) and not odd(a-j):
                v[j]+=1+int(same(a,r))
    for f in v[2:]+[10*v[0]+18*v[2]+13*v[4],2*v[1]+v[3]]:
        assert f.nn(),(r,X,Y,path,f)
def main():
    checks=Counter()
    for x,y,z in gaps(10):
        r=x+y+z
        if not ge(r,10):continue
        for a,b in [(x,x+y),(x+y,x)]:
            for u,v in product('RSTJ','RSTJP'):
                X=components(a,r,u,v=='P');Y=components(b,r,v,v=='P')
                if not X or not Y:continue
                verify(r,X,Y,v=='P')
                checks['unbounded' if any(r[1:]) else 'finite']+=1
    print('endpoint',dict(checks),'OK')
if __name__=='__main__':main()
