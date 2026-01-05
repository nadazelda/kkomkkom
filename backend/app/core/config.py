from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """애플리케이션 설정"""

    # 공통
    PROJECT_NAME: str = "리뷰꼼꼼"
    ENVIRONMENT: str = "development"
    API_V1_STR: str = "/api"

    # API 설정
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # 데이터
    DATA_DIR: str = "./data"

    # 네이버 API
    NAVER_CLIENT_ID: str = ""
    NAVER_CLIENT_SECRET: str = ""

    # 크롤링 설정
    CRAWL_DELAY: int = 2
    MAX_PAGES_PER_KEYWORD: int = 5
    MAX_REVIEWS_PER_PRODUCT: int = 50
    BLOG_DISPLAY_COUNT: int = 10

    # Selenium
    SELENIUM_DRIVER_PATH: str = ""
    SELENIUM_HEADLESS: bool = True

    # 육아 키워드
    PARENTING_KEYWORDS: List[str] = [
        "후기", "리뷰", "사용기", "장단점", "추천", "솔직후기"
    ]

    @property
    def cors_origins_list(self) -> List[str]:
        """CORS origins를 리스트로 반환"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
