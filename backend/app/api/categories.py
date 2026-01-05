from fastapi import APIRouter, HTTPException
from app.services.data_service import DataService
from typing import List
from app.models.category import Category

router = APIRouter()
data_service = DataService()


@router.get("/categories", response_model=dict)
async def get_categories():
    """모든 카테고리 조회"""
    try:
        categories = data_service.get_all_categories()
        return {
            "success": True,
            "data": {"categories": categories},
            "message": "카테고리 목록을 성공적으로 조회했습니다."
        }
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="카테고리 파일을 찾을 수 없습니다.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories/{category_id}", response_model=dict)
async def get_category(category_id: str):
    """특정 카테고리 조회"""
    try:
        category = data_service.get_category_by_id(category_id)
        if not category:
            raise HTTPException(status_code=404, detail="카테고리를 찾을 수 없습니다.")

        return {
            "success": True,
            "data": category,
            "message": "카테고리 정보를 성공적으로 조회했습니다."
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
