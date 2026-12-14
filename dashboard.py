import altair as alt
import duckdb
import streamlit as st

st.set_page_config(page_title="Repeat buyers", layout="wide")
st.title("Repeat buyers")
st.caption("Synthetic store · January to June 2025")
with duckdb.connect("store.duckdb", read_only=True) as db:
    monthly = db.sql("select * from repeat_buyers order by m").df()
    activations = db.sql("select * from activation order by cohort").df()
    a, b = st.columns(2)
    a.metric(
        "June buyers who also bought in May", f"{monthly.returning_buyers.iloc[-1]:,}"
    )
    b.metric(
        "Buyers in their first week across cohorts", f"{activations.buyers.sum():,}"
    )
    st.caption(
        "Each bar counts distinct buyers who also bought in the immediately preceding month."
    )
    monthly["Month"] = monthly["m"].dt.strftime("%b")
    base = alt.Chart(monthly).encode(
        x=alt.X("Month:O", sort=None, axis=alt.Axis(labelAngle=0, title=None)),
        y=alt.Y(
            "returning_buyers:Q",
            axis=alt.Axis(title="Repeat buyers", format=",.0f"),
            scale=alt.Scale(domain=[0, 7200]),
        ),
    )
    bars = base.mark_bar(
        color="#136B67", size=62, cornerRadiusTopLeft=4, cornerRadiusTopRight=4
    )
    labels = base.mark_text(dy=-12, fontSize=14, color="#516577").encode(
        text=alt.Text("returning_buyers:Q", format=",")
    )
    st.altair_chart(
        (bars + labels).properties(height=290), use_container_width=True, theme=None
    )
    st.subheader("First 7 days")
    st.dataframe(db.sql("select * from activation order by cohort").df())
    st.subheader("Purchase rate by signup cohort")
    ret = db.sql("select * from retention").df()
    st.line_chart(ret.pivot(index="age", columns="cohort", values="rate"))
    st.subheader("Subscription guardrail")
    st.dataframe(db.sql("select * from cancellation order by m").df())
