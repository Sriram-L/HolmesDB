---
title: first_true
summary: One half-open binary-search template for arrays and answer spaces.
tags: [binary-search, implementation]
---

# first_true

Given a monotone predicate $P$ on the integer range $[lo, hi)$ with $F\dots F\,T\dots T$, return the smallest index where $P$ is true, or $hi$ if there is none.

```cpp
template <class T, class Pred>
T first_true(T lo, T hi, Pred pred) {
    while (lo < hi) {
        T mid = lo + (hi - lo) / 2;
        if (pred(mid)) hi = mid;
        else lo = mid + 1;
    }
    return lo;
}
```

The midpoint is written as $lo + \lfloor (hi - lo)/2 \rfloor$ to avoid overflow in $lo + hi$.

Lower and upper bound are special cases:

```cpp
int first_ge(const vector<int>& a, int x) {
    return first_true(0, (int)a.size(), [&](int i) { return a[i] >= x; });
}

int first_gt(const vector<int>& a, int x) {
    return first_true(0, (int)a.size(), [&](int i) { return a[i] > x; });
}
```

For answer-space searches, provide bounds where the predicate is surely true at $hi$, then call the same template.
