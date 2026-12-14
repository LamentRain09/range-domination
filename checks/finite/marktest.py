"""Direct exhaustive verification of intermediate distributions under sign splitting."""
from check_split import samples,order
from itertools import combinations,product
from collections import Counter

def test():
    splits=thresholds=total=0
    for n in range(2,7):
        for a in range(1,n//2+1):
            cand=tuple(product(range(a),range(a,n)))
            for m in range(n,len(cand)+1):
                for G in combinations(cand,m):
                    observations=samples(n,G,0)
                    if not observations:continue
                    for T in combinations(G,n-1):
                        walk,adj=order(n,T,0)
                        if len(walk)<n: continue
                        par={u:next(v for v in adj[u] if walk.index(v)<walk.index(u)) for u in walk[1:]}
                        branch=walk[1:][::-1]
                        total+=1
                        last=None
                        for step in range(n):
                            cut=set(branch[:step])
                            hist=Counter()
                            for sign in product((-1,1),repeat=step):
                                forced=dict(zip(branch,sign))
                                for f in observations:
                                    y=[0]*n
                                    for u in walk[1:]:
                                        y[u]=y[par[u]]+(forced[u] if u in cut else f[u]-f[par[u]])
                                    hist[max(y)-min(y)]+=1
                            assert sum(hist.values())==len(observations)*(2**step)
                            dist=[sum(hist[r] for r in range(k+1)) for k in range(n)]
                            if last is not None:
                                splits+=1
                                for k in range(n):
                                    assert dist[k]<=2*last[k],(G,T,step,dist,last)
                                    thresholds+=1
                            last=dist
    print('Cyclic graph and spanning tree pairs:',total)
    print('Individual sign replacements:',splits,'threshold checks:',thresholds)
if __name__=='__main__':
    assert __debug__
    test()
