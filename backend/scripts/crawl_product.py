"""
단일 제품 크롤링 스크립트

사용법:
    python scripts/crawl_product.py <카테고리ID> <제품명> [가격대]

예시:
    python scripts/crawl_product.py portable-stroller "요요2 6+" "70-90만원"
"""
import sys
import os

# 상위 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from crawler.product_review_collector import ProductReviewCollector
from loguru import logger


def main():
    if len(sys.argv) < 3:
        print("사용법: python scripts/crawl_product.py <카테고리ID> <제품명> [가격대]")
        print("예시: python scripts/crawl_product.py portable-stroller '요요2 6+' '70-90만원'")
        sys.exit(1)

    category_id = sys.argv[1]
    product_name = sys.argv[2]
    price_range = sys.argv[3] if len(sys.argv) > 3 else None

    logger.info(f"크롤링 시작: {product_name} (카테고리: {category_id})")

    try:
        collector = ProductReviewCollector()

        # 리뷰 수집
        product_data = collector.collect_product_reviews(
            product_name=product_name,
            category_id=category_id,
            price_range=price_range,
            max_reviews=50
        )

        # JSON 저장
        collector.save_product_to_category(product_data, category_id)

        print(f"\n{'='*60}")
        print(f"✅ 크롤링 완료: {product_name}")
        print(f"{'='*60}")
        print(f"  카테고리: {category_id}")
        print(f"  제품명: {product_data['product_name']}")
        print(f"  브랜드: {product_data['brand']}")
        print(f"  별점: {product_data['rating']}")
        print(f"  리뷰 수: {product_data['mention_count']}개")
        print(f"  장점: {len(product_data['pros'])}개")
        print(f"  단점: {len(product_data['cons'])}개")
        print(f"{'='*60}\n")

    except Exception as e:
        logger.error(f"크롤링 오류: {e}")
        print(f"\n❌ 오류 발생: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
