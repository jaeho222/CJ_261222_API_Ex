import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

URL = "https://apis.data.go.kr/B551011/KorService2/areaBasedList2"
KEY = os.environ["SERVICE_KEY"]


def fetch_page(page_no, num_of_rows=1000, retries=5, **params):
    """한 페이지 조회 -> (items, totalCount). 실패하면 백오프 후 재시도."""
    query = {
        "serviceKey": KEY, "MobileOS": "ETC", "MobileApp": "ApiEx", "_type": "json",
        "pageNo": page_no, "numOfRows": num_of_rows, **params,
    }
    for attempt in range(retries):
        try:
            r = requests.get(URL, params=query, timeout=30)
            r.raise_for_status()
            body = r.json()["response"]["body"]
            items = body["items"]["item"] if body.get("items") else []
            return items, int(body["totalCount"])
        except (requests.RequestException, ValueError, KeyError):
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)
