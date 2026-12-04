from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    AssistantAnswer,
    AssistantQuestion,
    Product,
    StockUpdate,
)
from app.services.product_service import (
    get_product,
    list_low_stock_products,
    list_products,
    update_product_stock,
)
from app.services.rag_service import answer_product_question

app = FastAPI(title="Reliance Digital Store Operations API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/products", response_model=list[Product])
def get_products(search: str | None = None, db: Session = Depends(get_db)):
    return list_products(db, search)


@app.get("/api/products/low-stock", response_model=list[Product])
def get_low_stock_products(
    threshold: int = Query(default=5, ge=0), db: Session = Depends(get_db)
):
    return list_low_stock_products(db, threshold)


@app.post("/api/assistant/ask", response_model=AssistantAnswer)
def ask_product_assistant(
    request: AssistantQuestion, db: Session = Depends(get_db)
):
    return answer_product_question(db, request.question)


@app.get("/api/products/{product_id}", response_model=Product)
def get_product_by_id(product_id: int, db: Session = Depends(get_db)):
    product = get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/api/products/{product_id}/stock", response_model=Product)
def update_product_stock_quantity(
    product_id: int,
    stock_update: StockUpdate,
    db: Session = Depends(get_db),
):
    product = update_product_stock(db, product_id, stock_update.stock_quantity)
    if product is None:
        raise HTTPException(
            status_code=404, detail="Product not found or unavailable"
        )
    return product
