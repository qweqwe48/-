def get_user_name(user):
    if user is None:
        return "Unknown"
    if user.first_name is None:
        return "Unknown"
    return user.first_name

def get_user_email(user):
    if user is None:
        return "Unknown"
    if user.email is None:
        return "Unknown"
    return user.email
