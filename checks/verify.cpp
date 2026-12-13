// Finite checks for "Stochastic domination of the range by every spanning tree".
// LamentRain. C++17, standard library only. All comparisons use integer counts.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int max_n = 8;
constexpr int max_target = 5;
constexpr int max_source = 6;
constexpr int max_mask = 1 << max_n;
using Edge = std::pair<int, int>;
using Edges = std::vector<Edge>;
using Numbers = std::array<int, max_n>;
using Count = std::int64_t;

int bit_count(int x) {
    int count = 0;
    for (; x; x &= x - 1) ++count;
    return count;
}

// Precompute the index of the least significant set bit for every nonempty mark set.
const auto first = [] {
    std::array<int, max_mask> answer{};
    for (int w = 1; w < max_mask; ++w)
        answer[w] = (w & 1) ? 0 : 1 + answer[w / 2];
    return answer;
}();

std::string describe(const Edges& g) {
    std::ostringstream out;
    for (auto [x, y] : g) out << ' ' << x << '-' << y;
    return out.str();
}

// The output edges point away from vertex 0. Each parent precedes its children.
// For disconnected input the output spans just the component of 0.
Edges rooted_tree(const Edges& g) {
    int seen = 1;
    Edges tree;
    bool changed;
    do {
        changed = false;
        for (auto [x, y] : g) {
            if (seen & (1 << y)) std::swap(x, y);
            if ((seen & (1 << x)) && !(seen & (1 << y))) {
                tree.emplace_back(x, y);
                seen |= 1 << y;
                changed = true;
            }
        }
    } while (changed);
    return tree;
}

// Given an a-by-b binary adjacency matrix, minimize the column sequence
// over row permutations. Sorting the columns already minimizes over their
// permutations. Transposition is only needed when a == b.
int canonical(int mask, int a, int b, bool transpose) {
    std::vector<int> row(a), col(b);
    std::iota(row.begin(), row.end(), 0);
    int best = 1 << (a * b);
    do {
        std::fill(col.begin(), col.end(), 0);
        for (int j = 0; j < b; ++j)
            for (int i = 0; i < a; ++i) {
                int pos = transpose ? j * b + row[i] : row[i] * b + j;
                col[j] |= ((mask >> pos) & 1) << i;
            }
        std::sort(col.begin(), col.end());
        int key = 0;
        for (int c : col) key = (key << a) | c;
        best = std::min(best, key);
    } while (std::next_permutation(row.begin(), row.end()));
    return best;
}

template<class Visit>
void connected_bipartite_graphs(int n, Visit visit) {
    if (n == 1) {
        visit(Edges{}, Edges{});
        return;
    }
    for (int a = 1; a <= n / 2; ++a) {
        const int b = n - a;
        std::set<int> seen;
        for (int mask = 0; mask < (1 << (a * b)); ++mask) {
            if (bit_count(mask) < n - 1) continue;
            Edges g;
            for (int e = 0; e < a * b; ++e)
                if (mask & (1 << e)) g.emplace_back(e / b, a + e % b);
            Edges tree = rooted_tree(g);
            if (int(tree.size()) != n - 1) continue;
            int key = canonical(mask, a, b, false);
            if (a == b) key = std::min(key, canonical(mask, a, b, true));
            if (seen.insert(key).second) visit(g, tree);
        }
    }
}

struct Distribution {
    int total = 0;
    // cdf[W][k] counts labelings with marked range <= k.
    std::array<std::array<int, max_n>, max_mask> cdf{};

    Distribution(int n, const Edges& g, const Edges& tree) {
        if (int(tree.size()) != n - 1) throw std::runtime_error("Invalid tree order");
        Numbers f{};
        std::array<int, max_mask> lo{}, hi{};
        for (int signs = 0; signs < (1 << (n - 1)); ++signs) {
            int j = 0;
            for (auto [x, y] : tree) {
                f[y] = f[x] + (((signs >> j) & 1) ? 1 : -1);
                ++j;
            }
            bool valid = true;
            for (auto [x, y] : g)
                if (std::abs(f[x] - f[y]) != 1) {
                    valid = false;
                    break;
                }
            if (!valid) continue;
            ++total;
            for (int w = 1; w < (1 << n); ++w) {
                const int rest = w & (w - 1);
                const int z = f[first[w]];
                lo[w] = rest ? std::min(lo[rest], z) : z;
                hi[w] = rest ? std::max(hi[rest], z) : z;
                ++cdf[w][hi[w] - lo[w]];
            }
        }
        if (!total) throw std::runtime_error("No pinned labeling");
        for (int w = 1; w < (1 << n); ++w) {
            for (int k = 1; k < max_n; ++k) cdf[w][k] += cdf[w][k - 1];
            if (cdf[w][n - 1] != total) throw std::runtime_error("CDF total mismatch");
        }
    }
};

void compare(const Distribution& target, int image, const Distribution& source,
             int w, int m, const Edges& g, const Edges& t, const Numbers* p = nullptr) {
    // m is the tree order. Both ranges are bounded by m-1 along a homomorphism.
    for (int k = 0; k < m; ++k) {
        if (Count(target.cdf[image][k]) * source.total <
            Count(source.cdf[w][k]) * target.total) {
            std::ostringstream msg;
            msg << "G:" << describe(g) << "  T:" << describe(t);
            if (p) {
                msg << "  map:";
                for (int v = 0; v < m; ++v) msg << ' ' << (*p)[v];
            }
            msg << "  W mask=" << w << "  image mask=" << image << "  k=" << k;
            throw std::runtime_error(msg.str());
        }
    }
}

