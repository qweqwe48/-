#include <vector>

std::vector<int> filterPositive(const std::vector<int>& v) {
    std::vector<int> result;
    result.reserve(v.size());
    for (int x : v) {
        if (x > 0) {
            result.push_back(x);
        }
    }
    return result;
}