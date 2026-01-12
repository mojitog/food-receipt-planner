from __future__ import annotations

import json
from typing import Any, Dict

from langchain.output_parsers import PydanticOutputParser
from langchain_core.exceptions import OutputParserException
from langchain.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from .models import Receipt, ReceiptRequest


MODEL_NAME = "hf.co/bartowski/Llama-3.2-1B-Instruct-GGUF"


def _build_llm(format_json: bool = False) -> ChatOllama:
    kwargs = {"format": "json"} if format_json else {}
    return ChatOllama(model=MODEL_NAME, temperature=0.2, **kwargs)


RECEIPT_FORMAT_GUIDE = (
    "Return a JSON object with keys: "
    "title (string), currency (string), diet (string or null), servings (integer), "
    "items (array of objects with name, quantity, unit, unit_price, total_price), "
    "average_item_price (number), subtotal (number), tax (number), total (number), "
    "notes (string or null). "
    "Do not return a schema, $defs, or extra keys."
)


def _normalize_receipt(receipt: Receipt) -> Receipt:
    items = []
    for item in receipt.items:
        total_price = round(item.quantity * item.unit_price, 2)
        items.append(item.model_copy(update={"total_price": total_price}))

    subtotal = round(sum(item.total_price for item in items), 2)
    average = round(subtotal / len(items), 2) if items else 0.0
    total = round(subtotal + receipt.tax, 2)

    return receipt.model_copy(
        update={
            "items": items,
            "subtotal": subtotal,
            "average_item_price": average,
            "total": total,
        }
    )


def _parse_receipt(parser: PydanticOutputParser, content: str) -> Receipt:
    try:
        return parser.parse(content)
    except OutputParserException:
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end > start:
            return parser.parse(content[start : end + 1])
        raise


def generate_receipt(request: ReceiptRequest) -> Receipt:
    parser = PydanticOutputParser(pydantic_object=Receipt)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a recipe pricing planner. Create a grocery-style receipt that fits the constraints. "
                "Use realistic average prices. Keep totals within budget if provided. Output only valid JSON.",
            ),
            (
                "human",
                "Constraints: {constraints}\nIngredients: {ingredients}\n{format_guide}",
            ),
        ]
    )

    constraints: Dict[str, Any] = {
        "diet": request.diet,
        "budget": request.budget,
        "currency": request.currency,
        "servings": request.servings,
        "notes": request.notes,
    }

    ingredients = request.ingredients or []

    llm = _build_llm(format_json=True)
    msg = llm.invoke(
        prompt.format_messages(
            constraints=json.dumps(constraints, ensure_ascii=True),
            ingredients=json.dumps(ingredients, ensure_ascii=True),
            format_guide=RECEIPT_FORMAT_GUIDE,
        )
    )

    try:
        receipt = _parse_receipt(parser, msg.content)
    except OutputParserException as exc:
        repair_prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You fix JSON outputs to match the required receipt schema. "
                    "Return only valid JSON matching the required keys.",
                ),
                (
                    "human",
                    "Bad output: {bad_output}\nError: {error}\n{format_guide}",
                ),
            ]
        )
        repair_msg = llm.invoke(
            repair_prompt.format_messages(
                bad_output=msg.content,
                error=str(exc),
                format_guide=RECEIPT_FORMAT_GUIDE,
            )
        )
        receipt = _parse_receipt(parser, repair_msg.content)

    return _normalize_receipt(receipt)


def critique_receipt(receipt: Receipt, request: ReceiptRequest) -> str:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a strict food receipt critic. Identify weak points, waste, or constraint misses. "
                "Be concise and practical.",
            ),
            (
                "human",
                "Receipt JSON: {receipt}\nConstraints: {constraints}\nReturn a short critique.",
            ),
        ]
    )

    constraints = {
        "diet": request.diet,
        "budget": request.budget,
        "currency": request.currency,
        "servings": request.servings,
        "notes": request.notes,
    }

    chain = prompt | _build_llm()
    msg = chain.invoke(
        {
            "receipt": receipt.model_dump_json(),
            "constraints": json.dumps(constraints, ensure_ascii=True),
        }
    )
    return msg.content.strip()


def explain_receipt(receipt: Receipt, critique: str, request: ReceiptRequest) -> str:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a food planner explaining why the receipt is a good fit. "
                "Reference constraints, nutrition balance, and price efficiency.",
            ),
            (
                "human",
                "Receipt JSON: {receipt}\nCritique: {critique}\nConstraints: {constraints}\n"
                "Explain why this receipt is a good fit in 4-6 sentences.",
            ),
        ]
    )

    constraints = {
        "diet": request.diet,
        "budget": request.budget,
        "currency": request.currency,
        "servings": request.servings,
        "notes": request.notes,
    }

    chain = prompt | _build_llm()
    msg = chain.invoke(
        {
            "receipt": receipt.model_dump_json(),
            "critique": critique,
            "constraints": json.dumps(constraints, ensure_ascii=True),
        }
    )
    return msg.content.strip()
