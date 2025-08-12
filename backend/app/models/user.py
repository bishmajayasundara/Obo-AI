from pydantic import BaseModel, EmailStr
import datetime

class User(BaseModel):
    id: str | None = None
    email: EmailStr
    name: str
    age: int
    password: str
    creation: datetime.datetime = datetime.datetime.now()
    updated_at: datetime.datetime = datetime.datetime.now()

    class Config:
        orm_mode = True
