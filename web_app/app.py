# -*- coding: utf-8 -*-
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from core.database import FactDatabase
from core.exceptions import AppError

app = FastAPI(title="Fact Generator API")
db = FactDatabase("facts.db")

class FactResponse(BaseModel):
    category: str
    text: str

class FactCreate(BaseModel):
    category: str
    text: str

@app.get("/api/fact", response_model=FactResponse)
def get_fact():
    try:
        return db.get_random_fact()
    except AppError as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/fact", status_code=201)
def create_fact(fact: FactCreate):
    try:
        db.add_fact(fact.category, fact.text)
        return {"message": "Факт добавлен"}
    except AppError as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def root():
    return {"message": "Web-версия генератора фактов доступна по адресу /api/fact"}
