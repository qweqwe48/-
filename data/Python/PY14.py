import sqlite3

def load_user_data(filename, user_id):
    f = open(filename, 'r')
    data = f.read()
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE id = " + user_id
    cursor.execute(query)
    result = cursor.fetchall()
    conn.close()
    return result
