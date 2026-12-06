import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from pathlib import Path

st.set_page_config(page_title="SpendWise | Expense Analytics", page_icon="💳", layout="wide", initial_sidebar_state="expanded")

DATA_PATH = Path(__file__).parent / "data" / "expenses.csv"
CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Education", "Travel", "Other"]
PAYMENT_METHODS = ["UPI", "Cash", "Debit Card", "Credit Card", "Net Banking"]

@st.cache_data
def load_sample():
    return pd.read_csv(DATA_PATH, parse_dates=["Date"])

def normalize_data(df):
    required = ["Date", "Category", "Description", "Amount", "Payment Method"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    out = df[required].copy()
    out["Date"] = pd.to_datetime(out["Date"], errors="coerce")
    out["Amount"] = pd.to_numeric(out["Amount"], errors="coerce")
    out["Category"] = out["Category"].fillna("Other").astype(str)
    out["Description"] = out["Description"].fillna("").astype(str)
    out["Payment Method"] = out["Payment Method"].fillna("Other").astype(str)
    out = out.dropna(subset=["Date", "Amount"])
    out = out[out["Amount"] >= 0]
    out["Month"] = out["Date"].dt.to_period("M").astype(str)
    out["Day"] = out["Date"].dt.date
    return out

def money(v):
    return f"₹{v:,.0f}"

if "expenses" not in st.session_state:
    st.session_state.expenses = normalize_data(load_sample())
if "budget" not in st.session_state:
    st.session_state.budget = 25000

df_all = st.session_state.expenses.copy()

# Sidebar
st.sidebar.markdown("## 💳 SpendWise")
st.sidebar.caption("Personal Expense Analytics")
page = st.sidebar.radio("Navigation", ["Overview", "Transactions", "Add Expense", "Insights & Budget"])
st.sidebar.divider()
st.sidebar.metric("Monthly budget", money(st.session_state.budget))
if st.sidebar.button("Restore sample data", use_container_width=True):
    st.session_state.expenses = normalize_data(load_sample())
    st.rerun()

st.title("SpendWise")
st.caption("Understand your spending. Make smarter money decisions.")
if page == "Overview":
    with st.container(border=True):
        c1, c2, c3 = st.columns([1,1,1])
        min_d = df_all["Date"].min().date()
        max_d = df_all["Date"].max().date()
        start = c1.date_input("From", min_d, key="overview_start")
        end = c2.date_input("To", max_d, key="overview_end")
        categories = c3.multiselect("Categories", sorted(df_all["Category"].unique()), default=sorted(df_all["Category"].unique()))
    if start > end:
        st.error("The start date must be on or before the end date.")
        st.stop()
    d = df_all[(df_all["Date"].dt.date >= start) & (df_all["Date"].dt.date <= end) & (df_all["Category"].isin(categories))]
    total = d["Amount"].sum()
    count = len(d)
    avg = d["Amount"].mean() if count else 0
    daily = total / max((end-start).days + 1, 1)
    prev_start = start - timedelta(days=(end-start).days + 1)
    prev = df_all[(df_all["Date"].dt.date >= prev_start) & (df_all["Date"].dt.date < start) & (df_all["Category"].isin(categories))]
    change = ((total-prev["Amount"].sum())/prev["Amount"].sum()*100) if prev["Amount"].sum() else None
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Total spending", money(total), f"{change:+.1f}% vs previous period" if change is not None else None)
    k2.metric("Transactions", f"{count:,}")
    k3.metric("Average transaction", money(avg))
    k4.metric("Daily average", money(daily))
    st.markdown("### Spending overview")
    left,right = st.columns([1.35,1])
    with left:
        monthly = d.groupby("Month", as_index=False)["Amount"].sum().sort_values("Month")
        fig = px.area(monthly, x="Month", y="Amount", markers=True, title="Spending over time",
                      labels={"Amount":"Amount (₹)", "Month":"Month"})
        fig.update_traces(line_color="#4F46E5", fillcolor="rgba(79,70,229,0.13)")
        fig.update_layout(height=350, margin=dict(l=10,r=10,t=55,b=10), hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        cat = d.groupby("Category", as_index=False)["Amount"].sum().sort_values("Amount", ascending=False)
        fig = px.pie(cat, names="Category", values="Amount", hole=.58, title="Category breakdown")
        fig.update_layout(height=350, margin=dict(l=10,r=10,t=55,b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    a,b = st.columns([1,1])
    with a:
        st.markdown("### Where your money goes")
        if len(cat):
            cat["Share"] = cat["Amount"] / total * 100 if total else 0
            cat["Amount"] = cat["Amount"].map(money)
            cat["Share"] = cat["Share"].map(lambda x: f"{x:.1f}%")
            st.dataframe(cat.rename(columns={"Category":"Category","Amount":"Spent","Share":"Share"}), hide_index=True, use_container_width=True)
        else:
            st.info("No transactions match these filters.")
    with b:
        st.markdown("### Recent transactions")
        recent = d.sort_values("Date", ascending=False).head(6).copy()
        if len(recent):
            recent["Date"] = recent["Date"].dt.strftime("%d %b %Y")
            recent["Amount"] = recent["Amount"].map(money)
            st.dataframe(recent[["Date","Description","Category","Amount"]], hide_index=True, use_container_width=True)
        else:
            st.info("No recent transactions in this date range.")

elif page == "Transactions":
    st.markdown("### Transaction history")
    c1,c2,c3 = st.columns([1,1,1])
    query = c1.text_input("Search description")
    cat_filter = c2.multiselect("Filter category", sorted(df_all["Category"].unique()))
    method_filter = c3.multiselect("Payment method", sorted(df_all["Payment Method"].unique()))
    view = df_all.copy()
    if query:
        view = view[view["Description"].str.contains(query, case=False, na=False)]
    if cat_filter:
        view = view[view["Category"].isin(cat_filter)]
    if method_filter:
        view = view[view["Payment Method"].isin(method_filter)]
    view = view.sort_values("Date", ascending=False)
    st.caption(f"{len(view)} transaction(s) found")
    show = view.copy()
    show["Date"] = show["Date"].dt.strftime("%d %b %Y")
    show["Amount"] = show["Amount"].map(money)
    st.dataframe(show[["Date","Description","Category","Payment Method","Amount"]], hide_index=True, use_container_width=True)
    st.download_button("⬇️ Download filtered transactions (CSV)", view.drop(columns=["Month","Day"], errors="ignore").to_csv(index=False).encode("utf-8"), "filtered_expenses.csv", "text/csv")
    st.markdown("#### Delete a transaction")
    if len(view):
        options = {f'{r.Date.strftime("%d %b %Y")} · {r.Description} · {money(r.Amount)}': r.Index for r in view.reset_index().itertuples()}
        selected = st.selectbox("Choose transaction", list(options.keys()))
        if st.button("Delete selected transaction", type="secondary"):
            st.session_state.expenses = st.session_state.expenses.drop(index=options[selected]).reset_index(drop=True)
            st.rerun()

elif page == "Add Expense":
    st.markdown("### Add a transaction")
    st.caption("Record an expense to update your dashboard and insights.")
    with st.form("add_expense_form", clear_on_submit=True):
        c1,c2 = st.columns(2)
        dt = c1.date_input("Date", date.today())
        amount = c2.number_input("Amount (₹)", min_value=1.0, value=250.0, step=50.0)
        desc = c1.text_input("Description", placeholder="e.g. Lunch with friends")
        category = c2.selectbox("Category", CATEGORIES)
        method = c1.selectbox("Payment method", PAYMENT_METHODS)
        submitted = st.form_submit_button("Add expense", type="primary", use_container_width=True)
        if submitted:
            if not desc.strip():
                st.error("Please enter a short description.")
            else:
                row = pd.DataFrame([{"Date":pd.Timestamp(dt),"Category":category,"Description":desc.strip(),"Amount":float(amount),"Payment Method":method}])
                st.session_state.expenses = normalize_data(pd.concat([st.session_state.expenses.drop(columns=["Month","Day"], errors="ignore"), row], ignore_index=True))
                st.success("Expense added successfully.")
                st.rerun()
    st.info("Tip: Use clear descriptions such as 'Groceries', 'Bus pass' or 'Internet bill' so that your history is easy to search.")

else:
    st.markdown("### Insights & budget planner")
    c1,c2 = st.columns([1,1])
    with c1:
        st.markdown("#### Monthly budget")
        new_budget = st.number_input("Set monthly budget (₹)", min_value=0, value=int(st.session_state.budget), step=1000)
        if st.button("Update budget"):
            st.session_state.budget = new_budget
            st.rerun()
        today = pd.Timestamp.today()
        month_df = df_all[df_all["Date"].dt.to_period("M") == today.to_period("M")]
        spent = month_df["Amount"].sum()
        remaining = st.session_state.budget - spent
        st.metric("Spent this month", money(spent))
        st.metric("Budget remaining", money(remaining), delta="Within budget" if remaining >= 0 else "Over budget", delta_color="normal" if remaining >= 0 else "inverse")
        pct = min(spent/st.session_state.budget, 1.0) if st.session_state.budget else 0
        st.progress(pct, text=f"{pct*100:.1f}% of monthly budget used" if st.session_state.budget else "Set a budget to track progress")
    with c2:
        st.markdown("#### Category insights")
        cat = df_all.groupby("Category")["Amount"].sum().sort_values(ascending=False)
        if len(cat):
            top = cat.index[0]
            st.success(f"Your highest-spending category overall is **{top}** at **{money(cat.iloc[0])}**.")
            st.write(f"Your recorded average transaction is **{money(df_all['Amount'].mean())}**.")
            st.write(f"You have recorded **{len(df_all)}** transactions.")
        else:
            st.info("Add transactions to see insights.")
    st.markdown("#### Monthly category comparison")
    monthly_cat = df_all.groupby(["Month","Category"], as_index=False)["Amount"].sum()
    fig = px.bar(monthly_cat, x="Month", y="Amount", color="Category", barmode="stack", title="Monthly spending by category")
    fig.update_layout(height=400, margin=dict(l=10,r=10,t=55,b=10), legend_title="")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("#### Export your complete data")
    st.download_button("⬇️ Download all expenses (CSV)", df_all.drop(columns=["Month","Day"], errors="ignore").to_csv(index=False).encode("utf-8"), "my_expenses.csv", "text/csv")

st.sidebar.divider()
st.sidebar.caption("SpendWise · Built with Python, Pandas, Plotly & Streamlit")
