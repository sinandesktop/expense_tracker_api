import sqlite3
conn = sqlite3.connect('expense_tracker.db')
cursor = conn.cursor()
cursor.execute("DELETE FROM expenses WHERE id = ?", (1,))
conn.commit()
conn.close()
print("Expense deleted successfully.")