import math

from api import fetch_page
from db import connect, save_items

PARAMS = {"lDongRegnCd": "11"}  # 서울 (법정동 시도코드). areaCode=1 은 일부만 조회됨
ROWS = 1000                     # 페이지당 건수


def main():
    con = connect()

    page = 1
    while True:
        items, total = fetch_page(page, num_of_rows=ROWS, **PARAMS)
        save_items(con, items)
        last_page = math.ceil(total / ROWS)
        print(f"{page}/{last_page} 페이지  +{len(items)}건")
        if not items or page >= last_page:
            break
        page += 1

    count = con.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    print(f"totalCount {total} / DB에 저장된 개수 {count}")
    con.close()


if __name__ == "__main__":
    main()
