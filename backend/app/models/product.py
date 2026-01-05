from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime


class KeywordItem(BaseModel):
    """키워드 항목"""
    keyword: str
    count: int
    percentage: Optional[float] = None


class ReviewSource(BaseModel):
    """리뷰 출처"""
    url: str
    title: Optional[str] = None
    date: str
    is_sponsored: bool = False
    author: Optional[str] = None
    platform: str = "naver"


class Product(BaseModel):
    """제품 모델"""
    id: str
    brand: str
    product_name: str
    price_range: Optional[str] = None
    rating: Optional[float] = None
    mention_count: int = 0
    image_url: Optional[str] = None
    pros: List[KeywordItem] = []
    cons: List[KeywordItem] = []
    specs: Dict[str, Any] = {}
    sources: List[ReviewSource] = []
    coupang_search_url: Optional[str] = None
    updated_at: str = datetime.now().isoformat()
