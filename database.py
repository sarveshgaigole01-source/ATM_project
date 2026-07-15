import sqlite3


import os

db_path = os.path.join(os.getcwd(), "atm.db")
print(db_path)

conn = sqlite3.connect(db_path)


cursor = conn.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS account(
    id INTEGER PRIMARY KEY,
    pin TEXT,
    balance INTEGER
)
""")

# Transaction History Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    details TEXT
)
""")

# Default Account आहे का ते तपासा
cursor.execute("SELECT * FROM account WHERE id=1")

account = cursor.fetchone()

# जर Account नसेल तर तयार करा
if account is None:

    cursor.execute("""

    INSERT INTO account(id,pin,balance)

    VALUES(1,'1234',5000)

    """)

# Save करा
conn.commit()

# Database बंद करा
conn.close()

print("Database Created Successfully")