import duckdb
import streamlit as st

st.title("Repeat buyers")
st.caption("Synthetic store · January to June 2025")
with duckdb.connect('store.duckdb',read_only=True) as db:
    monthly = db.sql("select * from repeat_buyers order by m").df()
    st.metric("June buyers who bought in May", f"{monthly.returning_buyers.iloc[-1]:,}")
    st.line_chart(monthly,x="m",y="returning_buyers")
    st.subheader("First 7 days")
    st.dataframe(db.sql("select * from activation order by cohort").df())
    st.subheader("Purchase rate by signup cohort")
    ret = db.sql("select * from retention").df()
    st.line_chart(ret.pivot(index="age",columns="cohort",values="rate"))
    st.subheader("Subscription guardrail")
    st.dataframe(db.sql("select * from cancellation order by m").df())
