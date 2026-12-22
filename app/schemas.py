from pydantic import BaseModel, ConfigDict
from datetime import date

class ExpenseCreate(BaseModel):
    title:str
    amount:float
    category:str
    date:date

class ExpenseUpdate(BaseModel):
    title:str 
    amount:float 
    category:str 
    date:date 

class UserCreate(BaseModel):
    username:str
    email:str
    password:str

class UserLogin(BaseModel):
    email:str
    password:str

class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    title:str
    amount:float
    category:str
    date:date

class ExpenseActionResponse(BaseModel):
    message: str
    expense: ExpenseResponse

class ExpenseSummaryResponse(BaseModel):
    total_amount: float

class CategorySummaryResponse(BaseModel):
    category: str
    total_amount: float
    

