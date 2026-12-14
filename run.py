"""Six synthetic months in a local, transactionally refreshed metric store."""

from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
import yaml

CUTOFF = pd.Timestamp("2025-07-01")
METRICS = Path(__file__).with_name("metrics.yml")


def events(n=50000, seed=152):
    rng = np.random.default_rng(seed)
    uid = np.arange(n)
    signup = pd.Timestamp("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 181 * 1440, n), unit="min"
    )
    rows = []

    def log(kind, mask, ts):
        select = mask & (ts < CUTOFF)
        rows.append(pd.DataFrame(dict(kind=kind, uid=uid[select], ts=ts[select])))

    log("signup", uid >= 0, signup)
    sub = rng.random(n) < 0.19
    log("subscription_start", sub, signup + pd.Timedelta(days=1))
    log(
        "subscription_cancel",
        sub & (rng.random(n) < 0.22),
        signup + pd.to_timedelta(rng.integers(3, 70, n), unit="D"),
    )
    intent = rng.beta(2, 3, n)
    for week in range(26):
        t = signup + pd.to_timedelta(
            week * 10080 + rng.integers(1, 7500, n), unit="min"
        )
        logged = rng.random(n) < (0.91 if week == 0 else 0.17 + intent * 0.6)
        viewed = logged & (rng.random(n) < 0.86)
        carted = viewed & (rng.random(n) < 0.18 + intent * 0.6)
        paid = carted & (rng.random(n) < 0.48 + intent * 0.36)
        for k, mask in enumerate([logged, viewed, carted, paid]):
            log(
                ["login", "view", "add_to_cart", "purchase"][k],
                mask,
                t + pd.Timedelta(minutes=k),
            )
    return pd.concat(rows, ignore_index=True).rename_axis("event_id").reset_index()


def validate(frame, cutoff):
    if frame.empty or frame[["event_id", "ts", "uid", "kind"]].isna().any().any():
        raise ValueError("Null key or empty feed")
    if (
        not frame.event_id.is_unique
        or not frame.loc[frame.kind == "signup", "uid"].is_unique
    ):
        raise ValueError("Duplicate key")
    if not pd.Timedelta(0) < cutoff - frame.ts.max() <= pd.Timedelta(days=1):
        raise ValueError("Stale or future events")


def check_funnel(a):
    steps = a[["signups", "viewers", "carts", "buyers"]].to_numpy()
    if (
        a.empty
        or (np.diff(steps, axis=1) > 0).any()
        or not a.rate.between(0.01, 0.85).all()
    ):
        raise ValueError("Invalid funnel or activation outside expected range")
    if a.sort_values("cohort").rate.diff().abs().gt(0.10).any():
        raise ValueError("Activation shifted more than ten percentage points")


def build(db, frame, cutoff=CUTOFF):
    validate(frame, cutoff)
    db.register("incoming", frame)
    db.execute("begin")
    try:
        db.execute("create or replace table events as select * from incoming")
        db.execute(
            "create or replace table clock as select ?::timestamp as cutoff", [cutoff]
        )
        for spec in yaml.safe_load(METRICS.read_text()):
            if not all(
                spec.get(k)
                for k in ["name", "owner", "grain", "filters", "caveats", "sql"]
            ):
                raise ValueError("Incomplete metric definition")
            db.execute("create or replace table " + spec["name"] + " as " + spec["sql"])
        check_funnel(db.sql("select * from activation").df())
        db.execute("commit")
    except Exception:
        db.execute("rollback")
        raise
    finally:
        db.unregister("incoming")


def main():
    import matplotlib.pyplot as plt

    with duckdb.connect("store.duckdb", config={"threads": 2}) as db:
        build(db, events())
        a = db.sql("select * from activation order by cohort").df()
        r = db.sql("select * from retention order by cohort,age").df()
        repeat = db.sql("select * from repeat_buyers order by m").df()
    out = Path("reports")
    out.mkdir(exist_ok=True)
    lines = [
        "# Shopping journeys · synthetic store",
        "",
        f"In June, {repeat.returning_buyers.iloc[-1]:,} buyers also bought in May.",
        f"Across {a.signups.sum():,} mature signups, {a.buyers.sum() / a.signups.sum():.1%} finished the first-week funnel.",
        "",
        "| Signup month | Eligible | Viewed | Carted | Bought | Activated |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for x in a.itertuples():
        lines.append(
            f"| {x.cohort:%b} | {x.signups} | {x.viewers} | {x.carts} | {x.buyers} | {x.rate:.1%} |"
        )
    fig, ax = plt.subplots(figsize=(8, 4))
    for c, group in r.groupby("cohort"):
        ax.plot(group.age, group.rate * 100, marker="o", label=c.strftime("%b"))
    ax.set(
        xlabel="Months after signup",
        ylabel="Purchased (%)",
        title="Synthetic store | Who buys each month?",
    )
    ax.legend(ncol=3)
    fig.tight_layout()
    fig.savefig(out / "chart.png")
    lines += [
        "",
        "![Purchase rate by signup cohort](chart.png)",
        "",
        "A short curve means fewer observed months. Month zero includes the signup day.",
    ]
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
