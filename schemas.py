from pydantic import BaseModel
from typing import Optional

class UserBase(BaseModel):   # basic details
    name : str
    phone : int
    gmail : str | None = None
    major : str


class Usercreate(UserBase):    # post - create
    password: str


class Usercreated(UserBase):  # GET - return
    id : int
    class Config:
        orm_mode  = True

class Namechange(BaseModel):
    name : str

class Phonechange(BaseModel):
    phone : int  

class Gmailchange(BaseModel):
    gmail : str 

class Majorchange(BaseModel):
    major : str


class UserUpdate(BaseModel):
    name : Optional[str] = None
    phone : Optional[int] = None
    gmail : Optional[str] = None
    major : Optional[str] = None    


class UserLogin(BaseModel):
    gmail: str
    password: str    