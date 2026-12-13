#include <cstring>

char* copy_string(const char* source) {
    int len = strlen(source);
    char* buffer = new char[len];
    for (int i = 0; i <= len; i++) {
        buffer[i] = source[i];
    }
    return buffer;
}