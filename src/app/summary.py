"""Текстове зведення записів для внутрішньої розсилки."""

import os
from hmac import compare_digest

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import PlainTextResponse
from jinja2 import Template

from app.storage import storage

TEMPLATE = Template(
    "Записів: {{ items | length }}\n"
    "{% for item in items %}"
    "#{{ item.id }} [{{ item.status.value }}] {{ item.title }}\n"
    "{% endfor %}"
)

router = APIRouter()


@router.get("/summary", response_class=PlainTextResponse)
def summary(x_internal_key: str = Header(default="")) -> str:
    """Зведення для розсилки з ключем із середовища процесу."""
    configured_key = os.getenv("INTERNAL_API_KEY", "")
    if not configured_key.strip():
        raise HTTPException(status_code=503, detail="Внутрішній ключ не налаштовано")
    if not compare_digest(configured_key.encode(), x_internal_key.encode()):
        raise HTTPException(status_code=401, detail="Потрібен внутрішній ключ")
    return TEMPLATE.render(items=storage.list_all())
