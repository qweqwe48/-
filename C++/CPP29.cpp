#include <string>
#include <utility>

class User {
public:
    User(std::string name, std::string email)
        : name_(std::move(name)), email_(std::move(email)) {
    }

    const std::string& getName() const { return name_; }
    const std::string& getEmail() const { return email_; }

private:
    std::string name_;
    std::string email_;
};