#include <algorithm>
#include <stdexcept>
#include <vector>

template <typename T>
T findMax(const std::vector<T>& v) {
    if (v.empty()) {
        throw std::invalid_argument("Empty vector");
    }
    return *std::max_element(v.begin(), v.end());
}