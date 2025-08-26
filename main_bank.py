import user_table
import bank
import transaction_table

def setup_all_tables():
    """Initializes all necessary database tables."""
    user_table.setup_user_table()
    bank.setup_bank_accounts_table()
    transaction_table.setup_transaction_table()
    print("All database tables are ready.")

def main():
    """Main function to run the ATM application."""
    setup_all_tables()
    print("Welcome to Main Bank ATM!")
    while True:
        print("\n1. Register\n2. Login\n3. Exit")
        choice = input("Enter choice: ")
        if choice == "1":
            user_table.register_user()
        elif choice == "2":
            uid = user_table.login_user()
            if uid:
                while True:
                    print("\n========== ATM MENU ==========")
                    print("1. Create new account")
                    print("2. Display your accounts")
                    print("3. Search for an account")
                    print("4. Update an account")
                    print("5. Delete an account")
                    print("6. Transactions (Deposit/Withdraw)")
                    print("7. Show Balance")
                    print("8. Daily Report")
                    print("9. Logout")
                    bchoice = input("Enter choice: ")
                    
                    if bchoice == "1":
                        bank.create_account(uid)
                    elif bchoice == "2":
                        bank.display_records(uid)
                    elif bchoice == "3":
                        bank.search_record(uid)
                    elif bchoice == "4":
                        bank.update_record(uid)
                    elif bchoice == "5":
                        bank.delete_record(uid)
                    elif bchoice == "6":
                        transaction_table.handle_transaction(uid)
                    elif bchoice == "7":
                        bank.show_balance(uid)
                    elif bchoice == "8":
                        transaction_table.daily_report(uid)
                    elif bchoice == "9":
                        print("Logging out.")
                        break
                    else:
                        print("❌ Invalid choice. Please try again.")
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
    