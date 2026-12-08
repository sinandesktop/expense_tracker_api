import sqlite3
conn =sqlite3.connect("expense_tracker.db")
cursor=conn.cursor()
cursor.execute('''SELECT *FROM expenses''')
expenses=cursor.fetchall()
print(expenses)
conn.close()
print("Expenses retrieved successfully.")
