from konlpy.tag import Okt
from sklearn.feature_extraction.text import TfidfVectorizer
from typing import List, Tuple
from collections import Counter
from loguru import logger


class NLPProcessor:
    """자연어 처리 프로세서"""

    def __init__(self):
        self.okt = Okt()

        # 불용어 (제거할 단어)
        self.stopwords = set([
            '이', '그', '저', '것', '수', '등', '및', '또는',
            '하다', '있다', '되다', '이다', '아니다',
            '때문', '경우', '정도', '같다', '다르다',
            '제품', '상품', '물건', '거', '게', '네', '제',
            '건', '개', '번', '년', '월', '일'
        ])

        # 긍정 키워드
        self.positive_keywords = {
            '좋다', '만족', '추천', '훌륭', '편하다', '좋아요', '좋음',
            '예쁘다', '괜찮다', '최고', '완벽', '든든', '편리', '편함',
            '가볍다', '튼튼', '안정', '부드럽다', '깨끗', '만족스럽',
            '강추', '우수', '탁월', '훌륭', '쾌적', '안전'
        }

        # 부정 키워드
        self.negative_keywords = {
            '나쁘다', '불만', '아쉽다', '불편', '비싸다', '후회', '비싼',
            '실망', '안좋다', '별로', '불량', '고장', '불안', '불편하',
            '무겁다', '시끄럽다', '약하다', '나빠', '최악', '비추'
        }

    def extract_nouns(self, text: str) -> List[str]:
        """명사 추출"""
        try:
            nouns = self.okt.nouns(text)

            # 불용어 제거 및 1글자 명사 제거
            filtered_nouns = [
                noun for noun in nouns
                if noun not in self.stopwords and len(noun) > 1
            ]

            return filtered_nouns
        except Exception as e:
            logger.error(f"명사 추출 오류: {e}")
            return []

    def extract_keywords_tfidf(
        self,
        documents: List[str],
        top_n: int = 10
    ) -> List[Tuple[str, float]]:
        """TF-IDF로 키워드 추출

        Args:
            documents: 문서 리스트
            top_n: 상위 N개 키워드

        Returns:
            [(키워드, 점수), ...]
        """
        try:
            if not documents:
                return []

            # 명사 추출
            processed_docs = []
            for doc in documents:
                nouns = self.extract_nouns(doc)
                processed_docs.append(" ".join(nouns))

            if not processed_docs or all(not doc for doc in processed_docs):
                return []

            # TF-IDF 계산
            vectorizer = TfidfVectorizer(
                max_features=100,
                min_df=1,  # 최소 1개 문서에 등장
                max_df=0.8  # 80% 이상 문서에 등장하면 제외
            )

            tfidf_matrix = vectorizer.fit_transform(processed_docs)
            feature_names = vectorizer.get_feature_names_out()

            # 평균 TF-IDF 점수 계산
            avg_tfidf = tfidf_matrix.mean(axis=0).A1
            keyword_scores = list(zip(feature_names, avg_tfidf))
            keyword_scores.sort(key=lambda x: x[1], reverse=True)

            return keyword_scores[:top_n]

        except Exception as e:
            logger.error(f"키워드 추출 오류: {e}")
            return []

    def classify_sentiment(self, text: str) -> str:
        """감정 분석 (긍정/부정/중립)

        Args:
            text: 분석할 텍스트

        Returns:
            "positive", "negative", "neutral"
        """
        text_lower = text.lower()

        positive_count = sum(1 for word in self.positive_keywords if word in text_lower)
        negative_count = sum(1 for word in self.negative_keywords if word in text_lower)

        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"

    def extract_pros_and_cons(
        self,
        reviews: List[str]
    ) -> Tuple[List[Tuple[str, int]], List[Tuple[str, int]]]:
        """리뷰에서 장점과 단점 키워드 추출

        Args:
            reviews: 리뷰 텍스트 리스트

        Returns:
            (장점 키워드, 단점 키워드)
        """
        pros_keywords = []
        cons_keywords = []

        for review in reviews:
            sentiment = self.classify_sentiment(review)
            nouns = self.extract_nouns(review)

            if sentiment == "positive":
                pros_keywords.extend(nouns)
            elif sentiment == "negative":
                cons_keywords.extend(nouns)

        # 빈도수 계산
        pros_counter = Counter(pros_keywords)
        cons_counter = Counter(cons_keywords)

        # 상위 10개
        top_pros = pros_counter.most_common(10)
        top_cons = cons_counter.most_common(10)

        logger.info(f"장점 키워드: {len(top_pros)}개, 단점 키워드: {len(top_cons)}개")

        return top_pros, top_cons

    def calculate_sentiment_score(self, reviews: List[str]) -> float:
        """리뷰 기반 감정 점수 계산 (0.0-1.0)

        Args:
            reviews: 리뷰 텍스트 리스트

        Returns:
            감정 점수 (0: 매우 부정, 1: 매우 긍정)
        """
        if not reviews:
            return 0.5

        sentiments = [self.classify_sentiment(r) for r in reviews]

        positive_ratio = sentiments.count("positive") / len(sentiments)
        negative_ratio = sentiments.count("negative") / len(sentiments)

        # 긍정-부정 비율로 점수 계산
        score = 0.5 + (positive_ratio * 0.5) - (negative_ratio * 0.5)
        return max(0.0, min(1.0, score))
