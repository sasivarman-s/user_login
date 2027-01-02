
from pydantic import BaseModel, Field, EmailStr,field_validator,model_validator
from typing import Optional

class UserBase(BaseModel):
    name: str = Field(min_length=3, max_length=18)
    phone: str = Field(min_length=10, max_length=20)
    gmail: EmailStr | None = None
    major: str = Field(min_length=2, max_length=10)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if not value.isdigit():
            raise ValueError("Phone number must contain only digits")

        return value


class Usercreate(UserBase):
    password: str = Field(min_length=8)
    confirm_password: str

    @model_validator(mode="after")
    def check_password(self):
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")

        return self


class Usercreated(BaseModel):
    id: int
    name: str
    phone: str
    gmail: str | None = None
    major: str
    role: str

    model_config = {"from_attributes": True}


class Namechange(BaseModel):
    name: str


class Phonechange(BaseModel):
    phone: str


class Gmailchange(BaseModel):
    gmail: str


class Majorchange(BaseModel):
    major: str


class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    gmail: Optional[str] = None
    major: Optional[str] = None


class UserLogin(BaseModel):
    gmail: EmailStr
    password: str
