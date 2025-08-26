import mysql.connector as sql
import random
import re
from user_table import get_conn

# ================= HELPER FUNCTIONS ===================
def generate_accno():
    """Generates a unique, 8-digit account number."""
    return str(random.randint(10**7, (10**8) - 1))

# ================= BANK FUNCTIONS =====================
def setup_bank_accounts_table():
    """Creates the bank_accounts table if it does not exist with all required fields."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS bank_accounts(
                ACCNO VARCHAR(8) PRIMARY KEY,
                NAME VARCHAR(50) NOT NULL,
                PHONE_NUMBER VARCHAR(10) NOT NULL,
                EMAIL VARCHAR(100) NOT NULL,
                ADDRESS_LINE VARCHAR(255) NOT NULL,
                STATE VARCHAR(50) NOT NULL,
                COUNTRY VARCHAR(50) NOT NULL,
                BALANCE DECIMAL(12,2) NOT NULL,
                OWNER INT,
                FOREIGN KEY (OWNER) REFERENCES user_table(UID) ON DELETE CASCADE
            )
        """)
        conn.commit()
        print("bank_accounts table is ready.")
    except sql.Error as e:
        print("Error creating bank_accounts table:", e)
    finally:
        cur.close()
        conn.close()

def create_account(uid):
    """Creates a new bank account linked to the logged-in user (UID), with extended details."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        name = input("Enter Customer Name: ")
        
        while True:
            phone_number = input("Enter Phone Number (10 digits): ")
            if len(phone_number) == 10 and phone_number.isdigit():
                break
            else:
                print("Invalid phone number. Please enter a 10-digit number.")
        
        while True:
            email = input("Enter Email: ")
            if re.match(r"[^@]+@[^@]+\.[^@]+", email):
                break
            else:
                print("Invalid email address. Please include an '@' symbol and a domain.")
        
        address_line = input("Enter Address Line: ")
        state = input("Enter State: ")
        country = input("Enter Country: ")
        
        while True:
            try:
                balance = float(input("Enter Initial Balance (minimum 5000): "))
                if balance < 5000:
                    print("Initial balance must be at least 5000.")
                    continue
                break
            except ValueError:
                print("Invalid input. Please enter a number.")
        
        accno = generate_accno()
        cur.execute(
            """INSERT INTO bank_accounts (ACCNO, NAME, PHONE_NUMBER, EMAIL, ADDRESS_LINE, STATE, COUNTRY, BALANCE, OWNER) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (accno, name, phone_number, email, address_line, state, country, balance, uid)
        )
        conn.commit()
        print(f"Account created. Your Account No: {accno}")
    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()

def display_records(uid):
    """Displays all bank accounts owned by the logged-in user (UID), with sorting options."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    
    print("\nSort by:")
    print("1. Account Number (ASC)")
    print("2. Name (A-Z)")
    print("3. Balance (Low to High)")
    sort_choice = input("Enter your choice (1-3): ")
    
    order_by = "ACCNO ASC"
    if sort_choice == "2":
        order_by = "NAME ASC"
    elif sort_choice == "3":
        order_by = "BALANCE ASC"
    else:
        print("Invalid sorting option. Defaulting to Account Number.")
    
    try:
        cur.execute(f"SELECT * FROM bank_accounts WHERE OWNER = %s ORDER BY {order_by}", (uid,))
        rows = cur.fetchall()
        if not rows:
            print("No accounts found.")
            return

        print("\n--- Your Accounts ---")
        for row in rows:
            print(f"ACCNO: {row[0]}, Name: {row[1]}, Phone: {row[2]}, Email: {row[3]}, Address: {row[4]}, State: {row[5]}, Country: {row[6]}, Balance: ₹{row[7]:.2f}")
    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()

def search_record(uid):
    """Searches for a specific account by account number."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        accno = input("Enter Account No to search: ")
        cur.execute("SELECT * FROM bank_accounts WHERE ACCNO = %s AND OWNER = %s", (accno, uid))
        row = cur.fetchone()
        if row:
            print("\n--- Account Details ---")
            print(f"ACCNO: {row[0]}")
            print(f"Name: {row[1]}")
            print(f"Phone: {row[2]}")
            print(f"Email: {row[3]}")
            print(f"Address: {row[4]}")
            print(f"State: {row[5]}")
            print(f"Country: {row[6]}")
            print(f"Balance: ₹{row[7]:.2f}")
        else:
            print("Account not found or you do not have permission.")
    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()

