import json
import sqlite3

DB_PATH = "collector.db"

# items 테이블에 따로 컬럼으로 두는 필드 (API 응답의 키 이름과 같음)
COLUMNS = [
    "contentid", "title",
    "addr1", "addr2", "zipcode",
    "mapx", "mapy",
    "lDongRegnCd", "lDongSignguCd",
    "modifiedtime",
]


def connect(path=DB_PATH):
    """DB에 연결하고, items 테이블이 없으면 만든다."""
    con = sqlite3.connect(path)
    con.execute("""
        CREATE TABLE IF NOT EXISTS items (
            contentid     TEXT PRIMARY KEY,
            title         TEXT,
            addr1         TEXT,
            addr2         TEXT,
            zipcode       TEXT,
            mapx          TEXT,
            mapy          TEXT,
            lDongRegnCd   TEXT,
            lDongSignguCd TEXT,
            modifiedtime  TEXT,
            data          TEXT NOT NULL
        )
    """)
    con.commit()
    return con


def save_items(con, items):
    """items 리스트를 저장한다. 같은 contentid는 덮어쓰기 → 중복 없음."""
    cols = COLUMNS + ["data"]
    sql = f"INSERT OR REPLACE INTO items ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})"
    rows = [[it.get(c) for c in COLUMNS] + [json.dumps(it, ensure_ascii=False)] for it in items]
    con.executemany(sql, rows)
    con.commit()


if __name__ == "__main__":
    con = connect()
    print("테이블:", con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
    con.close()
