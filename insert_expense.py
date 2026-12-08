import sqlite3
conn = sqlite3.connect('expense_tracker.db')
cursor = conn.cursor()

cursor.execute("INSERT INTO expenses (title, category, amount, date) VALUES (?,?,?,?)", ("Groceries", "Food", 50.0, "2023-10-01")
)
conn.commit()
conn.close()
print("Expense inserted successfully.")
