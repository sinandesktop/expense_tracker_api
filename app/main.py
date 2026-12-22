from fastapi import FastAPI,HTTPException,Depends,Request
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from app.schemas import ExpenseCreate,ExpenseUpdate,UserCreate,UserLogin,ExpenseResponse,ExpenseActionResponse,ExpenseSummaryResponse,CategorySummaryResponse
from models import Expense,User
from sqlalchemy.orm import Session
from database import get_db
from datetime import date
from sqlalchemy import func
from security import hash_password,verify_password,create_access_token,SECRET_KEY,ALGORITHM
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import jwt

limiter = Limiter(key_func=get_remote_address)
app = FastAPI()
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        user_id = payload.get("sub")
        if not user_id or not user_id.isdigit():
         raise HTTPException(
        status_code=401,
        detail="Invalid token: invalid user ID"
    )
    
    except jwt.InvalidTokenError:
     raise HTTPException(
        status_code=401,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )
    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
      raise HTTPException(
        status_code=401,
        detail="User not found"
    )
    return user


@app.get("/")
def home():
    return {"message":"Welcome to the Personal Expense Tracker API"}



@app.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
      existing_user = db.query(User).filter(User.email == user.email).first()
      if existing_user:
        raise HTTPException(status_code=400,detail="Email already registered")
      hashed_password = hash_password(user.password)

      new_user = User(
           username=user.username,
           email=user.email,
           hashed_password=hashed_password
    )

      db.add(new_user)
      db.commit()
      db.refresh(new_user)

      return {
        "message": "User registered successfully",
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email
        }
    }


@app.post("/login")
@limiter.limit("5/minute")
def login_user( request:Request,form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == form_data.username).first()
    if not existing_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not verify_password(form_data.password, existing_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    access_token = create_access_token(data={"sub": str(existing_user.id)})
    return {
    "message": "Login successful",
    "access_token": access_token,
    "token_type": "bearer"
}



@app.post("/expenses",response_model=ExpenseActionResponse)
def create_expense(expense:ExpenseCreate,db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    expense_data=expense.model_dump()
    new_expense=Expense(**expense_data,user_id=current_user.id)
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return{"message":"Expense created successfully","expense":new_expense}



@app.get("/expenses", response_model=list[ExpenseResponse])
def get_expenses(db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    expenses = db.query(Expense).filter(Expense.user_id == current_user.id).all()
    return expenses


@app.get("/expenses/filter",response_model=list[ExpenseResponse])
def get_expense_by_category(category:str,db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    expenses=db.query(Expense).filter(Expense.category.ilike(category), Expense.user_id == current_user.id).all()
    if not expenses:
        raise HTTPException(status_code=404, detail="No expenses found for this category")
    return expenses


@app.get("/expenses/filter-by-date", response_model=list[ExpenseResponse])
def get_expense_by_date(expense_date:date,db:Session=Depends(get_db),current_user:User = Depends(get_current_user)):
    expensedate=expense_date.isoformat()
    expenses=db.query(Expense).filter(Expense.date==expensedate,Expense.user_id == current_user.id).all()
    if not expenses:
        raise HTTPException(status_code=404, detail="No expenses found for this date")
    return expenses

@app.get("/expenses/filter-by-date-range",response_model=list[ExpenseResponse])
def get_expense_by_date_range(start_date:date, end_date:date, db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    if start_date > end_date:
        raise HTTPException(status_code=400, detail="Start date cannot be after end date")
    start = start_date.isoformat()
    end = end_date.isoformat()
    expenses = db.query(Expense).filter(Expense.date.between(start, end),Expense.user_id == current_user.id).all()
    if not expenses:
        raise HTTPException(status_code=404, detail="No expenses found for this date range")
    return expenses


@app.get("/expenses/search",response_model=list[ExpenseResponse])
def search_expenses(keyword:str,db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    expenses=db.query(Expense).filter(Expense.title.ilike(f"%{keyword}%"),Expense.user_id == current_user.id).all()
    if not expenses:
        raise HTTPException(status_code=404, detail="No expenses found with this title")
    return expenses


@app.get("/expenses/summary",response_model=ExpenseSummaryResponse)
def get_expense_summary(db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    total_amount = db.query(func.sum(Expense.amount)).filter(Expense.user_id == current_user.id).scalar() or 0.0
    return { "total_amount": total_amount}


@app.get("/expenses/summary/category",response_model=list[CategorySummaryResponse])
def get_expense_summary_by_category(db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    summary=db.query(Expense.category,func.sum(Expense.amount).label("total_amount")).filter(Expense.user_id == current_user.id).group_by(Expense.category).all()
    return [{"category":category,"total_amount":total_amount} for category,total_amount in summary]



@app.get("/expenses/{expense_id}", response_model=ExpenseResponse)
def get_expense(expense_id: int, db: Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    expense = db.query(Expense).filter(Expense.id == expense_id,Expense.user_id == current_user.id).first()
    if expense:
        return expense 
    raise HTTPException(status_code=404, detail="Expense not found")


@app.put("/expenses/{expense_id}",response_model=ExpenseActionResponse)
def update_expense(expense_id:int,expense_update:ExpenseUpdate,db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    expense = db.query(Expense).filter(Expense.id == expense_id,Expense.user_id == current_user.id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    update_data = expense_update.model_dump()
    for key, value in update_data.items():
        setattr(expense, key, value)
    db.commit()
    db.refresh(expense)
    return {"message": "Expense updated successfully", "expense": expense}


@app.delete("/expenses/{expense_id}",response_model=ExpenseActionResponse)
def delete_expense(expense_id:int ,db:Session=Depends(get_db),current_user: User = Depends(get_current_user)):
    expense = db.query(Expense).filter(Expense.id == expense_id,Expense.user_id == current_user.id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted successfully", "expense": expense}
