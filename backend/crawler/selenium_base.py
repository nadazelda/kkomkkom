from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import random
from app.core.config import settings
from loguru import logger


class SeleniumBase:
    """Selenium 크롤러 기본 클래스"""

    def __init__(self, headless: bool = None):
        self.driver = None
        self.wait = None
        self.headless = headless if headless is not None else settings.SELENIUM_HEADLESS
        self._setup_driver()

    def _setup_driver(self):
        """Chrome 드라이버 설정"""
        chrome_options = Options()

        if self.headless:
            chrome_options.add_argument("--headless")

        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        # 알림, 위치, 미디어 등 차단
        prefs = {
            "profile.default_content_setting_values": {
                "notifications": 2,
                "geolocation": 2,
                "media_stream": 2,
            }
        }
        chrome_options.add_experimental_option("prefs", prefs)

        try:
            if settings.SELENIUM_DRIVER_PATH:
                self.driver = webdriver.Chrome(
                    executable_path=settings.SELENIUM_DRIVER_PATH,
                    options=chrome_options
                )
            else:
                # webdriver-manager 사용 (자동 다운로드)
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)

            self.wait = WebDriverWait(self.driver, 10)
            logger.info("Chrome 드라이버 초기화 완료")

        except Exception as e:
            logger.error(f"Chrome 드라이버 초기화 실패: {e}")
            raise

    def close(self):
        """드라이버 종료"""
        if self.driver:
            self.driver.quit()
            logger.info("Chrome 드라이버 종료")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def random_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """랜덤 지연 시간"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)

    def scroll_to_bottom(self, max_scrolls: int = 5):
        """페이지 하단까지 스크롤"""
        for i in range(max_scrolls):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            self.random_delay(1, 2)

            # 더 이상 로드할 콘텐츠가 없는지 확인
            current_height = self.driver.execute_script("return document.body.scrollHeight")
            time.sleep(2)
            new_height = self.driver.execute_script("return document.body.scrollHeight")

            if current_height == new_height:
                break

    def safe_find_element(self, by: By, value: str, timeout: int = 5):
        """안전한 요소 찾기"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            return None

    def safe_find_elements(self, by: By, value: str, timeout: int = 5):
        """안전한 요소들 찾기"""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return self.driver.find_elements(by, value)
        except TimeoutException:
            return []

    def safe_click(self, element):
        """안전한 클릭"""
        try:
            self.driver.execute_script("arguments[0].click();", element)
            return True
        except Exception as e:
            logger.warning(f"클릭 실패: {e}")
            return False

    def get_text_safely(self, element, default: str = ""):
        """안전한 텍스트 추출"""
        try:
            return element.text.strip() if element else default
        except Exception:
            return default

    def get_attribute_safely(self, element, attr_name: str, default: str = ""):
        """안전한 속성 추출"""
        try:
            return element.get_attribute(attr_name) if element else default
        except Exception:
            return default
