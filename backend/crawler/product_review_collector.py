import time
from datetime import datetime
from typing import List, Dict
from pathlib import Path

from crawler.naver_blog_crawler import NaverBlogCrawler
from crawler.nlp_processor import NLPProcessor
from app.services.data_service import DataService
from app.core.config import settings
from loguru import logger


class ProductReviewCollector:
    """제품별 리뷰 수집 및 JSON 생성"""

    def __init__(self):
        self.blog_crawler = NaverBlogCrawler()
        self.nlp = NLPProcessor()
        self.data_service = DataService()

    def _generate_product_id(self, product_name: str) -> str:
        """제품 ID 생성 (slug 형식)"""
        import re
        slug = product_name.lower()
        slug = re.sub(r'[^a-z0-9가-힣\s]', '', slug)
        slug = slug.replace(' ', '-')
        return slug

    def _extract_brand(self, product_name: str) -> str:
        """제품명에서 브랜드 추출 (첫 단어)"""
        return product_name.split()[0] if product_name else ""

    def _parse_date(self, postdate: str) -> str:
        """날짜 파싱 (YYYYMMDD -> YYYY-MM-DD)"""
        try:
            date_obj = datetime.strptime(postdate, "%Y%m%d")
            return date_obj.strftime("%Y-%m-%d")
        except:
            return ""

    def _calculate_rating(self, sentiment_score: float) -> float:
        """감정 점수를 별점으로 변환 (1.0-5.0)

        Args:
            sentiment_score: 감정 점수 (0.0-1.0)

        Returns:
            별점 (1.0-5.0)
        """
        # 0.0-1.0 → 1.0-5.0으로 변환
        rating = 1.0 + (sentiment_score * 4.0)
        return round(rating, 1)

    def collect_product_reviews(
        self,
        product_name: str,
        category_id: str,
        price_range: str = None,
        specs: Dict = None,
        max_reviews: int = 50
    ) -> Dict:
        """제품 리뷰 수집 및 분석

        Args:
            product_name: 제품명 (예: "요요2 6+")
            category_id: 카테고리 ID
            price_range: 가격대 (예: "70-90만원")
            specs: 제품 스펙
            max_reviews: 최대 수집 리뷰 수

        Returns:
            JSON 형식 데이터
        """
        logger.info(f"제품 리뷰 수집 시작: {product_name}")

        # 1. 블로그/카페 포스팅 수집
        posts = self.blog_crawler.search_product_reviews(
            product_name=product_name,
            max_results=max_reviews
        )

        if not posts:
            logger.warning(f"리뷰를 찾을 수 없습니다: {product_name}")
            return self._create_empty_product_data(product_name, category_id, price_range, specs)

        logger.info(f"총 {len(posts)}개 포스팅 수집")

        # 2. 리뷰 텍스트 추출
        review_texts = []
        sources = []

        for post in posts:
            # 제목 + 설명을 리뷰 텍스트로 사용
            review_text = f"{post['title']}\n{post['description']}"
            review_texts.append(review_text)

            # 광고 감지
            is_sponsored = self.blog_crawler.is_sponsored_post(
                post['title'],
                post['description']
            )

            # 출처 정보
            source = {
                "url": post["link"],
                "title": post["title"],
                "date": self._parse_date(post.get("postdate", "")),
                "is_sponsored": is_sponsored,
                "author": post.get("bloggername") or post.get("cafename", ""),
                "platform": "naver"
            }
            sources.append(source)

        # 3. NLP 분석
        logger.info("NLP 분석 시작...")
        pros, cons = self.nlp.extract_pros_and_cons(review_texts)

        # 감정 점수 계산
        sentiment_score = self.nlp.calculate_sentiment_score(review_texts)
        rating = self._calculate_rating(sentiment_score)

        # 4. JSON 데이터 생성
        product_data = {
            "id": self._generate_product_id(product_name),
            "brand": self._extract_brand(product_name),
            "product_name": product_name,
            "price_range": price_range,
            "rating": rating,
            "mention_count": len(review_texts),
            "image_url": None,  # 이미지는 별도로 추가 가능
            "pros": [
                {
                    "keyword": keyword,
                    "count": count,
                    "percentage": round(count / len(review_texts) * 100, 1)
                }
                for keyword, count in pros
            ],
            "cons": [
                {
                    "keyword": keyword,
                    "count": count,
                    "percentage": round(count / len(review_texts) * 100, 1)
                }
                for keyword, count in cons
            ],
            "specs": specs or {},
            "sources": sources,
            "coupang_search_url": f"https://www.coupang.com/np/search?q={product_name}",
            "updated_at": datetime.now().isoformat()
        }

        logger.info(f"제품 데이터 생성 완료: {product_name}")
        logger.info(f"  - 별점: {rating}")
        logger.info(f"  - 리뷰 수: {len(review_texts)}")
        logger.info(f"  - 장점: {len(pros)}개")
        logger.info(f"  - 단점: {len(cons)}개")

        return product_data

    def _create_empty_product_data(
        self,
        product_name: str,
        category_id: str,
        price_range: str = None,
        specs: Dict = None
    ) -> Dict:
        """빈 제품 데이터 생성"""
        return {
            "id": self._generate_product_id(product_name),
            "brand": self._extract_brand(product_name),
            "product_name": product_name,
            "price_range": price_range,
            "rating": None,
            "mention_count": 0,
            "image_url": None,
            "pros": [],
            "cons": [],
            "specs": specs or {},
            "sources": [],
            "coupang_search_url": f"https://www.coupang.com/np/search?q={product_name}",
            "updated_at": datetime.now().isoformat()
        }

    def save_product_to_category(
        self,
        product_data: Dict,
        category_id: str
    ):
        """제품 데이터를 카테고리 JSON 파일에 저장

        Args:
            product_data: 제품 데이터
            category_id: 카테고리 ID
        """
        try:
            # 기존 제품 데이터 가져오기
            existing_products = self.data_service.get_products_by_category(category_id) or []

            # 제품 추가 또는 업데이트
            product_exists = False
            for i, product in enumerate(existing_products):
                if product["id"] == product_data["id"]:
                    existing_products[i] = product_data
                    product_exists = True
                    logger.info(f"기존 제품 업데이트: {product_data['product_name']}")
                    break

            if not product_exists:
                existing_products.append(product_data)
                logger.info(f"새 제품 추가: {product_data['product_name']}")

            # 저장
            self.data_service.save_product_data(category_id, existing_products)

            logger.info(f"제품 저장 완료: {product_data['product_name']}")

        except Exception as e:
            logger.error(f"제품 저장 오류: {e}")
            raise
