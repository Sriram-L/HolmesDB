from viz import Trace

OUT = "docs/theory/searching/viz/binary-search.json"
SRC = "traces/src/binary_search.cpp"


def build():
    a, x = [1, 3, 3, 5, 8, 9, 12], 5
    t = Trace(SRC, f"lower_bound({x}) on a",
              view={"kind": "array", "values": a},
              pointers={"lo": {"color": "accent", "at": "boundary"},
                        "hi": {"color": "accent", "at": "boundary"},
                        "mid": {"color": "blue", "at": "cell"}})
    L = t.line
    lo, hi = 0, len(a)
    t.frame(L("int lo = 0"), dict(lo=lo, hi=hi),
            f"search the half-open range [{lo}, {hi})",
            ptr=dict(lo=lo, hi=hi), live=[lo, hi])
    while True:
        t.frame(L("while (lo < hi)"), dict(lo=lo, hi=hi),
                f"{lo} < {hi} is {str(lo < hi).lower()}" + ("" if lo < hi else ", so stop"),
                ptr=dict(lo=lo, hi=hi), live=[lo, hi])
        if lo >= hi:
            break
        mid = lo + (hi - lo) // 2
        t.frame(L("int mid"), dict(lo=lo, hi=hi, mid=mid), f"probe the middle: mid = {mid}",
                ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
        ok = a[mid] >= x
        t.frame(L("if (a[mid] >= x)"), dict(lo=lo, hi=hi, mid=mid),
                f"a[{mid}] = {a[mid]} {'>=' if ok else '<'} {x}",
                ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
        if ok:
            hi = mid
            t.frame(L("hi = mid"), dict(lo=lo, hi=hi, mid=mid), f"answer is at {mid} or to its left, so hi = {hi}",
                    ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
        else:
            lo = mid + 1
            t.frame(L("lo = mid + 1"), dict(lo=lo, hi=hi, mid=mid), f"answer is right of {mid}, so lo = {lo}",
                    ptr=dict(lo=lo, hi=hi, mid=mid), live=[lo, hi], probe=[mid])
    t.frame(L("return lo"), dict(lo=lo, hi=hi), f"first index with a[i] >= {x} is {lo}",
            ptr=dict(lo=lo, hi=hi), live=[lo, hi], answer=[lo])
    return t, lo
