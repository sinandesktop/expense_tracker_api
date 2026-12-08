from fastapi import FastAPI,HTTPException
from app.schemas import ExpenseCreate,ExpenseUpdate
from uuid import uuid4

app=FastAPI()
expenses=[]

@app.get("/")
def home():
    return {"message":"Welcome to the Personal Expense Tracker API"}

@app.post("/expenses")
def create_expense(expense:ExpenseCreate):
    expense_id = str(uuid4())
    expense_data=expense.model_dump()
    expense_data["id"]=expense_id
    expenses.append(expense_data)
    return{"message":"Expense created successfully","expense":expense_data}

@app.get("/expenses")
def get_expenses():
    return expenses

@app.get("/expenses/{expense_id}")
def get_expense(expense_id: str):
    for expense in expenses:
        if expense["id"] == expense_id:
            return expense
    raise HTTPException(status_code=404, detail="Expense not found")

@app.put("/expenses/{expense_id}")
def update_expense(expense_id:str,expense_update:ExpenseUpdate):
    for expense in expenses:
        if expense["id"]==expense_id:
            expense.update(expense_update.model_dump())
            return {"message":"Expense updated successfully","expense":expense}
    raise HTTPException(status_code=404, detail="Expense not found")

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id:str):
    for expense in expenses:
        if expense["id"]==expense_id:
            expenses.remove(expense)
            return {"message":"Expense deleted successfully","expense":expense}
    raise HTTPException(status_code=404, detail="Expense not found")