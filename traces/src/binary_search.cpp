#include <iostream>
#include <vector>
using namespace std;

// --8<-- [start:viz]
int lower_bound_idx(const vector<int>& a, int x) {
    int lo = 0, hi = a.size();        // search in [lo, hi)
    while (lo < hi) {
        int mid = lo + (hi - lo) / 2;
        if (a[mid] >= x) {
            hi = mid;                 // answer is at mid or to its left
        } else {
            lo = mid + 1;             // answer is strictly right of mid
        }
    }
    return lo;
}
// --8<-- [end:viz]

int main() {
    vector<int> a = {1, 3, 3, 5, 8, 9, 12};
    cout << lower_bound_idx(a, 5) << "\n";
}
