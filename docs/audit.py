"""Run the documented SQL checks against the local warehouse."""

from pathlib import Path

import duckdb

from src.ingest import DB


def main() -> None:
    sql = Path(__file__).with_suffix(".sql").read_text(encoding="utf-8")
    with duckdb.connect(str(DB), read_only=True) as con:
        for statement in con.extract_statements(sql):
            print(con.execute(statement).df().to_string(index=False), end="\n\n")


if __name__ == "__main__":
    main()
