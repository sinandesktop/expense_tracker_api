from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship
from sqlalchemy import ForeignKey
class Base(DeclarativeBase):
    pass
class Expense(Base):
    __tablename__="expenses"
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    title:Mapped[str]=mapped_column(nullable=False)
    amount:Mapped[float]=mapped_column(nullable=False)
    category:Mapped[str]=mapped_column(nullable=False)
    date:Mapped[str]=mapped_column(nullable=False)
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(back_populates="expenses")

class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    username:Mapped[str]=mapped_column(nullable=False)
    email:Mapped[str]=mapped_column(nullable=False,unique=True)
    hashed_password:Mapped[str]=mapped_column(nullable=False)
    expenses: Mapped[list["Expense"]] = relationship(back_populates="user",cascade="all,delete-orphan")
