from datetime import datetime
from fastapi import FastAPI, Query, Depends, HTTPException, Header, status, Path, Request
from fastapi.responses import StreamingResponse, JSONResponse, PlainTextResponse, Response
from fastapi.middleware.cors import CORSMiddleware
import logging

from .auth import create_guest_token, get_session_from_header
from .models import SectorAnalysis, NewsItem, ErrorResponse

from .services.news_service import news_service
from .services.llm_service import llm_service
from .utils import generate_pdf_report
from .exceptions import LLMServiceError, NewsServiceError, RateLimitError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("trade-api")

app = FastAPI(title="Trade Opportunities API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DEFAULT_SECTORS = settings.DEFAULT_SECTORS

@app.get("/sectors")
async def list_sectors():
    return JSONResponse(content=DEFAULT_SECTORS)

@app.get("/auth/guest")
async def guest_auth():
    return JSONResponse(content=create_guest_token())

@app.get("/analyze/{sector}", response_model=SectorAnalysis)
async def analyze_sector(
    sector: str = Path(..., min_length=2, max_length=60, regex=r"^[A-Za-z0-9\-\s]+$"),
    sid: str = Depends(get_session_from_header),
):
    try:
        check_rate_limit(sid)
        sector_clean = sector.strip().lower()
        logger.info("Analyzing sector=%s for session=%s", sector_clean, sid)
        
        news_items = await news_service.fetch_news(sector_clean)
        news_context = "\n".join([f"- {item['title']}" for item in news_items])
        
        analysis = await llm_service.analyze_sector(sector_clean, news_context)
        
        return SectorAnalysis(
            sector=sector_clean,
            analysis=analysis,
            news=[NewsItem(**item) for item in news_items],
            generated_at=datetime.now()
        )
        
    except RateLimitError as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=ErrorResponse(detail=str(e), code=e.code).dict()
        )
    except (LLMServiceError, NewsServiceError) as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(detail=str(e), code=e.code).dict()
        )
    except Exception as e:
        logger.exception("Unexpected error in analyze_sector")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                detail="An unexpected error occurred",
                code="INTERNAL_ERROR"
            ).dict()
        )

@app.get("/report")
async def report(sector: str = Query(..., description="Sector name")):
    if not sector:
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(detail="sector is required", code="INVALID_REQUEST").dict()
        )
    
    try:
        news_items = await news_service.fetch_news(sector)
        news_context = "\n".join([f"- {item['title']}" for item in news_items])
        analysis = await llm_service.analyze_sector(sector, news_context)
        
        buffer = generate_pdf_report(sector, analysis)
        
        return StreamingResponse(
            buffer, 
            media_type="application/pdf",
            headers={"Content-Disposition": f"inline; filename=\"{sector}_report.pdf\""}
        )
    except (LLMServiceError, NewsServiceError) as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(detail=str(e), code=e.code).dict()
        )
    except Exception as e:
        logger.exception("Unexpected error generating report")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                detail="An unexpected error occurred",
                code="INTERNAL_ERROR"
            ).dict()
        )
