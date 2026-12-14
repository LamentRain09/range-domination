#import "style.typ": *
#start(10)
#head("B.1")[补充结果　大偏差区间的解析估计]
令 $m=n-1$，$h=k+1$。记 $p_s=Pr(R_(P_(s+1))>=h)$，对树 $T$ 记 $p(T)=Pr(R_T>=h)$。本节和下节独立证明一项包括奇数 $k$ 的结论。
#note[*补充命题*　设 $m>=1$ 且 $h>=1$。若 $9h^2>=5m^2+4m$，则对任意 $m$ 条边的树有 $p(T)<=p_m$。结合定理一，此结论也适用于同阶连通二分图。]

#sub[路径尾概率的精确公式]
只需考虑 $h<=m$。$m<=2$ 时树就是路径。以下 $m>=3$，故 $h>ceil(m/2)$。记 $q_(s)(i)$ 为独立公平正负一步走 $s$ 步后到达 $i$ 的概率。对 $0<=s<=m$ 有
$ frac(p_s,2)=sum_(i>=h) (q_(s)(i)+2q_(s)(i+1)+q_(s)(i+2)). $
将路径在中点附近分为长 $a,b$ 的两段，$a,b<h$。从公共点向外看，两侧独立。极差达到 $h$ 只能跨两段，两个方向不可能同时发生，否则两段各自的极差之和至少是 $2h>s$。一个方向的概率等于两段独立最大值之和至少为 $h$ 的概率，其中一侧整体反号。由首次到达某级后反射余步，长 $a$ 的最大值恰为 $j>=0$ 的概率是 $q_(a)(j)+q_(a)(j+1)$。卷积时允许负下标也不影响结果，因为另一段长度小于 $h$。于是得到上式。

#sub[减少两步的代价]
若 $2<=s<=m$，对 $i>=h$ 且 $q_(s)(i)>0$，二项式系数给出
$ frac(q_(s-2)(i),q_(s)(i))=frac(s^2-i^2,s(s-1))<=frac(4,9). $
最后一步来自 $9h^2>=5s^2+4s$。零概率项也满足相应不等式。因此 $p_(s-2)<=frac(4,9) p_s$。

#sub[减少一步的代价]
再设 $h<=s<=m$，取 $t=h-1$ 或 $h$，使其与 $s-1$ 同奇偶。记 $q=q_(s-1)(t), r=q_(s-1)(t+2)$。从 $t$ 起，同奇偶相邻质量的比值至多 $(s-h)/(s+h)<1/6$。故 $frac(p_(s-1),2)<=q+frac(4q,5)$。把一步递推代入上式求和，得 $frac(p_s-p_(s-1),2)=frac(q-r,2)>=frac(5q,12)$。从而 $p_(s-1)<=frac(6,7) p_s$。当 $s<h$ 时结论显然。
#pagebreak()
#head("B.2")[补充结果　删去短外臂的归纳]
#sub[条件独立给出的系数]
设一个分叉点有两条外臂，长度为 $a<=b$，且 $a+b<h$。删去较短一臂，保留分叉点，得到 $T'$。则
#note[$ p(T)<=(2-2^(-a)) p(T'). $]
固定两臂之外全部增量。分别记余树连同其中一臂的极差达到 $h$ 的条件概率为 $u,v$，次序为先短后长。较长的臂包含相同分布的前 $a$ 步，所以 $u<=v$。由于两臂之间的距离不超过 $a+b$，全树达到阈值恰是这两个事件的并。两者条件独立，故其概率为 $v+u(1-v)$。若 $u>0$ 则 $u>=2^(-a)$，于是 $v+u(1-v)<=v(2-v)<=(2-2^(-a))v$。若 $u=0$ 结论也成立。取期望即得。

#sub[完成归纳]
对 $m$ 归纳，固定 $h$。只有一个分叉点时，可沿任意一条外臂把另一臂移到末端。#see("2.3")配对公式中 $W$ 是单点，$U,V$ 的根向量是若干路径向量的乘积。对 $k<=2$ 已知结论。#see("4.2")开头的路径差分比较不要求 $k$ 为偶数，且对逐点乘积保持。这由 $u_j v_j-u_i v_i=u_(j)(v_j-v_i)+v_(i)(u_j-u_i)$ 得到。两窗口各自按反射配对，左半部的每个旧项都不超过相应新项，故移动时 $N_k$ 不增。每次少一片叶子，最终得到路径。这也可直接使用 [2]。

至少有两个分叉点时，取连接所有分叉点的最小子树的两个叶端。它们各有至少两条外臂，四臂边集互不相交，故一端可选 $a+b<=m/2<h$。若 $a>=2$，由删臂界、归纳及路径尾概率随步数不减，
$ p(T)<=2 p_(m-2)<=frac(8,9)p_m. $
若 $a=1$，则删臂代价至多 $3/2$，且至少还剩一个分叉点。可再选一对总长小于 $h$ 的外臂。仍有至少两个分叉点时同上，仅剩一个时选其最短的两臂，总长至多 $frac(2(m-1),3)<h$。

