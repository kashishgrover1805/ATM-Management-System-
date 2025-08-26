import mysql.connector as sql
import datetime as dt
from user_table import get_conn
from decimal import Decimal

# ================= SETUP TABLES =======================
def setup_transaction_table():
    """Creates the transaction_table if it does not exist."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transaction_table(
                TID INT AUTO_INCREMENT PRIMARY KEY,
                ACCNO VARCHAR(8) NOT NULL,
                T_DATETIME DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                TYPE ENUM('DEBIT','CREDIT') NOT NULL,
                AMOUNT DECIMAL(12,2) NOT NULL,
                BALANCE DECIMAL(12,2) NOT NULL,
                CONSTRAINT fk_txn_acc FOREIGN KEY (ACCNO)
                    REFERENCES bank_accounts(ACCNO) ON DELETE CASCADE
            )
        """)
        conn.commit()
        print("transaction_table is ready.")
    except sql.Error as e:
        print("Error creating transaction_table:", e)
    finally:
        cur.close()
        conn.close()

# ================= TRANSACTION FUNCTIONS =====================
def handle_transaction(uid):
    """Handles deposits and withdrawals, updating both account and transaction tables."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        accno = input("Enter Account No: ")
        cur.execute("SELECT BALANCE FROM bank_accounts WHERE ACCNO = %s AND OWNER = %s", (accno, uid))
        row = cur.fetchone()

        if not row:
            print("Account not found or you do not have permission.")
            return

        current_balance = row[0]
        t_type = input("Enter transaction type (DEBIT/CREDIT): ").upper()
        
        while True:
            try:
                amount = Decimal(input("Enter amount: "))
                if amount <= 0:
                    print("Amount must be a positive number.")
                    continue
                break
            except ValueError:
                print("Invalid input. Please enter a number for the amount.")

        if t_type == 'DEBIT':
            if amount > current_balance:
                print("Insufficient funds.")
                return
            new_balance = current_balance - amount
        elif t_type == 'CREDIT':
            new_balance = current_balance + amount
        else:
            print("Invalid transaction type.")
            return

        # Update bank account balance
        cur.execute(
            "UPDATE bank_accounts SET BALANCE = %s WHERE ACCNO = %s",
            (new_balance, accno)
        )

        # Log transaction
        cur.execute(
            "INSERT INTO transaction_table (ACCNO, TYPE, AMOUNT, BALANCE) VALUES (%s, %s, %s, %s)",
            (accno, t_type, amount, new_balance)
        )
        
        conn.commit()
        print(f"Transaction successful. New balance is ₹{new_balance:.2f}")
    except sql.Error as e:
        conn.rollback()
        print("Error:", e)
    finally:
        cur.close()
        conn.close()

def daily_report(uid):
    """Generates a report of today's transactions for the user's accounts."""
    conn = get_conn()
    if not conn: return
    cur = conn.cursor()
    try:
        today = dt.date.today().strftime('%Y-%m-%d')
        cur.execute("""
            SELECT t.TID, t.ACCNO, t.T_DATETIME, t.TYPE, t.AMOUNT, t.BALANCE
            FROM transaction_table t
            JOIN bank_accounts b ON t.ACCNO = b.ACCNO
            WHERE b.OWNER = %s AND DATE(t.T_DATETIME) = %s
            ORDER BY t.T_DATETIME DESC
        """, (uid, today))
        rows = cur.fetchall()
        
        if not rows:
            print("No transactions found for today.")
            return
            
        print(f"\n--- Daily Transaction Report ({today}) ---")
        for row in rows:
            print(f"TID: {row[0]}, AccNo: {row[1]}, Time: {row[2]}, Type: {row[3]}, Amount: ₹{row[4]:.2f}, New Balance: ${row[5]:.2f}")
    except sql.Error as e:
        print("Error:", e)
    finally:
        cur.close()
        conn.close()
