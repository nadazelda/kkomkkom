from fastapi import APIRouter, HTTPException
from app.services.data_service import DataService
from typing import List

router = APIRouter()
data_service = DataService()


@router.get("/categories/{category_id}/products", response_model=dict)
async def get_products_by_category(category_id: str):
    """카테고리별 제품 목록 조회"""
    try:
        products = data_service.get_products_by_category(category_id)

        if products is None:
            raise HTTPException(status_code=404, detail="카테고리 데이터를 찾을 수 없습니다.")

        category = data_service.get_category_by_id(category_id)

        return {
            "success": True,
            "data": {
                "category": {
                    "id": category_id,
                    "name": category["name"] if category else category_id
                },
                "products": products
            },
            "message": "제품 목록을 성공적으로 조회했습니다."
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/products/{product_id}", response_model=dict)
async def get_product_detail(product_id: str):
    """특정 제품 상세 조회"""
    try:
        product = data_service.get_product_by_id(product_id)

        if not product:
            raise HTTPException(status_code=404, detail="제품을 찾을 수 없습니다.")

        return {
            "success": True,
            "data": product,
            "message": "제품 상세 정보를 성공적으로 조회했습니다."
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
