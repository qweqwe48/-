#include <fstream>
#include <string>

std::string read_file(const std::string& path) {
    std::ifstream file(path);
    std::string content;
    std::string line;
    while (std::getline(file, line)) {
        content += line + "\n";
    }
    return content;
}