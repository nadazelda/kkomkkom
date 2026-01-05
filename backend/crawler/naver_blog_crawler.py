import requests
import time
import re
from typing import List, Dict, Optional
from app.core.config import settings
from loguru import logger


class NaverBlogCrawler:
    """네이버 검색 API를 사용한 블로그 크롤러"""

    def __init__(self):
        self.client_id = settings.NAVER_CLIENT_ID
        self.client_secret = settings.NAVER_CLIENT_SECRET
        self.base_url = "https://openapi.naver.com/v1/search"

    def _get_headers(self):
        """API 요청 헤더"""
        return {
            "X-Naver-Client-Id": self.client_id,
            "X-Naver-Client-Secret": self.client_secret
        }

    def _clean_html_tags(self, text: str) -> str:
        """HTML 태그 제거"""
        return re.sub(r'<[^>]+>', '', text)

    def search_blogs(
        self,
        query: str,
        display: int = 10,
        sort: str = "sim"  # sim: 정확도순, date: 날짜순
    ) -> List[Dict]:
        """네이버 블로그 검색

        Args:
            query: 검색 키워드
            display: 한 번에 가져올 검색 결과 개수 (최대 100)
            sort: 정렬 방식 (sim, date)

        Returns:
            블로그 포스팅 리스트
        """
        try:
            url = f"{self.base_url}/blog.json"
            params = {
                "query": query,
                "display": display,
                "sort": sort
            }

            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=10
            )
            response.encoding = 'utf-8'

            if response.status_code == 429:
                logger.warning("API Rate Limit 초과 - 1초 대기 후 재시도")
                time.sleep(1)
                return self.search_blogs(query, display, sort)

            if response.status_code != 200:
                logger.error(f"네이버 API 오류: {response.status_code}")
                return []

            data = response.json()
            items = data.get("items", [])

            blog_posts = []
            for item in items:
                post = {
                    "title": self._clean_html_tags(item.get("title", "")),
                    "description": self._clean_html_tags(item.get("description", "")),
                    "link": item.get("link", ""),
                    "bloggername": item.get("bloggername", ""),
                    "postdate": item.get("postdate", "")  # YYYYMMDD
                }
                blog_posts.append(post)

            logger.info(f"블로그 검색 완료: '{query}' → {len(blog_posts)}개")
            return blog_posts

        except Exception as e:
            logger.error(f"블로그 검색 오류: {e}")
            return []

    def search_cafes(
        self,
        query: str,
        display: int = 10
    ) -> List[Dict]:
        """네이버 카페 글 검색"""
        try:
            url = f"{self.base_url}/cafearticle.json"
            params = {
                "query": query,
                "display": display,
                "sort": "sim"
            }

            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=10
            )
            response.encoding = 'utf-8'

            if response.status_code == 429:
                logger.warning("API Rate Limit 초과 - 1초 대기 후 재시도")
                time.sleep(1)
                return self.search_cafes(query, display)

            if response.status_code != 200:
                logger.error(f"네이버 카페 API 오류: {response.status_code}")
                return []

            data = response.json()
            items = data.get("items", [])

            cafe_posts = []
            for item in items:
                post = {
                    "title": self._clean_html_tags(item.get("title", "")),
                    "description": self._clean_html_tags(item.get("description", "")),
                    "link": item.get("link", ""),
                    "cafename": item.get("cafename", ""),
                    "cafeurl": item.get("cafeurl", "")
                }
                cafe_posts.append(post)

            logger.info(f"카페 검색 완료: '{query}' → {len(cafe_posts)}개")
            return cafe_posts

        except Exception as e:
            logger.error(f"카페 검색 오류: {e}")
            return []

    def is_sponsored_post(self, title: str, content: str) -> bool:
        """광고/협찬 게시물 감지"""
        sponsored_keywords = [
            "제공받", "협찬", "원고료", "광고", "제공", "체험단",
            "서포터즈", "기자단", "PPL", "무상", "증정"
        ]

        combined_text = f"{title} {content}".lower()

        for keyword in sponsored_keywords:
            if keyword in combined_text:
                return True

        return False

    def search_product_reviews(
        self,
        product_name: str,
        max_results: int = 50
    ) -> List[Dict]:
        """제품 리뷰 검색 (블로그 + 카페)

        Args:
            product_name: 제품명
            max_results: 최대 결과 개수

        Returns:
            리뷰 포스팅 리스트
        """
        all_posts = []

        # 검색 쿼리 조합
        review_keywords = ["후기", "리뷰", "사용기", "장단점"]

        # 블로그 검색
        for keyword in review_keywords:
            query = f"{product_name} {keyword}"
            posts = self.search_blogs(query, display=10)
            all_posts.extend(posts)
            time.sleep(0.5)  # API Rate Limit 고려

        # 카페 검색
        for keyword in review_keywords[:2]:  # 후기, 리뷰만
            query = f"{product_name} {keyword}"
            posts = self.search_cafes(query, display=10)
            all_posts.extend(posts)
            time.sleep(0.5)

        # 중복 제거
        unique_posts = {}
        for post in all_posts:
            unique_posts[post["link"]] = post

        result = list(unique_posts.values())[:max_results]

        logger.info(f"제품 리뷰 검색 완료: '{product_name}' → {len(result)}개")
        return result
