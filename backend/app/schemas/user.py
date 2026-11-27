from pydantic import BaseModel, EmailStr, model_validator
from typing import Optional

class StudentBase(BaseModel):
    email: EmailStr
    name: str

    @model_validator(mode="before")
    @classmethod
    def resolve_name(cls, data):
        if isinstance(data, dict):
            if "name" not in data and "full_name" in data:
                data["name"] = data["full_name"]
            elif "full_name" not in data and "name" in data:
                data["full_name"] = data["name"]
        return data

class StudentCreate(StudentBase):
    password: str

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    password: Optional[str] = None

class StudentResponse(StudentBase):
    id: int

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: Optional[StudentResponse] = None

class TokenPayload(BaseModel):
    sub: int = None
