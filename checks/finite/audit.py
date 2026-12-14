"""Check the recorded integer evidence and the analytic inequalities.
Run reproduce.py to recompute the raw tables, rather than simply reading them.
"""
from bounds import F,cos_bounds
from pathlib import Path
D=Path(__file__).resolve().parent
def records(name):
    return [tuple(map(int,s.split())) for s in (D/name).read_text().splitlines()]
def audit():
    assert __debug__
    # Section 3.2. At width 6 the minimum height relevant for z_1 is 5.
    x,y=F(1),F(1)
    for _ in range(5):
        x,y=1+y,2*x/(1+x)
    assert (x,y)==(F(12,5),F(7,5))
    # Section 3.5. At k=3 the two interior sites are reflected.
    w=[1]*4
    for _ in range(2):
        w=[x+y for x,y in zip([0]+w,w[1:]+[0])]
    assert w==[2,3,3,2] and 2*w[2]==3*w[0]
    print("Width 3 boundary and width 6 ratios verified")
    rows=records('counts.txt')
    assert len(rows)==139 and [x[0] for x in rows]==list(range(21,160))
    assert all(M==160 for k,M,*_ in rows)
    assert sum(x[2] for x in rows)==48188578
    ev=records('even.txt')
    assert [x[0] for x in ev]==list(range(8,61,2))
    assert all(b==(k+2)**2 and c==b+b*(b+1)//2 for k,b,c in ev)
    print('Finite levels:',len(rows),'thresholds,',sum(x[2] for x in rows),'entries tested')
    print('Even comparisons:',sum(x[2] for x in ev),'anchor pairs and single indices')
    rows=records('cuts.txt')
    # k -> guaranteed lower bound on eta in units of 1/10000
    etas={3:332,5:351,6:306,7:251,9:180,11:133,13:102,15:81,17:65,19:53}
    assert [row[0] for row in rows]==sorted([4]+list(etas))
    eps=F(1,50000)
    scale=10**20
    def cos_int(K,t):
        l,h=cos_bounds(K,t)
        return F(int(l*scale),scale),F(int(h*scale)+1,scale)
    for k,M,trials,kept,peak,rho,i,j in rows:
        if k==4:
            assert M==75 and trials==3501707
            continue
        K=k+2
        l,h=cos_int(K,1)
        _,c=cos_int(K,2)
        # Compare a power using only integers, with the base rounded up.
        s=10**10
        top=int(c*s/l)+1
        assert K*K*pow(top,M//3)*eps.denominator < pow(s,M//3)
        eta=F(etas[k],10000)
        assert F(rho,10**14)<eta
        need=(1+eps)/((1-eps)*(1-eta))
        if k%2:
            pl,pu=2*(1-h),2*(1-l)
            hl=1-pu*h/(1-pu)
            assert hl>0
            # h/(1+(1-p)h) is increasing in both arguments.
            gmin=1+pl*(1-pu)*(hl/(1+(1-pl)*hl))**2
            assert gmin>need
        else:
            assert k==6
            ul,uu=1-h*h,1-l*l
            g2min=(2*l/(2-ul))**2*(1-3*uu/2)/(1-ul)**2
            assert g2min>need**2
        print('k=%d, M=%d: rho=%d / 10^14 < %d / 10000 < eta'%(k,M,rho,etas[k]))
    # k=4. Bound phi rationally and remove roots by powers.
    a,b=F(1618033,10**6),F(1618034,10**6)
    assert a*a-a-1<0<b*b-b-1 and b*b<3
    assert 2/a<F('1.237') and F('1.237')**20<F(10,9)**41
    assert (4*b**76)**2 < F('0.0049')**2*64*3**75
    assert F('0.0049')*F('1.237')<F('0.0062')
    assert F('1.011')**2>F(49,48)
    assert F('1.05')**2<F(10,9) and F('4.05')/4>F('1.011')
    for x in (F('1.05'),F('4.05')):
        assert (x-F('1.011'))**10>F('0.0062')**10*x**41
    print('k=4 elementary bounds verified')
if __name__=='__main__':audit()
