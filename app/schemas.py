from pydantic import BaseModel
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