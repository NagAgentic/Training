from pydantic import BaseModel, ConfigDict, Field, field_validator


class ContactInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120)
    phone: str | None = Field(default=None, max_length=40)
    email: str | None = Field(
        default=None,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    postal_address: str | None = Field(default=None, max_length=500)

    @field_validator("phone", "email", "postal_address", mode="before")
    @classmethod
    def blank_optional_fields_are_none(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip() or None
        return value


class Contact(ContactInput):
    id: int