def update_record(uid):
    """Updates the details of an account."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        accno = input("Enter Account No to update: ")
        cur.execute("SELECT * FROM bank_accounts WHERE ACCNO = %s AND OWNER = %s", (accno, uid))
        account = cur.fetchone()
        
        if not account:
            print("Account not found or you do not have permission.")
            return

        print("\n--- Update Account Details ---")
        updates = []
        params = []
        
        # Update Name
        choice_name = input("Do you want to update the Name? (yes/no): ").lower()
        if choice_name == 'yes':
            new_name = input("Enter new name: ")
            updates.append("NAME = %s")
            params.append(new_name)

        # Update Phone Number
        choice_phone = input("Do you want to update the Phone Number? (yes/no): ").lower()
        if choice_phone == 'yes':
            while True:
                new_phone = input("Enter new Phone Number (10 digits): ")
                if len(new_phone) == 10 and new_phone.isdigit():
                    updates.append("PHONE_NUMBER = %s")
                    params.append(new_phone)
                    break
                else:
                    print("Invalid phone number. Please enter a 10-digit number.")
        
        # Update Email
        choice_email = input("Do you want to update the Email? (yes/no): ").lower()
        if choice_email == 'yes':
            while True:
                new_email = input("Enter new Email: ")
                if re.match(r"[^@]+@[^@]+\.[^@]+", new_email):
                    updates.append("EMAIL = %s")
                    params.append(new_email)
                    break
                else:
                    print("Invalid email address. Please include an '@' symbol and a domain.")
        
        # Update Address Line
        choice_address = input("Do you want to update the Address Line? (yes/no): ").lower()
        if choice_address == 'yes':
            new_address = input("Enter new Address Line: ")
            updates.append("ADDRESS_LINE = %s")
            params.append(new_address)

        # Update State
        choice_state = input("Do you want to update the State? (yes/no): ").lower()
        if choice_state == 'yes':
            new_state = input("Enter new State: ")
            updates.append("STATE = %s")
            params.append(new_state)

        # Update Country
        choice_country = input("Do you want to update the Country? (yes/no): ").lower()
        if choice_country == 'yes':
            new_country = input("Enter new Country: ")
            updates.append("COUNTRY = %s")
            params.append(new_country)

        if updates:
            query = f"UPDATE bank_accounts SET {', '.join(updates)} WHERE ACCNO = %s AND OWNER = %s"
            params.extend([accno, uid])
            cur.execute(query, tuple(params))
            conn.commit()
            if cur.rowcount > 0:
                print("Record updated successfully.")
            else:
                print("No changes were made.")
        else:
            print("No updates requested.")

    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()

def delete_record(uid):
    """Deletes an account and all its associated transactions."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        accno = input("Enter Account No to delete: ")
        cur.execute("DELETE FROM bank_accounts WHERE ACCNO = %s AND OWNER = %s", (accno, uid))
        conn.commit()
        if cur.rowcount > 0:
            print("Record deleted successfully.")
        else:
            print("Account not found or you do not have permission.")
    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()

def show_balance(uid):
    """Displays the current balance of a specific account."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        accno = input("Enter Account No to check balance: ")
        cur.execute("SELECT BALANCE FROM bank_accounts WHERE ACCNO = %s AND OWNER = %s", (accno, uid))
        row = cur.fetchone()
        if row:
            print(f"Current balance for account {accno}: ₹{row[0]:.2f}")
        else:
            print("Account not found or you do not have permission.")
    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()
