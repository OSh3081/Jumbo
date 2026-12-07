import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    return value or None


class EnquiryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=120)
    company: str | None = Field(default=None, max_length=160)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=40)
    requirements: str = Field(min_length=5, max_length=2000)
    location: str | None = Field(default=None, max_length=200)
    details: str | None = Field(default=None, max_length=4000)
    website: str | None = Field(default=None, max_length=200)

    @field_validator("name", "company", "phone", "location", "details", "website", mode="before")
    @classmethod
    def trim_optional_text(cls, value):
        return clean_optional(value)

    @field_validator("requirements")
    @classmethod
    def requirements_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Please describe the equipment or lifting requirement.")
        return value.strip()

    @field_validator("phone")
    @classmethod
    def phone_has_a_valid_format(cls, value: str | None) -> str | None:
        if value and (not re.fullmatch(r"[0-9+().\-\s]{6,40}", value) or not re.search(r"\d", value)):
            raise ValueError("Enter a valid phone number.")
        return value


class EnquiryResponse(BaseModel):
    id: int
    message: str
