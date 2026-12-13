#include <string>
#include <sqlite3.h>

void queryUser(sqlite3* db, const std::string& username) {
    std::string sql = "SELECT * FROM users WHERE name = '" + username + "'";
    sqlite3_exec(db, sql.c_str(), nullptr, nullptr, nullptr);
}