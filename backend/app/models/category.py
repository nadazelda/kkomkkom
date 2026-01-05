from pydantic import BaseModel
from typing import Optional


class Category(BaseModel):
    """카테고리 모델"""
    id: str
    name: str
    icon: Optional[str] = None
    description: Optional[str] = None
    product_count: int = 0
    file_path: str
    order: int = 0
    enabled: bool = True
