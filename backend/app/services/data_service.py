import json
from pathlib import Path
from typing import List, Dict, Optional
from app.core.config import settings
from loguru import logger


class DataService:
    """JSON 데이터 파일 관리 서비스"""

    def __init__(self):
        self.data_dir = Path(settings.DATA_DIR)
        self.data_dir.mkdir(exist_ok=True, parents=True)

    def _load_json(self, file_path: Path) -> dict:
        """JSON 파일 로드"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"파일을 찾을 수 없습니다: {file_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"JSON 파싱 오류: {file_path} - {e}")
            raise

    def _save_json(self, file_path: Path, data: dict):
        """JSON 파일 저장"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"JSON 저장 완료: {file_path}")
        except Exception as e:
            logger.error(f"JSON 저장 오류: {file_path} - {e}")
            raise

    def get_all_categories(self) -> List[Dict]:
        """모든 카테고리 조회"""
        categories_file = self.data_dir / "categories.json"
        data = self._load_json(categories_file)
        return data.get("categories", [])

    def get_category_by_id(self, category_id: str) -> Optional[Dict]:
        """특정 카테고리 조회"""
        categories = self.get_all_categories()
        for category in categories:
            if category["id"] == category_id:
                return category
        return None

    def get_products_by_category(self, category_id: str) -> Optional[List[Dict]]:
        """카테고리별 제품 목록 조회"""
        category = self.get_category_by_id(category_id)
        if not category:
            return None

        product_file = self.data_dir / category["file_path"]
        if not product_file.exists():
            logger.warning(f"제품 파일이 없습니다: {product_file}")
            return []

        data = self._load_json(product_file)
        return data.get("products", [])

    def get_product_by_id(self, product_id: str) -> Optional[Dict]:
        """특정 제품 조회 (모든 카테고리에서 검색)"""
        categories = self.get_all_categories()

        for category in categories:
            products = self.get_products_by_category(category["id"])
            if products:
                for product in products:
                    if product["id"] == product_id:
                        # 카테고리 정보 추가
                        product["category"] = {
                            "id": category["id"],
                            "name": category["name"]
                        }
                        return product

        return None

    def save_product_data(self, category_id: str, products: List[Dict]):
        """제품 데이터 저장"""
        category = self.get_category_by_id(category_id)
        if not category:
            raise ValueError(f"카테고리를 찾을 수 없습니다: {category_id}")

        product_file = self.data_dir / category["file_path"]

        # 기존 데이터 로드 (있으면)
        if product_file.exists():
            existing_data = self._load_json(product_file)
        else:
            existing_data = {
                "category": {
                    "id": category_id,
                    "name": category["name"]
                },
                "version": "1.0",
                "updated_at": "",
                "products": []
            }

        # 제품 업데이트
        from datetime import datetime
        existing_data["products"] = products
        existing_data["updated_at"] = datetime.now().isoformat()

        # 저장
        self._save_json(product_file, existing_data)

        # 카테고리 제품 수 업데이트
        self._update_category_product_count(category_id, len(products))

    def _update_category_product_count(self, category_id: str, count: int):
        """카테고리 제품 수 업데이트"""
        categories_file = self.data_dir / "categories.json"
        data = self._load_json(categories_file)

        for category in data["categories"]:
            if category["id"] == category_id:
                category["product_count"] = count
                break

        from datetime import datetime
        data["updated_at"] = datetime.now().isoformat()

        self._save_json(categories_file, data)