令第二次删去的长度为 $c$。若 $c=1$，上界为 $(3/2)^2 p_(m-2)<=p_m$。若 $c=2$，上界为 $frac(21,8) p_(m-3)<=frac(21,8) dot frac(6,7) dot frac(4,9)p_m=p_m$。若 $c>=3$，上界为 $3 p_(m-4)<=3(4/9)^2 p_m$。所有更小边数都满足同一阈值条件，归纳完成。

#pagebreak()
#set text(size:12.15pt)
#set par(leading:.97em,spacing:1.15em)
#head("B.3")[复算范围与程序入口]
在源码包根目录运行下列命令。默认路线使用附录 A。所有模式都要求启用 Python 断言。C++ 表格需要 C++17 与 GMP 的 C++ 接口。
#note[#raw("python verify.py --jobs 4")\
按 #see("8.3") 的短路线重算 14 行，同时运行附录 A 和无界参数检验。]
#sub[两条路线各自需要哪些表]
#tab((1.05fr,1.14fr,1.62fr),[文件与行数],[短路线重算],[完整复算的范围],
 [#raw("cuts.txt")　11],[4、6 及奇数 3 至 13],[4、6 及奇数 3 至 19],
 [#raw("even.txt")　27],[偶数 8 至 18],[偶数 8 至 60],
 [#raw("counts.txt")　139],[无须重算],[21 至 159，各至 160 边])
指定 #raw("--full") 后重新生成 177 行并逐项比对。最后一表独立核对了 48,188,578 个候选，作为小阶数的补充检查。偶数 60 同时落在解析范围内。$k=4$ 只需第一表的前五列。#raw("--python-only") 读取现有表格，不重新计算这些行。
#sub[程序与论证的对应关系]
#raw("checks/finite/")　#raw("cut.cpp") 实现 #see("3.1")–#see("3.2") 及比例计算。#raw("even.cpp") 检查 #see("4.4") 的有限比较。#raw("bounds.py") 用 Machin 公式与交错级数的有理界控制圆周率及三角函数。#raw("audit.py") 验证表的范围、常数及比例。

#raw("checks/short/")　#raw("check_odd.py") 实现 #see("A.1")，另核对七顶点例子、$k=3$ 边界和端点配对。#raw("check_even.py") 实现 #see("A.2")。

#raw("checks/odd/")　#raw("cones.py") 与 #raw("endpoint.py") 实现第 8 章的仿射检验。#raw("direct.py") 直接检查宽度 21、23、25、27、29 的矩阵，所列五个宽度只作交叉核对。
#tip[加上 #raw("--solvers") 可重新导出 17 个否定命题，分别用 Z3 与 cvc5 检查不可满足性。二者使用相同的形式化输入，仍需独立核对数学命题到程序的翻译。]
#pagebreak()
#head("B.4")[参考文献与版本说明]
#set text(size:11.8pt)
#set par(leading:.96em,spacing:1.3em)
#let cite(n,body)=block(width:100%,above:13pt,below:13pt,inset:(bottom:4pt))[#grid(columns:(25pt,1fr), text(weight:"bold", fill:accent)[[#n]],body)]
#cite(1)[I. Benjamini, O. Häggström and E. Mossel. #link("https://doi.org/10.1006/jctb.1999.1931")[On random graph homomorphisms into $bb(Z)$.] _Journal of Combinatorial Theory, Series B_ *78* (2000), 86–114.]
#cite(2)[A. Berger, C. Ji and E. Metz. #link("https://doi.org/10.1016/j.ejc.2019.06.003")[On the distribution of range for tree-indexed random walks.] _European Journal of Combinatorics_ *81* (2019), 256–264.]
#cite(3)[Y. Zhu. #link("https://arxiv.org/abs/2609.19728")[Paths maximize the expected range of graph-indexed random walks.] arXiv:2609.19728 (2026).]
#cite(4)[C. M. Fortuin, P. W. Kasteleyn and J. Ginibre. #link("https://doi.org/10.1007/BF01651330")[Correlation inequalities on some partially ordered sets.] _Communications in Mathematical Physics_ *22* (1971), 89–103.]
#cite(5)[P. Csikvári and Z. Lin. #link("https://doi.org/10.1137/140993995")[Homomorphisms of trees into a path.] _SIAM Journal on Discrete Mathematics_ *29* (2015), 1406–1422. 参见引理 4.12。]
#v(9pt)
#sub[与既有结论的关系]
文献 [3] 比较期望，这里考察每个阈值的概率。文献 [5] 中到路径的同态总数对应 #see("2.1") 的 $F_k$。为得到极差的分布函数，需要进一步比较相邻两个宽度的计数差。
#v(9pt)
#rule()
#sub[版本说明]
本文为 2026 年 12 月 14 日的研究预印本，署名拉面雨（LamentRain）。数学推导、程序编写与文字整理使用了 ChatGPT 辅助。本文所给证明尚未经同行评审。

源码包包含逐节排版源文件、整数检验程序、参考表和运行记录。独立复核时，可先检查 #see("2.2") 中外部树的表示、#see("5.4") 中两种合并的覆盖范围、#see("7.2") 中的配对，以及 #see("8.2") 中仿射区域的参数化。
