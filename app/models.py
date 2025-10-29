from pydantic import BaseModel
from typing import List
from datetime import datetime

class NewsItem(BaseModel):
    title: str
    link: str
    published: str

class SectorAnalysis(BaseModel):
    sector: str
    analysis: str
    news: List[NewsItem]
    generated_at: datetime = datetime.now()

class ErrorResponse(BaseModel):
    detail: str
    code: str