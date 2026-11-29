---
tags:
  - binary-search
  - searching
slug: binary-search
---

# Binary Search

Binary search finds the boundary of a **monotone predicate**: given a predicate $P$ on an ordered range such that $P$ is false up to some point and true from then on, it finds that point using $O(\log n)$ evaluations of $P$. Searching a sorted array for a value is the special case $P(i) = [a_i \ge x]$.

!!! abstract "Summary"
    - Works whenever the answer space looks like `F F F ... F T T ... T`.
    - Cost: $O(\log N \cdot \text{cost}(P))$, where $N$ is the size of the search range.
    - Two uses: **searching in a sorted array**, and **binary search on the answer**.

## Idea

Suppose $P : \{lo, lo+1, \dots, hi-1\} \to \{\text{false}, \text{true}\}$ is monotone, meaning

$$
P(i) = \text{true} \;\Rightarrow\; P(j) = \text{true} \quad \text{for all } j \ge i.
$$

We want the smallest index $i$ with $P(i)$ true, or $hi$ if there is none. Look at the middle element:

- If $P(mid)$ is true, the answer is at $mid$ or to its left, so discard everything to the right.
- If $P(mid)$ is false, the answer is strictly to the right of $mid$.

Either way the range at least halves, so after about $\log_2 N$ steps it is empty.

## The invariant

We keep a **half-open** interval $[lo, hi)$ and maintain:

!!! tip "Invariant"
    1. $P(i)$ is false for every index $i < lo$.
    2. $P(i)$ is true for every index $i \ge hi$ (where $P(hi)$ is treated as true even if $hi$ is out of range).

When the loop ends with $lo = hi$, the two conditions pin the first true index at exactly $lo$.

??? note "Proof of correctness"
    **Initialization.** With $lo$ and $hi$ at the ends of the range, both conditions hold vacuously.

    **Maintenance.** Let $mid = lo + \lfloor (hi - lo)/2 \rfloor$, so $lo \le mid < hi$.

    - If $P(mid)$ is true, we set $hi \leftarrow mid$. By monotonicity every $i \ge mid$ is true, so condition 2 still holds, and condition 1 is untouched.
    - If $P(mid)$ is false, we set $lo \leftarrow mid + 1$. By monotonicity every $i \le mid$ is false, so condition 1 still holds, and condition 2 is untouched.

    **Termination.** In the first case $hi$ strictly decreases, since $mid < hi$. In the second, $lo$ strictly increases. So $hi - lo$ decreases every iteration, and the loop stops with $lo = hi$.

    **Conclusion.** Conditions 1 and 2 at $lo = hi$ say that all indices before $lo$ are false and all from $lo$ onward are true, so $lo$ is the first true index. $\blacksquare$

## Implementation

A single template covers almost every use. It returns the first index in $[lo, hi)$ where `pred` is true, or `hi` if none.

```cpp
// Precondition: pred is monotone on [lo, hi): F...F T...T
template <class T, class Pred>
T first_true(T lo, T hi, Pred pred) {
    while (lo < hi) {
        T mid = lo + (hi - lo) / 2;   // avoids overflow of lo + hi
        if (pred(mid)) hi = mid;
        else lo = mid + 1;
    }
    return lo;
}
```

The usual searches in a sorted array `a` of length `n` are special cases:

```cpp
// lower_bound: first i with a[i] >= x   (n if none)
int lb = first_true(0, n, [&](int i) { return a[i] >= x; });

// upper_bound: first i with a[i] > x    (n if none)
int ub = first_true(0, n, [&](int i) { return a[i] > x; });

// x is present iff lb < n && a[lb] == x
// count of x = ub - lb
```

The standard library has the same functionality: `std::lower_bound`, `std::upper_bound`, and `std::binary_search`.

### Worked example

Find `lower_bound` of $x = 5$ in $a = [1, 3, 3, 5, 8, 9, 12]$ with $n = 7$. The table below traces each iteration.

<!-- Visualizer goes here once built (visualizer.md, milestone V6):
[Binary search trace](viz/binary-search.json){ .px-viz }
-->

| step | $lo$ | $hi$ | $mid$ | $a[mid]$ | $a[mid] \ge 5$? | action |
|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| 1 | 0 | 7 | 3 | 5 | yes | $hi \leftarrow 3$ |
| 2 | 0 | 3 | 1 | 3 | no | $lo \leftarrow 2$ |
| 3 | 2 | 3 | 2 | 3 | no | $lo \leftarrow 3$ |

