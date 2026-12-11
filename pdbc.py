import mysql.connector
con = mysql.connector.connect(
    host="127.0.0.1",
    port=3307,
    user="root",
    password="Naresh@2005",
    database="tejaa"
)

cur = con.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    phone VARCHAR(15),
    balance FLOAT DEFAULT 0
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    account_id INT,
    transaction_type VARCHAR(20),
    amount FLOAT,
    FOREIGN KEY (account_id) REFERENCES accounts(id)
)
""")

con.commit()


def create_account():
    name = input("Enter name: ")
    phone = input("Enter phone: ")
    balance = float(input("Enter initial deposit: "))

    cur.execute(
        "INSERT INTO accounts(name, phone, balance) VALUES(%s,%s,%s)",
        (name, phone, balance)
    )

    account_id = cur.lastrowid

    if balance > 0:
        cur.execute(
            "INSERT INTO transactions(account_id, transaction_type, amount) VALUES(%s,%s,%s)",
            (account_id, "Deposit", balance)
        )

    con.commit()
    print("Account created successfully!")
    print("Account ID:", account_id)


def deposit():
    account_id = int(input("Enter account ID: "))
    amount = float(input("Enter deposit amount: "))

    cur.execute(
        "UPDATE accounts SET balance = balance + %s WHERE id = %s",
        (amount, account_id)
    )

    if cur.rowcount > 0 and amount > 0:
        cur.execute(
            "INSERT INTO transactions(account_id, transaction_type, amount) VALUES(%s,%s,%s)",
            (account_id, "Deposit", amount)
        )
        con.commit()
        print("Amount deposited successfully!")
    else:
        con.rollback()
        print("Invalid account ID or amount!")


def withdraw():
    account_id = int(input("Enter account ID: "))
    amount = float(input("Enter withdrawal amount: "))

    cur.execute("SELECT balance FROM accounts WHERE id=%s", (account_id,))
    result = cur.fetchone()

    if result is None:
        print("Account not found!")
    elif amount <= 0:
        print("Enter a valid amount!")
    elif result[0] >= amount:
        cur.execute(
            "UPDATE accounts SET balance = balance - %s WHERE id = %s",
            (amount, account_id)
        )

        cur.execute(
            "INSERT INTO transactions(account_id, transaction_type, amount) VALUES(%s,%s,%s)",
            (account_id, "Withdraw", amount)
        )

        con.commit()
        print("Amount withdrawn successfully!")
    else:
        print("Insufficient balance!")


def check_balance():
    account_id = int(input("Enter account ID: "))

    cur.execute("SELECT balance FROM accounts WHERE id=%s", (account_id,))
    result = cur.fetchone()

    if result:
        print("Available Balance:", result[0])
    else:
        print("Account not found!")


def transfer():
    sender = int(input("Enter sender account ID: "))
    receiver = int(input("Enter receiver account ID: "))
    amount = float(input("Enter transfer amount: "))

    if amount <= 0 or sender == receiver:
        print("Invalid transfer details!")
        return

    cur.execute("SELECT balance FROM accounts WHERE id=%s", (sender,))
    sender_data = cur.fetchone()

    cur.execute("SELECT id FROM accounts WHERE id=%s", (receiver,))
    receiver_data = cur.fetchone()

    if sender_data and receiver_data and sender_data[0] >= amount:
        cur.execute(
            "UPDATE accounts SET balance = balance - %s WHERE id=%s",
            (amount, sender)
        )

        cur.execute(
            "UPDATE accounts SET balance = balance + %s WHERE id=%s",
            (amount, receiver)
        )

        cur.execute(
            "INSERT INTO transactions(account_id, transaction_type, amount) VALUES(%s,%s,%s)",
            (sender, "Transfer Out", amount)
        )

        cur.execute(
            "INSERT INTO transactions(account_id, transaction_type, amount) VALUES(%s,%s,%s)",
            (receiver, "Transfer In", amount)
        )

        con.commit()
        print("Amount transferred successfully!")
    else:
        con.rollback()
        print("Invalid account or insufficient balance!")


def view_accounts():
    cur.execute("SELECT * FROM accounts")
    records = cur.fetchall()

    for row in records:
        print(row)


def update_account():
    account_id = int(input("Enter account ID: "))
    name = input("Enter new name: ")
    phone = input("Enter new phone: ")

    cur.execute(
        "UPDATE accounts SET name=%s, phone=%s WHERE id=%s",
        (name, phone, account_id)
    )

    con.commit()

    if cur.rowcount > 0:
        print("Account updated successfully!")
    else:
        print("Account not found!")


def delete_account():
    account_id = int(input("Enter account ID: "))

    cur.execute("SELECT balance FROM accounts WHERE id=%s", (account_id,))
    result = cur.fetchone()

    if result is None:
        print("Account not found!")
    elif result[0] != 0:
        print("Cannot delete account with remaining balance!")
    else:
        cur.execute("DELETE FROM transactions WHERE account_id=%s", (account_id,))
        cur.execute("DELETE FROM accounts WHERE id=%s", (account_id,))
        con.commit()
        print("Account deleted successfully!")


def transaction_history():
    account_id = int(input("Enter account ID: "))

    cur.execute(
        "SELECT * FROM transactions WHERE account_id=%s",
        (account_id,)
    )

    records = cur.fetchall()

    if records:
        for row in records:
            print(row)
    else:
        print("No transactions found!")


while True:
    print("\n===== BANK APPLICATION =====")
    print("1. Create Account")
    print("2. Deposit")
    print("3. Withdraw")
    print("4. Check Balance")
    print("5. Transfer Money")
    print("6. View All Accounts")
    print("7. Update Account")
    print("8. Delete Account")
    print("9. Transaction History")
    print("10. Exit")

    choice = input("Enter your choice: ")

    try:
        if choice == "1":
            create_account()
        elif choice == "2":
            deposit()
        elif choice == "3":
            withdraw()
        elif choice == "4":
            check_balance()
        elif choice == "5":
            transfer()
        elif choice == "6":
            view_accounts()
        elif choice == "7":
            update_account()
        elif choice == "8":
            delete_account()
        elif choice == "9":
            transaction_history()
        elif choice == "10":
            print("Thank you!")
            break
        else:
            print("Invalid choice!")

    except Exception as e:
        con.rollback()
        print("Error:", e)

cur.close()
con.close()