#include <vector>

long long sumVector(const std::vector<int>& v) {
    long long sum = 0;
    for (int i = 0; i < v.size(); i++) {
        sum += v[i];
    }
    return sum;
}