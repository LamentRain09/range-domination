// Exact dominance certificates for the BHM range problem.
// Build: g++ -O3 -std=c++17 cut.cpp -lgmpxx -lgmp -o cut
#include <algorithm>
#include <iostream>
#include <vector>
#include <cstdlib>
#include <cassert>
#include <stdexcept>
#include <gmpxx.h>
using namespace std;
using Z=mpz_class;
using Vec=vector<Z>;
struct Entry {Vec p,s;};
using List=vector<Entry>;
int k,r,q,w;
long long tested=0,peak=0,kept=0;
Vec edge(const Vec& p){
    Vec t(k+1);
    for (int c=0;c<2;++c){
        int b=c?q:0, n=k-c, d=n/2;
        for(int i=0;i<=d;++i){
            int up=i<d?i+1:(n&1?i:i-1);
            t[b+i]=p[b+up]; if(i)t[b+i]+=p[b+i-1];
        }
    }
    return t;
}
Vec prod(const Vec& a,const Vec& b){
    Vec t(k+1);
    for(int j=0;j<=k;++j)t[j]=a[j]*b[j];
    return t;
}
// Coordinates are indexed by distance to the nearest endpoint of the window.
// The lower score for a given ray is preferable.
Vec scores(const Vec& p) {
    Vec s;
    s.reserve(2*k+2);
    Z u=0,v=0,b[2]={0,0};
    if(k%2==0){
        u=p[r];b[r%2]=p[r];
        s.push_back(u);
        for(int i=r-1;i>=0;--i){
            u+=2*p[i];v+=2*p[q+i];b[i%2]+=2*p[i];
            s.push_back(u-v);
            // Section 3.2: B_0(5)=12/5 and B_1(5)=7/5 at k=6.
            // b already counts the two equal outer sites at depth i.
            if(k==6 && i==0) s.push_back(12*b[0]-14*p[0]);
            else if(k==6 && i==1) s.push_back(7*b[1]-4*p[1]);
            else s.push_back(b[i%2]);
        }
    } else {
        for(int i=r;i>=0;--i){
            u+=2*p[i];
            b[i%2]+=(i==r?1:2)*p[q+i];
            s.push_back(u);
            s.push_back(u-b[i%2]);
            if(i<r){
                s.push_back(u-b[1-i%2]);
                s.push_back(u-b[0]-b[1]);
            }
        }
    }
    return s;
}
bool leq(const Vec& a, const Vec& b) {
    for(int i=int(a.size())-1;i>=0;--i)if(a[i]>b[i])return false;
    return true;
}
void retain(List& a,Vec p){
    ++tested;
    Vec s=scores(p);
    for(auto& e:a)if(leq(e.s,s))return;
    a.erase(remove_if(a.begin(),a.end(),[&s](const Entry& e){return leq(s,e.s);}),a.end());
    a.push_back({move(p),move(s)});
}
Z count_cdf(const Vec& p){
    Z t=0;
    for(int j=0;j<=r;++j)t+=(2*j==k?1:2)*p[j];
    for(int j=0;j<=(k-1)/2;++j)t-=(2*j==k-1?1:2)*p[q+j];
    return t;
}
void run(int K,int M,int verbose){
    k=K; r=k/2; q=r+1;
    if(k<2||M<1)throw runtime_error("bad parameters");
    tested=peak=kept=0;
    Vec p(k+1,1);
    vector<Vec> ratio(M+1);
    vector<List> forest(M+1),arm(M+1);
    retain(forest[0],p);
    for(int m=1;m<=M;++m){
        p=edge(p);
        for(const auto& a:forest[m-1])retain(arm[m],edge(a.p));
        List& curr=forest[m];curr=arm[m];
        for(int j=1;j<m;++j)for(const auto& a:arm[j])for(const auto& b:forest[m-j])
            retain(curr,prod(a.p,b.p));
        Z f=count_cdf(p);
        bool eq=false;
        for(auto& e:curr){
            Z z=count_cdf(e.p);
            if(z<f)throw runtime_error("path inequality failed");
            if(z==f)eq=true;
        }
        if(!eq) throw runtime_error("path equality missing");
        // Exact upper bound for h_{k-1}(i)/h_k(i) on the retained list, rounded up on a fixed grid.
        Vec& z=ratio[m]; z.assign(k,0);
        for(auto& e:curr) for(int i=0;i<k;++i){
            int j=min(i,k-1-i);
            Z t=e.p[q+j]*10000000;
            t+=e.p[min(i,k-i)];t-=1;t/=e.p[min(i,k-i)];
            if(t>z[i])z[i]=t;
        }
        peak=max(peak,(long long)curr.size());kept+=curr.size();
        if(verbose && m%verbose==0)cerr<<k<<" "<<m<<" "<<curr.size()<<" "<<arm[m].size()<<" "<<tested<<endl;
    }
    Z worst=0;
    int x=0,y=0;
    for(int a=1;a<=M;++a)for(int b=max(a,M-a);b<=M;++b)for(int i=0;i<k;++i){
        Z z=ratio[a][i]*ratio[b][i];
        if(z>worst){worst=z;x=a;y=b;}
    }
    cout<<k<<" "<<M<<" "<<tested<<" "<<kept<<" "<<peak<<" "<<worst<<" "<<x<<" "<<y<<endl;
}
int main(int argc,char**argv){
    if(argc<3){cerr<<"Usage: cut K max_edges [progress_step] [last_K]\n";return 2;}
    int k0=atoi(argv[1]);int last=argc>4?atoi(argv[4]):k0;
    for(int i=k0;i<=last;++i)run(i,atoi(argv[2]),argc>3?atoi(argv[3]):0);
}
