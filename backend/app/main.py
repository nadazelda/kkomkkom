from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import categories, products

# FastAPI 앱 생성
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="육아 제품 리뷰 비교 서비스 API",
    version="1.0.0",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(categories.router, prefix=settings.API_V1_STR, tags=["categories"])
app.include_router(products.router, prefix=settings.API_V1_STR, tags=["products"])


@app.get("/")
async def root():
    """API 루트"""
    return {
        "message": f"{settings.PROJECT_NAME} API",
        "version": "1.0.0",
        "docs": f"{settings.API_V1_STR}/docs"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy"}
