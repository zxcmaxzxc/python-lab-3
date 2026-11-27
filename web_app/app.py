# -*- coding: utf-8 -*-
import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from core.database import FactDatabase
from core.exceptions import AppError

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(message)s",
)

app = FastAPI(title="Fact Generator API")
db = FactDatabase("facts.db")
templates = Jinja2Templates(directory="web_app/templates")

CATEGORIES = [
    "Наука",
    "История",
    "Космос",
    "Животные",
    "Технологии",
    "Другое",
]


class FactResponse(BaseModel):
    category: str
    text: str


class FactCreate(BaseModel):
    category: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)


class StatItem(BaseModel):
    category: str
    count: int


@app.get("/api/fact", response_model=FactResponse)
def get_fact():
    try:
        fact = db.get_random_fact()
        db.log_action(f"Generated fact in {fact['category']}")
        logging.info(f"Сгенерирован факт: {fact['text']}")
        return fact
    except AppError as e:
        logging.error(f"Ошибка генерации: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/fact", response_model=FactResponse, status_code=201)
def create_fact(payload: FactCreate):
    category = payload.category.strip()
    text = payload.text.strip()
    if not category or not text:
        raise HTTPException(
            status_code=400,
            detail="Заполните категорию и текст факта!",
        )
    try:
        db.add_fact(category, text)
        logging.info(f"Добавлен факт: {text}")
        return {"category": category, "text": text}
    except AppError as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats", response_model=list[StatItem])
def get_stats():
    stats = db.get_stats()
    return [{"category": row[0], "count": row[1]} for row in stats]


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    try:
        fact = db.get_random_fact()
        db.log_action(f"Generated fact in {fact['category']}")
        logging.info(f"Сгенерирован факт: {fact['text']}")
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "category": fact["category"],
                "text": fact["text"],
                "categories": CATEGORIES,
            },
        )
    except AppError as e:
        return HTMLResponse(content=f"<h1>Ошибка: {e}</h1>", status_code=500)