struct Totals {
    Count graphs = 0, trees = 0, triples = 0;
    Count maps = 0, noninjective = 0, marked_maps = 0;
};

void spanning_trees(int n, const Edges& g, const Distribution& target, Totals& row) {
    for (int mask = 0; mask < (1 << g.size()); ++mask) {
        if (bit_count(mask) != n - 1) continue;
        Edges t;
        for (int j = 0; j < int(g.size()); ++j)
            if (mask & (1 << j)) t.push_back(g[j]);
        Edges ordered = rooted_tree(t);
        if (int(ordered.size()) != n - 1) continue;
        Distribution source(n, t, ordered);
        if (source.total != (1 << (n - 1))) throw std::runtime_error("Tree count mismatch");
        ++row.trees;
        const int all = (1 << n) - 1;
        for (int w = 1; w <= all; ++w) compare(target, w, source, w, n, g, t);
        row.triples += all;
        if (g.size() > t.size() &&
            Count(target.cdf[all][1]) * source.total <= Count(source.cdf[all][1]) * target.total)
            throw std::runtime_error("Strictness failed on" + describe(g) + " for" + describe(t));
    }
}

// Parent labels are smaller than child labels. Every rooted tree has such
// a labeling. We count parent vectors, so isomorphic trees may occur.
void all_maps(int n, const Edges& g, const Distribution& target, Totals& counts) {
    std::array<std::vector<int>, max_n> adj;
    for (auto [a, b] : g) {
        adj[a].push_back(b);
        adj[b].push_back(a);
    }
    for (int m = 1; m <= max_source; ++m) {
        Edges t;
        auto choose_tree = [&](auto&& self, int v) -> void {
            if (v < m) {
                for (int parent = 0; parent < v; ++parent) {
                    t.emplace_back(parent, v);
                    self(self, v + 1);
                    t.pop_back();
                }
                return;
            }
            Distribution source(m, t, t);
            Numbers p{};
            std::array<int, 1 << max_source> image{};
            auto extend = [&](auto&& next, int u) -> void {
                if (u < m) {
                    const int parent = t[u - 1].first;
                    for (int x : adj[p[parent]]) {
                        p[u] = x;  // Repetitions, including backtracks, are allowed.
                        next(next, u + 1);
                    }
                    return;
                }
                const int all = (1 << m) - 1;
                for (int w = 1; w <= all; ++w) {
                    image[w] = image[w & (w - 1)] | (1 << p[first[w]]);
                    compare(target, image[w], source, w, m, g, t, &p);
                }
                ++counts.maps;
                if (bit_count(image[all]) < m) ++counts.noninjective;
                counts.marked_maps += all;
            };
            for (int root = 0; root < n; ++root) {
                p[0] = root;
                extend(extend, 1);
            }
        };
        choose_tree(choose_tree, 1);
    }
}

void chord_example() {
    Edges g{{0, 1}, {1, 2}, {2, 3}, {3, 4}, {4, 5}, {5, 0}, {1, 6}};
    constexpr int all = (1 << 7) - 1;
    const int expected[2][5] = {{0, 2, 20, 16, 2}, {0, 2, 20, 12, 2}};
    std::cout << "\nChord example\nGraph R1 R2 R3 R4 Total\n";
    for (int j = 0; j < 2; ++j) {
        if (j) g.emplace_back(0, 3);
        Distribution law(7, g, rooted_tree(g));
        if (law.cdf[all][0] || law.cdf[all][4] != law.total)
            throw std::runtime_error("Unexpected range in chord example");
        std::cout << (j ? 'H' : 'G');
        for (int k = 1; k <= 4; ++k) {
            const int count = law.cdf[all][k] - law.cdf[all][k - 1];
            if (count != expected[j][k]) throw std::runtime_error("Chord count mismatch");
            std::cout << ' ' << count;
        }
        std::cout << ' ' << law.total << '\n';
    }
}
} // namespace

int main() {
    try {
        Totals totals;
        std::cout << "Spanning trees\nn Graphs Trees MarkedTriples\n";
        for (int n = 1; n <= max_n; ++n) {
            Totals row;
            connected_bipartite_graphs(n, [&](const Edges& g, const Edges& tree) {
                Distribution target(n, g, tree);
                ++row.graphs;
                spanning_trees(n, g, target, row);
                if (n <= max_target) all_maps(n, g, target, totals);
            });
            totals.graphs += row.graphs;
            totals.trees += row.trees;
            totals.triples += row.triples;
            std::cout << n << ' ' << row.graphs << ' ' << row.trees << ' '
                      << row.triples << '\n';
        }
        std::cout << "Total " << totals.graphs << ' ' << totals.trees << ' '
                  << totals.triples << "\n\nTree homomorphisms\n"
                  << "MaxTarget MaxSource Maps Noninjective MarkedMaps\n"
                  << max_target << ' ' << max_source << ' ' << totals.maps << ' '
                  << totals.noninjective << ' ' << totals.marked_maps << '\n';
        chord_example();
        std::cout << "\nAll comparisons passed.\n";
        return EXIT_SUCCESS;
    } catch (const std::exception& e) {
        std::cerr << "Verification failed: " << e.what() << '\n';
        return EXIT_FAILURE;
    }
}
