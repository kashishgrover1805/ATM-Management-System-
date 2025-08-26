import mysql.connector as sql

# Database connection configuration
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "1234",
    "database": "bankDB"
}

def get_conn():
    """Establishes and returns a database connection."""
    try:
        conn = sql.connect(**DB_CONFIG)
        return conn
    except sql.Error as e:
        print("Error connecting to the database:", e)
        return None

def setup_user_table():
    """Creates the user_table if it does not exist."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS user_table(
                UID INT AUTO_INCREMENT PRIMARY KEY,
                USERNAME VARCHAR(50) UNIQUE NOT NULL,
                PASSWORD VARCHAR(50) NOT NULL
            )
        """)
        conn.commit()
        print("user_table is ready.")
    except sql.Error as e:
        print("Error creating user_table:", e)
    finally:
        cur.close()
        conn.close()

def register_user():
    """Registers a new user."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        username = input("Enter new username: ")
        password = input("Enter new password: ")
        cur.execute("INSERT INTO user_table (USERNAME, PASSWORD) VALUES (%s, %s)", (username, password))
        conn.commit()
        print("User registered successfully.")
    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()

def login_user():
    """Logs in a user and returns the user ID (UID) on success."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        username = input("Enter username: ")
        password = input("Enter password: ")
        cur.execute("SELECT UID FROM user_table WHERE USERNAME = %s AND PASSWORD = %s", (username, password))
        row = cur.fetchone()
        if row:
            print(f"Login successful. Welcome {username}!")
            return row[0]
        else:
            print("Invalid username or password.")
            return None
    except sql.Error as e:
        print("Error:", e)
        return None
    finally:
        cur.close()
        conn.close()
