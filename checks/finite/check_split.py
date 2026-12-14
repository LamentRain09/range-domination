"""Exact split checks for graph-indexed walks. Uses the Python standard library."""
from itertools import combinations,product
from functools import lru_cache
from collections import Counter
from math import prod
def order(n,edges,root):
    adj=[[] for _ in range(n)]
    for x,y in edges:
        adj[x].append(y)
        adj[y].append(x)
    seq=[root]
    for i in seq:
        for x in adj[i]:
            if x not in seq: seq.append(x)
    return seq,adj

def samples(n,edges,root):
    seq,adj=order(n,edges,root)
    if len(seq)<n: return []
    f=[None]*n
    f[root]=0
    out=[]
    def rec(i):
        if i==n:
            out.append(tuple(f))
            return
        v=seq[i]
        fixed=[f[w] for w in adj[v] if f[w] is not None]
        for x in range(max(fixed)-1,min(fixed)+2,2):
            f[v]=x
            rec(i+1)
        f[v]=None
    rec(1)
    return out

def check_bias():
    # Test the signed window statistic for all observation sets, including sets
    # that contain neither endpoint, on all connected fixed splits through n=6.
    graphs=edges=cases=negative=0
    for n in range(2,7):
        A=range(n)
        for a in range(1,n//2+1):
            candidates=tuple(product(range(a),range(a,n)))
            for m in range(n-1,len(candidates)+1):
                for G in combinations(candidates,m):
                    allf=samples(n,G,0)
                    if not allf:continue
                    graphs+=1
                    for edge in G:
                        for y,x in [edge,edge[::-1]]:
                            edges+=1
                            for mask in range(1,2**n):
                                W=[i for i in A if mask>>i&1]
                                c=Counter()
                                for f in allf:
                                    lo=min(f[i] for i in W)-f[y]
                                    hi=max(f[i] for i in W)-f[y]
                                    c[lo,hi]+=f[x]-f[y]
                                for b in range(0,n):
                                    for l in range(b,2*b+1):
                                        k=l-b
                                        low=-k
                                        prev=sum(v for (mi,ma),v in c.items() if mi>=low and ma<=b)
                                        nex=sum(v for (mi,ma),v in c.items() if mi>=low and ma<=b+1)
                                        assert 0<=prev<=nex
                                        cases+=1
                                # Also include windows entirely above 0.
                                for low in range(1,n):
                                    prev=0
                                    for hi in range(low,n):
                                        cur=sum(v for (mi,ma),v in c.items() if mi>=low and ma<=hi)
                                        assert prev<=cur
                                        prev=cur
                                        negative+=1
    print('Connected graphs with a fixed bipartition:',graphs)
    print('Directed edges:',edges,'window checks:',cases,'positive lower endpoint checks:',negative)
def check_spanning():
    graphs=pairs=sets=thresholds=0
    first=None
    for n in range(2,7):
        for a in range(1,n//2+1):
            cand=tuple(product(range(a),range(a,n)))
            @lru_cache(None)
            def law(E):
                fs=samples(n,E,0)
                if not fs:return None
                traces={}
                for mask in range(1,2**n):
                    W=[i for i in range(n) if mask>>i&1]
                    if len(W)<2:continue
                    rr=Counter(max(f[i] for i in W)-min(f[i] for i in W) for f in fs)
                    c=0
                    vals=[]
                    for k in range(n-1):
                        c+=rr[k]
                        vals.append(c)
                    traces[mask]=vals
                return len(fs),traces
            for m in range(n-1,len(cand)+1):
                for G in combinations(cand,m):
                    result=law(G)
                    if result is None: continue
                    graphs+=1
                    c,gg=result
                    for T in combinations(G,n-1):
                        out=law(T)
                        if out is None:continue
                        b,tt=out
                        assert b==1<<(n-1)
                        pairs+=1
                        for W in gg:
                            sets+=1
                            for k,(x,y) in enumerate(zip(gg[W],tt[W])):
                                assert x*b>=y*c,(n,G,T,W,k,x,b,y,c)
                                thresholds+=1
            law.cache_clear()
    print('Marked subsets. Graphs, spanning pairs, subset cases, threshold checks:',graphs,pairs,sets,thresholds)
if __name__=='__main__':
    assert __debug__
    check_bias()
    check_spanning()
