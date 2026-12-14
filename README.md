# Are first-time shoppers coming back?

A product analytics system for an online store. The growth team can see whether shoppers reach checkout in their first week and whether buyers return the next month. The same definitions power the report and the Streamlit dashboard.

**Example finding** — Of 48,041 signups with a complete first week, 21.4% finished the purchase funnel. In June, 6,521 buyers also bought in May. These are different measures. One tracks new customers and the other tracks returning customers.

![Share of each signup cohort purchasing by month](reports/chart.png)

**Start with [the store review](reports/results.md).** It follows 50,000 fictional shoppers across six months. The first question I would ask about a drop in repeat purchases is whether the newest customers had enough time to return.

| Business question | Unit | Denominator |
| --- | --- | --- |
| How many buyers came back? | Repeat buyers in month M | Count of distinct people buying in M and M−1 |
| Where do new shoppers leave? | Ordered steps within 7 days | All signups with a complete 7-day window |
| Do cohorts keep buying? | Purchase in month k since signup | All signups in that cohort |

[Metric tree](docs/tree.md) · [Definitions and SQL](metrics.yml) · [Change process](docs/changes.md)

Each definition names its owner and grain. The build checks the event feed before replacing any metric tables in a transaction. A duplicate ID, a stale feed or a conversion cliff raises an error. The dashboard reads the resulting tables directly.

Monthly retention can hide day-to-day changes. Signup cohorts also give late-month signups less opportunity in month zero. Use the fixed seven-day measure to investigate acquisition quality.

## Run it

Use Python 3.11 in a fresh virtual environment. The default run uses seeded synthetic data and needs no account.

```sh
python -m pip install -r requirements.txt
python run.py
python -m pytest -q
```

Open [the generated report](reports/results.md) or see the [latest verification run](https://github.com/YoungAldehyde/product-metrics-system/actions). Then run `streamlit run dashboard.py`. The build creates a local DuckDB file. To add a metric, append its definition after its dependencies, add a small expected-output test and follow the [review checklist](docs/changes.md).

## 한국어 요약

가상 쇼핑몰 가입자 5만 명의 6개월 행동을 분석합니다. 첫 주에 어디서 이탈하는지, 다음 달에 몇 명이 다시 구매하는지 같은 정의로 계산합니다. 데이터 오류가 생기면 대시보드 갱신을 멈춥니다.
