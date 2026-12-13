#include <algorithm>
#include <vector>

bool hasDuplicates(std::vector<int> v) {
    std::sort(v.begin(), v.end());
    return std::adjacent_find(v.begin(), v.end()) != v.end();
}