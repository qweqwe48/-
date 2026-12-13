#include <vector>

bool containsNegative(const std::vector<int>& v) {
    for (int x : v) {
        if (x < 0) {
            return false;
        }
    }
    return true;
}