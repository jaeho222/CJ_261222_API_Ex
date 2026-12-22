import math
from datetime import date
from pathlib import Path

from api import fetch_page
from db import connect, save_items

PARAMS = {}  # 조건 없음 -> 전국 1git
ROWS = 1000                     # 페이지당 건수
DB_FILE = Path(__file__).resolve().with_name("collector_nationwide.db")  # [수정] DB 경로를 상수로 뺌


# [수정] 아래 두 함수는 새로 추가, sync 테이블(key/value)에 last_success, run_date 적어두는 용도
def get_sync(con, key):
    row = con.execute("SELECT value FROM sync WHERE key = ?", (key,)).fetchone()
    return row[0] if row else None


def set_sync(con, key, value):
    if value is None:
        con.execute("DELETE FROM sync WHERE key = ?", (key,))
    else:
        con.execute("INSERT OR REPLACE INTO sync (key, value) VALUES (?, ?)", (key, value))
    con.commit()


def main(db_file=DB_FILE):  # [수정] db_file 인자 추가했음 (안 넘기면 기존이랑 똑같이 동작)
    con = connect(db_file)

    con.execute("""
        CREATE TABLE IF NOT EXISTS checkpoint (
            id INTEGER PRIMARY KEY,
            next_page INTEGER NOT NULL
        )
    """)
    # [수정] 추가: 전체 수집이 *끝났을 때만* 수집일을 적어두는 테이블
    con.execute("CREATE TABLE IF NOT EXISTS sync (key TEXT PRIMARY KEY, value TEXT)")

    saved = con.execute(
        "SELECT next_page FROM checkpoint WHERE id = 1"
    ).fetchone()

    page = saved[0] if saved else 1

    # [수정] 추가: 증분 기준일, 없으면 첫 수집이라 전체 수집, 있으면 그날 이후에 바뀐 것만 받음
    since = get_sync(con, "last_success")
    # [수정] 추가: 이번 수집을 시작한 날짜, 끊겼다가 이어받아도 처음 시작일 그대로 유지함
    run_date = get_sync(con, "run_date") or date.today().strftime("%Y%m%d")
    print(f"시작: page={page}, 증분 기준일={since or '없음(전체 수집)'}")

    while True:
        # [수정] arrange="C" 추가 (수정일 최신순). 증분이 어디서 멈출지랑 이어받을 때 페이지 순서가 안 흔들리게 하려는 거임
        items, total = fetch_page(page, num_of_rows=ROWS, arrange="C", **PARAMS)

        # [수정] 추가: 기준일보다 오래된 건 버림. 첫 수집이면 전부 저장함
        fresh = [it for it in items if not since or it["modifiedtime"][:8] >= since]
        save_items(con, fresh)  # [수정] items -> fresh 로 바꿨음

        last_page = math.ceil(total / ROWS)
        # [수정] 종료 조건 추가: 오래된 항목이 나왔으면(len(fresh) < len(items)) 증분 끝난 것
        finished = not items or page >= last_page or len(fresh) < len(items)

        # [수정] 체크포인트 로직 바꿨음
        if finished:
            # 다 끝났을 때만 수집일을 갱신하고 이어받기 포인터는 지움
            # (중간에 갱신해버리면 못 받은 데이터를 다음에 건너뛰게 돼서 안 됨!)
            set_sync(con, "last_success", run_date)
            set_sync(con, "run_date", None)
            con.execute("DELETE FROM checkpoint WHERE id = 1")
            con.commit()
        elif items:
            # 중간에 끊겨도 이어받을 수 있게 다음 페이지를 적어둠 (원래 있던 로직임)
            con.execute(
                "INSERT OR REPLACE INTO checkpoint (id, next_page) VALUES (1, ?)",
                (page + 1,),
            )
            con.commit()
            set_sync(con, "run_date", run_date)  # [수정] 추가: 시작일도 같이 적어둠

        print(f"{page}/{last_page} 페이지  +{len(fresh)}건")  # [수정] len(items) -> len(fresh) 로 바꿈
        if finished:  # [수정] 원래 `if not items or page >= last_page` 였는데 finished 로 바꿨음
            break
        page += 1

    count = con.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    print(f"totalCount {total} / DB에 저장된 개수 {count}")
    con.close()


if __name__ == "__main__":
    main()
