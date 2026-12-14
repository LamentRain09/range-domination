#let ink = rgb("#182d3c")
#let dark = rgb("#133c53")
#let accent = rgb("#006f68")
#let muted = rgb("#526c7a")
#let hair = rgb("#c2d6d9")
#let tint = rgb("#edf6f4")
#let sans(b) = text(font: ("DejaVu Sans","Noto Sans CJK SC"),b)
#let rule() = line(length:100%, stroke:0.55pt+hair)
#let rm=math.upright
#let qq=math.italic
#let nb=numbering
#let sections = (
  "随机极差与路径比较", "从图到任意生成树", "树上的计数与替换",
  "小阈值的比较", "偶数阈值", "奇数阈值的树形归约",
  "相邻窗口的区间比较", "窄窗口的奇偶比较", "有限核验与主定理",
  "附录 A　缩短计算的两条途径", "附录 B　补充结果与复算",
)
#let format(doc) = {
  set document(date:datetime(year:2026,month:12,day:14),title: "二分图随机标号的极差与路径比较", author: "拉面雨 (LamentRain)", keywords: ("随机图同态", "强 BHM 猜想", "stochastic domination", "graph-indexed random walks"))
  set page(width: 484pt,height:679pt,margin:(x:36pt,top:50pt,bottom:47pt),
    header: context [
      #set text(size:8.4pt,fill:muted)
      #let place=counter(page).get().first()
      #let last=query(heading.where(level:1)).filter(el => el.location().page() <= here().page())
      #let ttl=if last.len()>0 {last.last().body} else {[论文概览]}
      #if place>1 [
        #sans[#text(fill:accent,weight:"bold")[BHM]　/　随机标号的极差 #h(1fr) #ttl]
        #v(-1.8pt)
        #rule()
      ]
    ],
    footer: context [
       #rule()
       #v(0pt)
       #set text(size:8.3pt,fill:muted)
       #sans[拉面雨　/　LamentRain #h(1fr) 2026.12.14　　#text(fill:dark,weight:"bold")[#counter(page).display("1")]　/　#counter(page).final().first()]
    ])
  set text(font:("Libertinus Serif","Noto Serif CJK SC"),lang:"zh",size:11.45pt,fill:ink)
  set par(justify:true,leading:.86em,spacing:1em)
  set math.equation(numbering:none)
  show math.equation: set text(font:"New Computer Modern Math",size:12pt)
  show math.equation.where(block:true): set block(above:.68em,below:.68em)
  show raw: set text(font:"DejaVu Sans Mono",size:9pt,fill:dark)
  show link: set text(fill:accent)
  show heading.where(level:1): it => block(above:0pt,below:6pt)[#text(size:9.1pt,weight:"bold",fill:accent)[#sans(it.body)]]
  show heading.where(level:2): it => block(above:0pt,below:12pt)[#text(size:17.2pt,fill:dark,weight:"bold")[#sans(it.body)]]
  show table: set table(fill:(x,y)=>if y==0 {rgb("#e5f0f1")} else if calc.odd(y) {white} else {rgb("#f5f9f9")})
  doc
}
#let start(i) = {
  let hd=if i < 9 {str(i)+"　"+sections.at(i)} else {sections.at(i)}
  [#heading(level:1)[#hd]#label("ch"+str(i))]
}
#let head(num,body)={
  [#heading(level:2)[#text(fill:accent)[#num]　#body]#label("s"+num)]
}
#let sub(body)=block(above:12pt,below:8pt,sticky:true,inset:(bottom:2pt))[#text(size:11.7pt,weight:"bold",fill:accent)[#sans(body)]]
#let note(body)=block(width:100%,fill:tint,inset:(x:11pt,y:8pt),stroke:(left:2pt+accent),above:8pt,below:9pt,breakable:false,body)
#let small(body)=text(size:9.45pt,fill:muted,body)
#let tip(body)=block(above:9pt,below:0pt)[#small(body)]
#let tab(cols,..args)=block(width:100%, above:7pt,below:9pt)[
   #set text(size:10.3pt)
   #table(columns:cols,align:(x,y)=>if x==0 {left+horizon} else {center+horizon},
    inset:(x:6pt,y:5pt),stroke:(x,y)=>(bottom:.45pt+hair),..args)
]
#let see(n) = link(label("s"+n))[§#n]
#let chapter(n) = link(label("ch"+str(n)))[第 #n 章]
#let dotdiagram(pts, edges, size:3pt, special:(), faint:()) = {
  for (i,j) in edges {
    let (x,y)=pts.at(i)
    let (u,v)=pts.at(j)
    place(top+left,dx:x*1pt,dy:y*1pt,line(end:((u - x)*1pt,(v - y)*1pt),stroke:if (i,j) in faint {(paint:rgb("#83b9b2"),thickness:1.4pt,dash:"dashed")} else {1.45pt+dark}))
  }
  for (i,(x,y)) in pts.enumerate() {
    place(top+left,dx:x*1pt - size,dy:y*1pt - size,circle(radius:size,fill:if i in special {accent} else {white},stroke:1.35pt+(if i in special {accent} else {dark})))
  }
}
