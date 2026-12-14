import duckdb
import pandas as pd
import pytest
from run import CUTOFF, build, check_funnel, events, validate


def test_complete_windows_and_rollback():
    with duckdb.connect() as db:
        data = events(8000)
        build(db, data)
        n = db.sql("select count(*) from onboarding").fetchone()[0]
        assert (
            n
            == (
                data.kind.eq("signup") & (data.ts <= CUTOFF - pd.Timedelta(days=7))
            ).sum()
        )
        assert db.sql("select count(*) from retention").fetchone()[0] == 21
        with pytest.raises(ValueError):
            build(db, data[data.kind != "purchase"])
        assert db.sql("select sum(buyers) from activation").fetchone()[0] > 0


def test_feed():
    data = events(300)
    with pytest.raises(ValueError, match="Stale"):
        validate(data, CUTOFF + pd.Timedelta(days=5))
    with pytest.raises(ValueError, match="Duplicate"):
        validate(pd.concat([data, data]), CUTOFF)
    with pytest.raises(ValueError, match="Null"):
        validate(data.assign(uid=None), CUTOFF)


def test_cliff():
    a = pd.DataFrame(
        dict(
            signups=[100, 100],
            viewers=[80, 80],
            carts=[60, 60],
            buyers=[35, 8],
            rate=[0.35, 0.08],
            cohort=[1, 2],
        )
    )
    with pytest.raises(ValueError, match="shifted"):
        check_funnel(a)
