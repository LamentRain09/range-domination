// Infinite-length tests for the three even-threshold comparisons.
// Compile with g++ -std=c++17 -O3 even.cpp -lgmpxx -lgmp -o even
#include <iostream>
#include <vector>
#include <algorithm>
#include <stdexcept>
#include <gmpxx.h>
using namespace std;
using Z=mpz_class;
using V=vector<Z>; // folded, first wide, then narrow
int k,r,q,B;
V sig;
long long cnt=0;
V edge(const V& a) {
    V v(k+1);
    for(int c=0;c<2;c++){
        int d=(k-c)/2,b=c*q;
        for(int i=0;i<=d;i++){
            v[b+i]=a[b+(i<d?i+1:(c==0?i-1:i))];
            if(i)v[b+i]+=a[b+i-1];
        }
    }
    return v;
}
V mul(const V&a,const V&b){V v(k+1);for(int i=0;i<=k;i++)v[i]=a[i]*b[i];return v;}
// If t is unbounded (t+2j), obtain lower wide and upper narrow
// entries for a positive term. Reverse the bounds for a subtracted term.
V bound(const V&a,int sign) {
    V v(k+1);
    for(int c=0;c<2;c++){
        int b=c*q,d=(k-c)/2;
        bool upper=(sign<0)^bool(c);
        for(int i=0;i<=d;++i){
            Z z;
            for(int j=0;j<=d;j++){
                // At odd width a reflected index has opposite parity.
                if(c==0 && (i-j)%2)continue;
                Z y=a[b+j]*sig[b+i];
                Z den=(sig[b+j]+(upper?0:1));
                if(upper){y+=a[b+j];y+=den;y-=1;}
                y/=den;
                if(j<=1 && (c==0 || j==0))z=y;
                else if(upper?y>z:y<z)z=y;
            }
            v[b+i]=z;
        }
    }
    return v;
}
bool check(const V& x,const V& y,bool ext){
    ++cnt;
    Z u=0,v=0,par[2]={0,0};
    for(int i=r;i>=0;--i){
        Z t=x[i]-y[i];
        if(i!=r)t*=2;
        u+=t;
        if(i<r){
            v+=2*(x[q+i]-y[q+i]);
            if(u<v || (ext && u<0))return false;
        }
        if(i==0)par[0]=2*par[0]+t;
        else if(i==1)par[1]=4*par[1]+3*t;
        else par[i%2]+=t;
        if(par[i%2]<0)return false;
    }
    return true;
}
void run(){
    q=(r=k/2)+1;
    sig.resize(k+1);for(Z& z:sig)if(!(cin>>z)||z<1)throw runtime_error("bad sine bounds");
    int N=2*B+2;
    vector<V>P(N+1),C(N+1),p(N+1),c(N+1),lo(N+1);
    P[0]=V(k+1,1);
    for(int i=1;i<=N;++i)P[i]=edge(P[i-1]);
    C[2]=mul(P[1],P[1]);
    for(int i=3;i<=N;++i)C[i]=edge(C[i-1]);
    for(int i=B;i<=N;++i){p[i]=bound(P[i],-1);c[i]=bound(C[i],-1);lo[i]=bound(C[i],1);}
    cnt=0;
    for(int i=2;i<=B+1;++i){
        bool ext=i>=B;
        const V& a=ext?lo[i]:C[i];
        V w=mul(P[1],a);
        if(i%2==0)w=edge(w);
        int m=i+1+(i%2==0);
        if(!check(w,(ext?p:P)[m],ext)){
            cerr<<k<<" single "<<i<<endl;throw runtime_error("single");
        }
        for(int j=2;j<=i;++j){
            const V& b=j>=B?lo[j]:C[j];
            bool cherry=i%2==0 && j%2==0;
            const V& target=(cherry?(ext?c:C):(ext?p:P))[i+j];
            if(!check(mul(a,b),target,ext)){
                cerr<<k<<" double "<<i<<" "<<j<<endl;throw runtime_error("double");
            }
        }
    }
    cout<<k<<" "<<B<<" "<<cnt<<endl;
}
int main(){while(cin>>k>>B){if(k<8||k%2||B<4)throw runtime_error("parameters");run();}}
