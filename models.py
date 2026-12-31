from sqlalchemy import Column,Integer,String,Boolean,BigInteger
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    phone = Column(Integer,nullable=False)
    gmail = Column(String)
    major = Column(String,default="Unknown")
    password = Column(String,nullable=True)
    role = Column(String, default="user", nullable=False)
