#include <numeric>
#include <vector>

double average(const std::vector<double>& v) {
    if (v.empty()) {
        return 0.0;
    }
    double sum = std::accumulate(v.begin(), v.end(), 0.0);
    return sum / v.size();
}