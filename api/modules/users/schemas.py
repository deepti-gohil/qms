from pydantic import BaseModel, field_validator


class UserCreate(BaseModel):
    email: str
    name: str | None = None
    role: str

    @field_validator("role")
    @classmethod
    def validate_role(cls, value: str) -> str:
        allowed = {"admin", "qa", "supervisor", "operator"}
        if value not in allowed:
            raise ValueError("role must be one of: admin, qa, supervisor, operator")
        return value
