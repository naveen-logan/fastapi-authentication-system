from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str | None = None
    password: str = Field(min_length=8, max_length=72)

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None
    role: str
    is_active: bool

class Token(BaseModel):
    access_token: str
    token_type: str
    requires_2fa: bool = False

class TwoFACode(BaseModel):
    code: str = Field(min_length=6, max_length=6)

class TwoFAVerifyLogin(BaseModel):
    temp_token: str
    code: str = Field(min_length=6, max_length=6)

class TwoFASetupOut(BaseModel):
    secret: str
    otpauth_url: str

    model_config = ConfigDict(from_attributes=True)