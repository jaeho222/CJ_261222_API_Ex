import sqlite3

DB_PATH = "collector.db"


def connect(path=DB_PATH):
    """DB에 연결하고, items 테이블이 없으면 만든다."""
    con = sqlite3.connect(path)
    con.execute("""
        CREATE TABLE IF NOT EXISTS items (
            contentid    TEXT PRIMARY KEY,
            title        TEXT,
            modifiedtime TEXT,
            data         TEXT NOT NULL
        )
    """)
    con.commit()
    return con


if __name__ == "__main__":
    con = connect()
    print("테이블:", con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
    con.close()
