import math
from pathlib import Path

from api import fetch_page
from db import connect, save_items

PARAMS = {}  # 조건 없음 -> 전국 1git
ROWS = 1000                     # 페이지당 건수


def main():
    con = connect(Path(__file__).resolve().with_name("collector_nationwide.db"))

    con.execute("""
        CREATE TABLE IF NOT EXISTS checkpoint (
            id INTEGER PRIMARY KEY,
            next_page INTEGER NOT NULL
        )
    """)

    saved = con.execute(
        "SELECT next_page FROM checkpoint WHERE id = 1"
    ).fetchone()

    page = saved[0] if saved else 1

    while True:
        items, total = fetch_page(page, num_of_rows=ROWS, **PARAMS)
        save_items(con, items)
        if items:
            con.execute(
                "INSERT OR REPLACE INTO checkpoint (id, next_page) VALUES (1, ?)",
                (page + 1,),
            )
            con.commit()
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
