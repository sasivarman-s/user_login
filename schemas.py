from pydantic import BaseModel

class UserBase(BaseModel):   # basic details
    name : str
    phone : int
    gmail : str | None = None
    major : str


class Usercreate(UserBase):   # POST - create
    pass


class Usercreated(UserBase):  # GET - return
    id : int
    class Config:
        orm_mode  = True