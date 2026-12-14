# Stochastic Domination of the Range by Spanning Trees and Paths

**LamentRain — December 14, 2026**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25187766.svg)](https://doi.org/10.5281/zenodo.25187766)

Archived release: [v1.1.0 on Zenodo](https://doi.org/10.5281/zenodo.25187766). The DOI identifies the archived research materials, including both manuscripts and verification code.

A computer-assisted candidate proof of the strong Benjamini–Häggström–Mossel conjecture. This preprint has not been peer reviewed. Independent verification and critical feedback are welcome.

- [English manuscript (PDF)](BHM-range-EN.pdf)
- [中文论文 / Chinese manuscript (PDF)](BHM-range.pdf)
- [Verification scripts](checks/)
- [Computational logs](logs/)
- [Chinese Typst source](paper/main.typ)

Run `python verify.py --jobs 4` for the short verification route. Add `--full` to recompute all 177 table rows, or `--solvers` for the optional solver checks. The English PDF is supplied separately; `python build.py` rebuilds the Chinese manuscript only.

---
# 二分图随机标号的极差与路径比较

拉面雨（LamentRain） · 2026 年 12 月 14 日 · 中文预印本

[阅读论文 PDF](BHM-range.pdf) · [排版入口](paper/main.typ) · [复算入口](verify.py) · [短路线记录](logs/short-solvers.txt)

本文提出强 Benjamini–Häggström–Mossel 猜想的计算机辅助候选证明，尚未经同行评审。欢迎指出具体小节、公式或程序中的问题。

在有限连通简单二分图 G 上将一个顶点的标号固定为 0，从相邻标号恰差 1 的所有整数标号中均匀抽样。以 R 表示最大标号与最小标号之差。设 T 是 G 的任意生成树，Pₙ 是同阶路径。稿件要证明对每个整数 k 都有

$$
\Pr(R_G\le k)\;\ge\;\Pr(R_T\le k)\;\ge\;\Pr(R_{P_n}\le k).
$$

第 1 章的图到树比较是解析论证，也适用于固定的非空观察集。树到路径的论证从第 2 章开始。第 45 页的阈值总表给出两种核验方式。

## 阅读与复核

| 位置 | 关注点 |
| --- | --- |
| §1.1–1.3 | 一次增量替换的联合分布，以及带符号窗口求和后如何取差分 |
| §2.3 | 两棵七顶点树的局部移动使计数从 48 增到 50，同阶路径的计数为 44 |
| §3.2、§3.5 | k = 6 的加强筛选及 k = 3 的端点估计 |
| §4.1–4.9 | 三组偶数阈值比较、短臂计算和长臂估计 |
| §5.4、§6.3、§7.2 | 奇数阈值下的树形归约、区间边界与配对补偿 |
| §8.1–8.3 | 无界参数的仿射检验、主定理和等号情形 |
| 附录 A、B | 替代检验、额外的解析尾界、复算说明及文献 |

本版合并此前两篇论证。§3.5 将原来超出适用范围的端点不等式限定在 k ≥ 4，并单独证明 k = 3 所需的比例。§3.2 的筛选把 k = 6 的候选数从 145,493,731 降至 10,168,531。§7.2 展示一组四项合并的实际数值。附录 A 只替代指定范围内的有限计算，仍需正文给出的解析归约。

## 复算

请在本目录运行。需要 Python 3.10 或更新版本、支持 C++17 的 g++ 及 GMP 开发文件（含 gmpxx）。Debian 和 Ubuntu 可使用系统软件包 `g++` 和 `libgmp-dev`。默认复算只用 Python 标准库，保持断言开启，勿设置 `PYTHONOPTIMIZE`。编译临时程序时可用环境变量 `CXX` 指定编译器。

```sh
python verify.py --jobs 4
```

默认方式使用附录 A，重编译并比对 14 行，同时运行仿射、矩阵、局部系数与小图检查。日志末尾应出现 `All selected checks passed. Mode: short + Appendix A`。并行任务的完成顺序可能不同。可减小 `--jobs` 以降低资源占用。

| 命令 | 范围 |
| --- | --- |
| `python verify.py --python-only` | 检查记录的表及常数、矩阵和仿射计算。省略 C++ 重算与小图枚举 |
| `python verify.py --jobs 4` | 短路线，重算 8 行切分表和 6 行偶数表 |
| `python verify.py --full --jobs 4` | 重算全部 177 行，包括用于补充核对的 139 行有限阶表，耗时较长 |

如需额外核对 §6.3 中的边界情形，可在任一模式加上 `--solvers`。以下命令会安装本版记录所用的求解器版本，再重新导出并逐字节比对 17 份 SMT-LIB 输入，交给 Z3 和 cvc5 求解。

```sh
python -m pip install -r requirements-solvers.txt
python verify.py --jobs 4 --solvers
```

预期两套求解器对每份否定式都返回 `unsat`。二者使用相同的输入。计算结果仍依赖数学归约、形式化翻译和程序实现，不构成论文全文的形式化验证。

## 文件与数据

- [checks/finite](checks/finite) 内的 `cut.cpp`、`even.cpp`、`trees.cpp` 分别产生下面三张表。`bounds.py` 计算三角函数的有理界。`audit.py` 读取表格核对范围与常数。
- [checks/odd](checks/odd) 内的 `cones.py`、`endpoint.py` 分别检查 24,722 和 22,149 组仿射情形。`narrow.py` 检查初值和斜率。`direct.py` 复核五个小宽度的矩阵。可选的求解器输入见 [SMT](checks/odd/SMT)。
- [checks/short](checks/short) 对应附录 A。奇数脚本直接检查 k = 15、17、19，并用 21 交叉核对。偶数脚本逐一检查 20 至 58 的偶数宽度。

| 表 | 列的顺序 |
| --- | --- |
| [cuts.txt](checks/finite/cuts.txt) | k，最大边数 M，候选总数，各正边数层保留表长度之和，最大表长，10¹⁴ρ，取得上界的 a 和 b。k = 4 仅使用前五列 |
| [even.txt](checks/finite/even.txt) | k，截断位置 B，单下标与无序下标对的合计项数 |
| [counts.txt](checks/finite/counts.txt) | 与第一表前五列相同。21 ≤ k ≤ 159，最大边数为 160 |

本版运行了[短路线与双求解器核对](logs/short-solvers.txt)。[逐行来源](logs/table-sources.tsv) 中的 `revision` 表示本版重新生成的 14 行，`previous-run-unchanged` 表示此前逐行复算且本版未变的 163 行。唯一改动的表格行是切分表中的 k = 6。若要从头重建全部数据，请用 `--full`。

## 编译中文论文

直接打开随附 PDF 即可阅读。重新编译需要 Noto Serif CJK SC、Noto Sans CJK SC、DejaVu Sans 和 DejaVu Sans Mono，排版引擎还使用 Libertinus Serif 与 New Computer Modern Math。本版使用 Python 的 Typst 包。字体版本变化可能改变换行。

```sh
python -m pip install -r requirements-pdf.txt
python build.py
```

仓库文件完整性可在重编译前使用 `sha256sum -c SHA256SUMS` 核对。所有运行命令均从仓库根目录执行。论文与程序的推导、编写和整理使用了 ChatGPT 辅助。

## English summary

**Stochastic Domination of the Range by Spanning Trees and Paths**  
LamentRain · English and Chinese preprints · 14 December 2026

This manuscript proposes a computer-assisted proof of the strong BHM conjecture. The range is the maximum label minus the minimum. The first part compares a uniform pinned graph homomorphism with a walk on any spanning tree, even on a fixed nonempty observation set. The second compares a tree with a path of the same order at every integer threshold. The argument has not been peer reviewed.

Run `python verify.py --jobs 4` for the route using Appendix A. Add `--full` to rebuild all 177 table rows. The optional `--solvers` mode checks 17 shared formulas with Z3 and cvc5. The scripts verify the computational parts of the argument. The mathematical reductions and their translation into code still require independent review.
