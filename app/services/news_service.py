from typing import List, Dict
import logging
import httpx
import feedparser
from urllib.parse import quote_plus

from ..config import settings
from ..exceptions import NewsServiceError

logger = logging.getLogger("news-service")

class NewsService:
    
    def __init__(self):
        self.timeout = settings.NEWS_API_TIMEOUT
        self.max_items = settings.NEWS_MAX_ITEMS

    async def fetch_news(self, sector: str) -> List[Dict]:
        
        try:
            query = f"{sector} India"
            q = quote_plus(query)
            url = f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                feed = feedparser.parse(resp.text)
                
                items = []
                for entry in feed.entries[:self.max_items]:
                    items.append({
                        "title": entry.title,
                        "link": entry.link,
                        "published": entry.published
                    })
                return items
                
        except Exception as e:
            logger.error("Failed to fetch news RSS: %s", e)
            raise NewsServiceError()

news_service = NewsService()