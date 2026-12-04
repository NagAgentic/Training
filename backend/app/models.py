from pydantic import BaseModel, ConfigDict, Field, field_validator


class Product(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    price: float = Field(gt=0)
    stock_quantity: int = Field(ge=0)
    active: bool = True


class StockUpdate(BaseModel):
    stock_quantity: int = Field(strict=True, ge=0)


class AssistantQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=500)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        question = value.strip()
        if not question:
            raise ValueError("Question must not be blank")
        return question


class AssistantSource(BaseModel):
    id: int
    name: str
    category: str
    price: float
    stock_quantity: int


class AssistantAnswer(BaseModel):
    answer: str
    sources: list[AssistantSource]


