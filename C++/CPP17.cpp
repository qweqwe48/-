#include <iostream>
#include <vector>

void f(std::vector<int>& v) {
    int s = 0;
    for (auto x : v) {
        s += x;
    }
    std::cout << s << std::endl;
}