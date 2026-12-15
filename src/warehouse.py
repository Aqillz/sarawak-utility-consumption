"""Build a fresh local warehouse with persistent SQL views."""

import logging
from pathlib import Path
import duckdb
from src.ingest import CLEAN, DB


def build(clean: Path = CLEAN, db: Path = DB) -> None:
    db.parent.mkdir(parents=True, exist_ok=True)
    temp = db.with_suffix(".building")
    with duckdb.connect(str(temp)) as con:
        for name in ("water", "baseline", "power"):
            con.execute(
                f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM read_csv_auto(?, sample_size=-1)",
                [str(clean / f"{name}.csv")],
            )
        con.execute(Path(__file__).with_name("views.sql").read_text())
        logging.info(
            "Monthly rows: %s", con.sql("select count(*) from monthly").fetchone()[0]
        )
    temp.replace(db)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    build()
