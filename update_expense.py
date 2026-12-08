import sqlite3
conn = sqlite3.connect("expense_tracker.db")
cursor = conn.cursor()
cursor.execute("UPDATE expenses SET amount = ? WHERE id = ?", (60.0, 2))
conn.commit()
conn.close()
print("Expense updated successfully.")
