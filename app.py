import streamlit as st
import pandas as pd
from pathlib import Path 
import matplotlib.pyplot as plt 

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

@st.cache_data
def load_data():
    df = pd.read_excel("clean data.xlsx")
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
    return df

df = load_data()

st.title("📊 Sales Analytics Dashboard")
st.caption("Sales project dashboard — Streamlit, Excel-style analysis and Power BI")

tab1, tab2, tab3 = st.tabs([
    "📊 Streamlit Dashboard",
    "📗 Excel Dashboard",
    "📈 Power BI Dashboard"
])

# ---------------- Common filters ----------------
with st.sidebar:
    st.header("🔎 Filters")
    years = sorted(df["year"].dropna().astype(int).unique().tolist())
    selected_years = st.multiselect("Year", years, default=years)

    regions = sorted(df["Region"].dropna().unique().tolist())
    selected_regions = st.multiselect("Region", regions, default=regions)

    categories = sorted(df["Category"].dropna().unique().tolist())
    selected_categories = st.multiselect(
        "Category", categories, default=categories
    )

filtered = df[
    df["year"].isin(selected_years)
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
].copy()

def kpis(data):
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    orders = data["Order ID"].nunique()
    qty = data["Quantity"].sum()
    aov = sales / orders if orders else 0
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Sales", f"${sales:,.2f}")
    c2.metric("Total Profit", f"${profit:,.2f}")
    c3.metric("Orders", f"{orders:,}")
    c4.metric("Quantity Sold", f"{qty:,}")
    c5.metric("Avg. Order Value", f"${aov:,.2f}")

def category_chart(data):
    s = data.groupby("Category")["Sales"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(7, 4))
    s.plot(kind="barh", ax=ax)
    ax.set_xlabel("Sales")
    ax.set_ylabel("")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

def region_chart(data):
    s = data.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.pie(s.values, labels=s.index, autopct="%1.1f%%", startangle=90)
    ax.set_title("Regional Sales Share")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

def monthly_chart(data):
    s = data.set_index("Order Date").resample("MS")["Sales"].sum()
    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.plot(s.index, s.values, marker="o")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales")
    ax.grid(True, alpha=0.25)
    fig.autofmt_xdate()
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

def profit_chart(data):
    s = data.groupby("Category")["Profit"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(7, 4))
    s.plot(kind="bar", ax=ax)
    ax.set_ylabel("Profit")
    ax.set_xlabel("")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# ============================================================
# TAB 1 — STREAMLIT DASHBOARD
# ============================================================
with tab1:
    st.header("📊 Streamlit Sales Dashboard")
    kpis(filtered)

    left, right = st.columns(2)
    with left:
        st.subheader("Sales by Category")
        category_chart(filtered)
    with right:
        st.subheader("Sales by Region")
        region_chart(filtered)

    st.subheader("📈 Monthly Sales Trend")
    monthly_chart(filtered)

    left, right = st.columns(2)
    with left:
        st.subheader("Profit by Category")
        profit_chart(filtered)
    with right:
        st.subheader("Sales Distribution")
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.hist(filtered["Sales"].dropna(), bins=25)
        ax.set_xlabel("Sales")
        ax.set_ylabel("Frequency")
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    st.subheader("🏆 Top 10 Customers by Sales")
    top = (
        filtered.groupby("Customer Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    top.plot(kind="barh", ax=ax)
    ax.set_xlabel("Sales")
    ax.set_ylabel("")
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.subheader("📋 Category Summary")
    summary = (
        filtered.groupby("Category")
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Sales", ascending=False)
    )
    st.dataframe(summary, use_container_width=True)

# ============================================================
# TAB 2 — EXCEL-STYLE DASHBOARD
# ============================================================
with tab2:
    st.header("📗 Excel Sales Dashboard")
    st.info(
        "This section recreates the main Excel dashboard analysis in Streamlit. "
        "The original .xlsx workbook cannot be rendered as an interactive Excel sheet inside Streamlit."
    )
    kpis(filtered)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Sales by Region")
        region_chart(filtered)
    with col2:
        st.subheader("Sales by Category")
        category_chart(filtered)

    st.subheader("Monthly Sales Performance")
    monthly_chart(filtered)

    st.subheader("Category Performance")
    excel_summary = (
        filtered.groupby("Category")
        .agg(
            Total_Sales=("Sales", "sum"),
            Total_Profit=("Profit", "sum"),
            Total_Quantity=("Quantity", "sum"),
            Total_Orders=("Order ID", "nunique"),
        )
        .sort_values("Total_Sales", ascending=False)
    )
    st.dataframe(excel_summary, use_container_width=True)

    st.download_button(
        "⬇️ Download original Excel project",
        data=Path("excle sales project.xlsx").read_bytes(),
        file_name="excle sales project.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

# ============================================================
# TAB 3 — POWER BI DASHBOARD
# ============================================================
with tab3:
    st.header("📈 Power BI Dashboard")

    st.warning(
        "A .pbix file cannot be directly rendered by Streamlit. "
        "Publish the report to Power BI Service and paste its embed URL below."
    )

    powerbi_url = st.text_input(
        "Power BI embed URL",
        placeholder="Paste your Power BI 'Publish to web' or approved embed URL here"
    )

    if powerbi_url.strip():
        if powerbi_url.startswith("http://") or powerbi_url.startswith("https://"):
            st.success("Power BI URL received. Loading report...")
            components.iframe(powerbi_url.strip(), height=750, scrolling=True)
        else:
            st.error("Please enter a complete URL beginning with https://")
    else:
        st.markdown("""
### How to connect your Power BI report

1. Open your `power bi sales project.pbix` in Power BI Desktop.
2. Publish the report to Power BI Service.
3. Copy the appropriate report/embed URL.
4. Paste it into the box above.
5. The report will appear inside this tab.

**Important:** Do not use a public embed for confidential data. Use an authenticated/organization-approved embedding method when the report contains private information.
        """)

    st.divider()
    st.subheader("📥 Power BI project file")
    st.download_button(
        "⬇️ Download Power BI PBIX file",
        data=Path("power bi sales project.pbix").read_bytes(),
        file_name="power bi sales project.pbix",
        mime="application/octet-stream",
    )
