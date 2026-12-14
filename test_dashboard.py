from pathlib import Path
import duckdb
from streamlit.testing.v1 import AppTest
from run import build, events


def test_metrics_in_dashboard(tmp_path, monkeypatch):
    app = Path(__file__).resolve().with_name("dashboard.py")
    monkeypatch.chdir(tmp_path)
    with duckdb.connect("store.duckdb") as db:
        build(db, events(8000))
        expected = db.sql(
            "select returning_buyers from repeat_buyers order by m desc limit 1"
        ).fetchone()[0]
        total = db.sql("select sum(buyers) from activation").fetchone()[0]
    ui = AppTest.from_file(str(app)).run(timeout=30)
    assert not ui.exception
    assert [m.value for m in ui.metric] == [f"{expected:,}", f"{total:,}"]
    assert len(ui.dataframe) == 2
