import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import ProductRecord
from app.models import AssistantAnswer, AssistantSource


_STOP_WORDS = {
    "a",
    "an",
    "are",
    "for",
    "how",
    "i",
    "is",
    "it",
    "me",
    "of",
    "on",
    "please",
    "the",
    "to",
    "was",
    "what",
    "which",
    "with",
}
_MAX_RESULTS = 3


def _tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z0-9]+", text.casefold())
        if token not in _STOP_WORDS
    }


def _product_document(product: ProductRecord) -> str:
    stock_status = (
        "out of stock low stock"
        if product.stock_quantity == 0
        else "low stock"
        if product.stock_quantity <= 5
        else "in stock"
    )
    return (
        f"{product.name} {product.category} price INR {product.price} "
        f"stock quantity {product.stock_quantity} units {stock_status}"
    )


def _format_source(source: AssistantSource) -> str:
    stock_status = (
        "out of stock"
        if source.stock_quantity == 0
        else "low stock"
        if source.stock_quantity <= 5
        else "in stock"
    )
    return (
        f"{source.name} ({source.category}) costs INR {source.price:,.2f} "
        f"and has {source.stock_quantity} units in stock ({stock_status})."
    )


def answer_product_question(db: Session, question: str) -> AssistantAnswer:
    query_tokens = _tokens(question)
    if not query_tokens:
        return AssistantAnswer(
            answer="Please ask about a product, category, price, or stock level.",
            sources=[],
        )

    products = db.scalars(
        select(ProductRecord)
        .where(ProductRecord.active.is_(True))
        .order_by(ProductRecord.id)
    ).all()
    ranked_products = [
        (len(query_tokens & _tokens(_product_document(product))), product)
        for product in products
    ]
    best_score = max((score for score, _ in ranked_products), default=0)
    matches = [
        product
        for score, product in sorted(
            ranked_products, key=lambda match: (-match[0], match[1].id)
        )
        if score == best_score and score > 0
    ][:_MAX_RESULTS]

    sources = [
        AssistantSource(
            id=product.id,
            name=product.name,
            category=product.category,
            price=float(product.price),
            stock_quantity=product.stock_quantity,
        )
        for product in matches
    ]
    if not sources:
        return AssistantAnswer(
            answer="I couldn't find relevant information in the current product catalog.",
            sources=[],
        )

    answer = "Based on the current product catalog: " + " ".join(
        _format_source(source) for source in sources
    )
    return AssistantAnswer(answer=answer, sources=sources)
