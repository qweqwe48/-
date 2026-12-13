#include <iostream>

int counter = 0;

void increment() {
    counter++;
}

int main() {
    increment();
    increment();
    std::cout << counter << std::endl;
    return 0;
}