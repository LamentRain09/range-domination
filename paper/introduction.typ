#import "style.typ": *
#text(fill:accent,size:10pt,weight:"bold")[#sans[概率论与组合数学　/　研究预印本]]
#v(7pt)
#text(size:24pt,fill:dark,weight:"bold")[#sans[二分图随机标号的极差与路径比较]]
#v(4pt)
#text(size:13pt,fill:accent)[#sans[强 Benjamini–Häggström–Mossel 猜想的计算机辅助候选证明]]
#v(8pt)
#text(size:12.3pt,weight:"bold")[拉面雨　LamentRain]
#h(1fr)
#text(size:10pt,fill:muted)[2026 年 12 月 14 日]
#v(3pt)
#rule()
#v(3pt)

*摘要*　对有限连通简单二分图，固定一个顶点的整数标号为零，要求相邻顶点的标号恰差 1。在所有合法标号中等概率抽取一份，记最大值与最小值之差为极差。本文提出一个逐阈值比较的证明。先逐条替换树边上的增量，借助 FKG 不等式将一般图归约到任意生成树。再按阈值的大小与奇偶性分类，用有根树替换和路径矩阵的非负展开，把无界树阶的比较归结为解析不等式与有限整数检验。

#v(4pt)
#note[*主定理（候选）*　设 $G$ 有 $n$ 个顶点，$T$ 为其任意生成树，$P_n$ 为有 $n$ 个顶点的路径。对于每个整数 $k$，有
$ Pr(R_G<=k) >= Pr(R_T<=k) >= Pr(R_(P_n)<=k). $
等价地，$R_G<=_(rm("st")) R_T<=_(rm("st")) R_(P_n)$。]
#v(5pt)
#let six=((12,30),(43,9),(71,30),(43,51),(101,9),(101,51))
#let t=((0,1),(1,2),(2,3),(2,4),(2,5))

#let path=range(6).map(i=>(6+20*i,30))
#let panel(b,caption)=block(width:120pt)[#box(width:120pt,height:62pt,b)#align(center)[#text(size:10pt,fill:muted)[#caption]]]
#align(center)[
#grid(columns:(120pt,120pt,120pt),gutter:13pt,
 panel(dotdiagram(six,t+((3,0),),faint:((3,0),),special:(2,)),[二分图 $G$]),
 panel(dotdiagram(six,t,special:(2,)),[一棵生成树 $T$]),
 panel(dotdiagram(path,range(5).map(i=>(i,i+1))),[同阶路径 $P_n$]))
]
#tip[图 1　六个顶点的示例。左图虚线标出生成树以外的边。三幅图分别在各自的合法标号中均匀抽样。]
#v(1fr)
#note[*阅读指引*　#link(<ch1>)[图到树]　#link(<ch2>)[树上计数]　#link(<s8.3>)[阈值总表]　#link(<sB.3>)[复算说明]]
#v(6pt)
#text(size:9.8pt,fill:muted)[*版本说明*　本文为未经同行评审的研究草稿。图到生成树的论证完全解析。树到路径的论证含计算机核验。文末给出复算范围、程序入口及替代核验方法。]
#pagebreak()
#text(size:18pt,weight:"bold",fill:dark)[#sans[问题、证明路线与目录]]
#v(10pt)
设 $W$ 为非空顶点集，记 $R_W(f)=max_(v in W)f(v)-min_(v in W)f(v)$。若 $W=V(G)$，简写为 $R_G$。因图连通，全图出现的不同整数个数为 $R_G+1$。本文均使用差值约定。
#v(4pt)
#sub[两个独立命题]
*定理一（生成树比较）*　对任意生成树和任意固定的非空观察集 $W$，图上标号的 $R_W$ 在随机序下不大于树上标号的 $R_W$。第 1 章证明更一般的树同态版本。

*定理二（路径比较）*　对任意 $n$ 阶树 $T$ 和任意整数 $k$，有 $Pr(R_T<=k)>=Pr(R_(P_n)<=k)$。第 2 章建立通用工具。第 3 章处理 $k=4,6$ 及 $3$ 到 $19$ 的奇数，第 4 章处理偶数 $k>=8$，第 5–8 章处理奇数 $k>=21$。$k<=2$ 见 #see("2.2")。
#let row(i,what)=context {
  let target=label("ch"+str(i))
  let pg=counter(page).at(target).first()
  let tag=if i < 9 {str(i)} else if i==9 {"A"} else {"B"}
  let ttl=if i < 9 {sections.at(i)} else {sections.at(i).split("　").last()}
  link(target,block(width:100%,above:0pt,below:0pt,inset:(y:6.7pt),stroke:(bottom:0.4pt+hair))[
  #grid(columns:(22pt,164pt,1fr,22pt),align:(left+horizon,left+horizon,left+horizon,right+horizon),
    text(fill:accent,weight:"bold",size:10pt)[#tag],text(fill:dark,size:10.35pt)[#ttl],text(size:9.7pt,fill:muted)[#what],text(size:10pt,weight:"bold",fill:accent)[#pg])
  ])
}
#v(11pt)
#for (j,txt) in ("窗口偏差与增量替换","任意外部树下的判据","有限递推与大树切分","三种分支比较","两种合并与矩阵展开","宽度增加时的边界项","端点成组与内部下界","参数覆盖、推论与等号","缩短三个奇数及中等偶数的复算","解析尾界、程序与参考文献").enumerate() {row(j+1,txt)}
#v(12pt)
#note[*从一个反例读起*　#see("2.3") 的两棵七顶点树只相差一次分支移动。在 $k=3$ 时，极差不超过 3 的标号数却从 48 增至 50。#see("7.2") 解释了将若干项一起比较的必要性。]
#v(1fr)
#tip[*文献位置*　Benjamini、Häggström 和 Mossel [1] 研究图同态诱导的随机游走。Berger、Ji 和 Metz [2] 在标准模型下证明了蜘蛛树情形，在允许零步的模型下处理了所有树。Zhu [3] 证明了标准模型的期望比较。本文以标准模型的整个极差分布为对象。]
