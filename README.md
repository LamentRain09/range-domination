# Stochastic domination of the range by every spanning tree

**LamentRain (拉面雨)** · Preprint · 14 December 2026

[Read the paper](range-domination.pdf) · [LaTeX source](range-domination.tex) · [中文说明](README.zh-CN.md) · [Verification code](checks/verify.cpp)

## Result

Choose a uniform integer labeling of a finite connected bipartite graph $G$, with one vertex pinned at zero and adjacent labels differing by exactly one. The range on a nonempty set $W$ is its largest label minus its smallest.

For **every spanning tree** $T$ of $G$, every fixed nonempty set $W$ of vertices and every integer $k$, the graph and tree labelings satisfy

$$
\Pr\bigl(R_W(f_G)>k\bigr)\leq \Pr\bigl(R_W(f_T)>k\bigr).
$$

Theorem 1 also allows any homomorphism $p:T\to G$ from a finite tree. In that case we compare the range of $f_G\circ p$ on $W\subseteq V(T)$ with the range of a walk on $T$ with independent fair signs. The map may identify vertices. Each choice of marks gives a separate comparison in distribution.

## Scope

The theorem reduces the strong Benjamini–Häggström–Mossel range conjecture to the case of trees. The remaining step is the comparison of an arbitrary tree with a path of the same order at every threshold.

- Combining the theorem with [Wu, Xu and Zhu, Corollary 2.12](https://www.zhuyinfeng.org/Data/Preprints/MJCNT16.pdf) gives another proof of the [expectation bound established by Zhu](https://arxiv.org/abs/2609.19728).
- By [Berger, Ji and Metz, Theorem 5](https://doi.org/10.1016/j.ejc.2019.06.003), a path dominates every spider of the same order. Theorem 1 extends this conclusion to graphs with a spanning spider, including graphs with a Hamilton path.
- A single added edge can increase a range tail. In the seven-vertex example in Section 2, the chance of a range of at least four rises from 1/20 to 1/18.

## Reproduce the checks

Run the following commands separately from the repository root. The check uses Make, a C++17 compiler and `diff`. The PDF build uses pdfLaTeX with the AMS packages, mathpazo, helvet, TikZ, booktabs, microtype, fancyhdr, titlesec, geometry and hyperref. The figures and bibliography are embedded in the source.

```sh
make check
make paper
```

The verifier computes exact integer counts and compares its output with [the recorded run](checks/expected.txt). It needs no external graph data.

| Test | Scope | Cases |
| --- | --- | ---: |
| Spanning trees | 254 connected bipartite graphs up to isomorphism through order 8, every spanning tree and nonempty mark set | 6,473,619 |
| Tree homomorphisms | Target graphs through order 5, trees through order 6, every map and nonempty mark set | 10,710,983 |
| Chord example | Two full histograms, before and after adding the edge | 2 |

The second test counts trees by parent lists with parents numbered before their children. The 179,503 maps include 178,468 noninjective ones. Isomorphic source trees may appear more than once. The two enumeration tests overlap. These finite checks are independent of the proof.

## Citation

LamentRain. *Stochastic domination of the range by every spanning tree*. Preprint, 14 December 2026. [Citation metadata](CITATION.cff)

ChatGPT assisted with the proof exposition, literature search and verification code.
