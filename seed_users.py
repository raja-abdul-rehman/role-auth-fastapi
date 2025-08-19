# seed_users.py
from database import get_connection
from auth import hash_password

users = [
    ("admin_user", "admin@example.com", "admin123", "admin"),
    ("editor_user", "editor@example.com", "editor123", "editor"),
    ("viewer_user", "viewer@example.com", "viewer123", "viewer"),
]

def seed():
    conn = get_connection()
    cur = conn.cursor()
    for username, email, pwd, role in users:
        cur.execute("SELECT id FROM roles WHERE name = %s", (role,))
        r = cur.fetchone()
        if not r:
            print("missing role:", role)
            continue
        role_id = r[0]
        cur.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cur.fetchone():
            print("user exists:", username)
            continue
        hashed = hash_password(pwd)
        cur.execute("INSERT INTO users (username, email, password_hash, role_id) VALUES (%s,%s,%s,%s)",
                    (username, email, hashed, role_id))
        print("inserted", username)
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    seed()
