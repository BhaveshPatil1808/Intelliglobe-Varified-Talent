from pydantic import BaseModel, Field, EmailStr


class RegisterRequest(BaseModel):
    company_name: str = Field(min_length=2, max_length=200)
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)