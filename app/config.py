import os
from typing import List
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    
    APP_SECRET: str = os.getenv("APP_SECRET", "dev-secret-change-this")
    JWT_ALGO: str = os.getenv("JWT_ALGO", "HS256")
    
    NEWS_API_TIMEOUT: int = int(os.getenv("NEWS_API_TIMEOUT", "10"))  
    NEWS_MAX_ITEMS: int = int(os.getenv("NEWS_MAX_ITEMS", "6"))
    
    
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL")
    
    DEFAULT_SECTORS: List[str] = [
        "Agriculture","Auto ancillary","Aviation","Building materials","Chemicals","Consumer durables","Diversified","Education & training","Energy","Engineering & capital goods","FMCG","Fertilizers","Financial services","Healthcare","Logistics","Media & entertainment","Metals","Miscellaneous","Packaging","Real estate","Retail","Services","Silver","Software services","Telecom","Textiles","Tourism & hospitality","Trading"
    ]
    
    class Config:
        case_sensitive = True


settings = Settings()
