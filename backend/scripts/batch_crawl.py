"""
배치 크롤링 스크립트 - 여러 제품을 한번에 크롤링

사용법:
    python scripts/batch_crawl.py
"""
import sys
import os
import time

# 상위 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from crawler.product_review_collector import ProductReviewCollector
from loguru import logger

# 크롤링할 제품 목록
PRODUCTS = {
    "portable-stroller": [
        {"name": "요요2 6+", "price": "70-90만원"},
        {"name": "부가부 비6", "price": "100-120만원"},
        {"name": "실버크로스 제트", "price": "80-100만원"},
    ],
    "baby-bottle": [
        {"name": "필립스 아벤트 내츄럴", "price": "1-2만원"},
        {"name": "닥터브라운 옵션플러스", "price": "2-3만원"},
        {"name": "코모토모 젖병", "price": "2-3만원"},
    ]
}


def main():
    collector = ProductReviewCollector()

    total_success = 0
    total_failed = 0

    for category_id, products in PRODUCTS.items():
        print(f"\n{'='*70}")
        print(f"카테고리: {category_id}")
        print(f"{'='*70}\n")

        for product_info in products:
            product_name = product_info["name"]
            price_range = product_info.get("price")

            try:
                print(f"🔄 크롤링 중: {product_name}...")

                product_data = collector.collect_product_reviews(
                    product_name=product_name,
                    category_id=category_id,
                    price_range=price_range,
                    max_reviews=50
                )

                collector.save_product_to_category(product_data, category_id)

                print(f"✅ 완료: {product_name}")
                print(f"   - 리뷰: {product_data['mention_count']}개")
                print(f"   - 별점: {product_data['rating']}")
                print(f"   - 장점: {len(product_data['pros'])}개")
                print(f"   - 단점: {len(product_data['cons'])}개\n")

                total_success += 1

                # Rate Limit 고려
                time.sleep(3)

            except Exception as e:
                print(f"❌ 오류: {product_name} - {e}\n")
                logger.error(f"제품 크롤링 실패: {product_name} - {e}")
                total_failed += 1
                continue

    print(f"\n{'='*70}")
    print(f"배치 크롤링 완료")
    print(f"{'='*70}")
    print(f"  성공: {total_success}개")
    print(f"  실패: {total_failed}개")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
