// Exact dominance certificates for the BHM range problem.
// Build: g++ -O3 -std=c++17 trees.cpp -lgmpxx -lgmp -o trees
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
            s.push_back(b[i%2]);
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
        peak=max(peak,(long long)curr.size());kept+=curr.size();
        if(verbose && m%verbose==0)cerr<<k<<" "<<m<<" "<<curr.size()<<" "<<arm[m].size()<<" "<<tested<<endl;
    }
    cout<<k<<" "<<M<<" "<<tested<<" "<<kept<<" "<<peak<<endl;
}
int main(int argc,char**argv){
    if(argc<3){cerr<<"Usage: trees K max_edges [progress_step] [last_K]\n";return 2;}
    int k0=atoi(argv[1]);int last=argc>4?atoi(argv[4]):k0;
    for(int i=k0;i<=last;++i)run(i,atoi(argv[2]),argc>3?atoi(argv[3]):0);
}