Now $lo = hi = 3$, so the answer is index $3$ (the value $5$).

## Binary search on the answer

The same template works when there is no array at all, as long as you can write a **feasibility check** that is monotone in the answer. The recipe:

1. Define $P(v)$ = "is $v$ enough?" (or "is $v$ achievable?").
2. Argue monotonicity: if $v$ works, then every larger $v$ works (or the reverse, which you handle by flipping the predicate).
3. Pick bounds where $P(hi)$ is surely true.
4. Binary search for the smallest $v$ with $P(v)$ true.

!!! example "Example: Factory Machines"
    There are $n$ machines, where machine $i$ makes one product every $k_i$ seconds. What is the minimum time to make $t$ products?

    Let $P(T)$ be "the machines can make at least $t$ products within $T$ seconds", i.e.

    $$
    \sum_{i=1}^{n} \left\lfloor \frac{T}{k_i} \right\rfloor \ge t.
    $$

    More time never hurts, so $P$ is monotone, and the answer is the first $T$ where $P$ holds.

    ```cpp
    using ll = long long;

    ll solve(const vector<ll>& k, ll t) {
        auto ok = [&](ll T) {
            ll made = 0;
            for (ll ki : k) {
                made += T / ki;
                if (made >= t) return true;   // early exit also prevents overflow
            }
            return false;
        };
        ll hi = *min_element(k.begin(), k.end()) * t;   // fastest machine alone suffices
        return first_true<ll>(1, hi + 1, ok);
    }
    ```

### Real-valued answers

For continuous answers, loop a fixed number of times instead of comparing endpoints:

```cpp
double lo = 0, hi = 1e9;
for (int it = 0; it < 100; ++it) {
    double mid = (lo + hi) / 2;
    if (pred(mid)) hi = mid;
    else lo = mid;
}
// answer is hi (or lo); both are within ~1e9 / 2^100
```

A fixed iteration count is safer than `while (hi - lo > eps)`, which can loop forever once the floating-point spacing exceeds `eps`.

## Complexity

- **Comparisons / predicate calls:** $\lceil \log_2 (hi - lo + 1) \rceil$, which is $O(\log N)$.
- **Total:** $O(\log N \cdot C)$ where $C$ is the cost of one predicate evaluation. For a sorted array $C = O(1)$, so a search is $O(\log n)$. For Factory Machines $C = O(n)$, so the total is $O(n \log (k_{\min} \cdot t))$.
- **Memory:** $O(1)$.

## Common pitfalls

!!! warning "Pitfall: overflow in `mid`"
    `(lo + hi) / 2` can overflow for large `int`/`long long` bounds. Use `lo + (hi - lo) / 2`.

!!! warning "Pitfall: infinite loop with a closed interval"
    With `[lo, hi]` and `lo = mid` (not `mid + 1`), a floor-rounded `mid` can equal `lo` forever. Either use the half-open form above, or round `mid` up when you move `lo` to `mid`. Sticking to a single template avoids rewriting this logic each time.

!!! warning "Pitfall: predicate is not monotone"
    Binary search silently gives garbage if $P$ is not monotone. Before coding, write down why larger (or smaller) values can only help. If you cannot, the problem probably needs a different idea.

!!! warning "Pitfall: bounds"
    Make sure $P(hi)$ is truly true. If the answer can be `hi` itself (or none exists), say so explicitly: this template returns `hi` for "none", so check for it.

!!! warning "Pitfall: overflow inside the predicate"
    In answer-space searches the check itself often overflows, for example a sum of $10^9$ terms each up to $10^{18}$. Early exits and `__int128` are the usual fixes.

!!! tip "Insight: think of the answer as a boundary"
    Whenever a problem asks for a *minimum value such that something is possible* (or a *maximum value such that*), try to phrase it as $F\dots F\,T\dots T$. It is the most common hidden binary search in contest problems.

## Practice problems

<!-- Later: replaced by {{ practice("binary-search") }}, generated from problem notes. -->

- CSES 1620: Factory Machines
- CSES 1085: Array Division
- Codeforces 1201C: Maximum Median
- Codeforces 670D2: Magic Powder (Hard)

*These are suggestions from memory. Verify the IDs and ratings, then add your own notes under `docs/problems/`.*
