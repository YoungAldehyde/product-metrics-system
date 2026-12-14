# Are first-time shoppers coming back?

**6,521 June buyers also bought in May.** The chart climbs every month. Does that mean customers are becoming more loyal? The store also keeps adding shoppers. A rising count alone cannot answer that question.

![Streamlit dashboard generated from a synthetic store. Monthly repeat buyers and first-week buyers](docs/dashboard.png)

The [store report](reports/results.md) follows 50,000 fictional shoppers for six months. Of the 48,041 signups with a complete first week, 10,297 finished the purchase funnel (21.4%). The first-week rate varies from 21.2% to 21.8% across cohorts. To judge repeat purchases, compare groups at the same age and leave incomplete observation windows out of the comparison.

![Synthetic store, share purchasing by month since signup](reports/chart.png)

| Business question | Measure | Counting rule |
| --- | --- | --- |
| How many buyers came back? | Repeat buyers in a month | Each shopper who bought in both this and the prior month counts once |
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

Open [the generated report](reports/results.md) or see the [latest verification run](https://github.com/YoungAldehyde/product-metrics-system/actions). Then run `streamlit run dashboard.py`. The build creates a local DuckDB file. The [dashboard test](test_dashboard.py) compares the displayed counts to SQL results. To recreate the screenshot after building the store, run `python -m playwright install chromium --only-shell`, then `python capture_dashboard.py`. The image is saved to `reports/dashboard.png`. To add a metric, append its definition after its dependencies, add a small expected-output test and follow the [review checklist](docs/changes.md).

## 한국어 요약

가상 쇼핑몰 가입자 5만 명의 6개월 행동을 분석합니다. 첫 주에 어디서 이탈하는지, 다음 달에 몇 명이 다시 구매하는지 같은 정의로 계산합니다. 데이터 오류가 생기면 대시보드 갱신을 멈춥니다.
