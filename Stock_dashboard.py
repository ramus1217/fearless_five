import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import date
from sklearn.linear_model import LinearRegression
import numpy as np

# ---------------------------
# PAGE CONFIG
# ---------------------------
st.set_page_config(
    page_title="Advanced Automobile Stock Dashboard",
    page_icon="🚗",
    layout="wide"
)

# ---------------------------
# CUSTOM CSS
# ---------------------------
st.markdown("""
<style>
.metric-container {
    background-color: #f0f2f6;
    padding: 10px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# COMPANY LIST
# ---------------------------
company_names = {
    "TSLA": "Tesla",
    "TATAMOTORS.NS": "Tata Motors",
    "M&M.NS": "Mahindra & Mahindra",
    "MARUTI.NS": "Maruti Suzuki"
}

# ---------------------------
# TITLE
# ---------------------------
st.title("🚗 Advanced Automobile Stock Market Dashboard")

# ---------------------------
# SIDEBAR
# ---------------------------
st.sidebar.header("Dashboard Controls")

start_date = st.sidebar.date_input(
    "Start Date",
    date(2025, 1, 1)
)

end_date = st.sidebar.date_input(
    "End Date",
    date.today()
)

stock = st.sidebar.selectbox(
    "Choose Company",
    list(company_names.keys())
)

# ---------------------------
# DOWNLOAD DATA
# ---------------------------
with st.spinner("Loading stock data..."):
    data = yf.download(
        stock,
        start=start_date,
        end=end_date,
        auto_adjust=True
    )

if data.empty:
    st.error("No stock data available.")
    st.stop()

# ---------------------------
# DATA PROCESSING
# ---------------------------
stock_data = data[["Open", "High", "Low", "Close", "Volume"]].copy()

# Convert all columns to 1D Series if needed
for col in ["Open", "High", "Low", "Close", "Volume"]:
    if isinstance(stock_data[col], pd.DataFrame):
        stock_data[col] = stock_data[col].iloc[:, 0]

stock_data["MA20"] = stock_data["Close"].rolling(20).mean()
stock_data["MA50"] = stock_data["Close"].rolling(50).mean()
stock_data["MA100"] = stock_data["Close"].rolling(100).mean()

stock_data["Daily Return %"] = (
    stock_data["Close"].pct_change() * 100
)

# ---------------------------
# HEADER
# ---------------------------
st.subheader(
    f"Selected Company: {company_names[stock]}"
)

# ---------------------------
# KPI METRICS
# ---------------------------
st.subheader("📊 Stock Summary")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Highest Price",
        round(stock_data["High"].max(), 2)
    )

with col2:
    st.metric(
        "Lowest Price",
        round(stock_data["Low"].min(), 2)
    )

with col3:
    st.metric(
        "Average Close",
        round(stock_data["Close"].mean(), 2)
    )

with col4:
    st.metric(
        "Current Price",
        round(stock_data["Close"].iloc[-1], 2)
    )

# ---------------------------
# EXTRA METRICS
# ---------------------------
col5, col6 = st.columns(2)

total_return = (
    (stock_data["Close"].iloc[-1]
     - stock_data["Close"].iloc[0])
    /
    stock_data["Close"].iloc[0]
) * 100

volatility = stock_data["Daily Return %"].std()

with col5:
    st.metric(
        "Total Return %",
        round(total_return, 2)
    )

with col6:
    st.metric(
        "Volatility %",
        round(volatility, 2)
    )

# ---------------------------
# TABLE
# ---------------------------
st.subheader("📋 Stock Data")

st.dataframe(stock_data)

csv = stock_data.to_csv().encode("utf-8")

st.download_button(
    "⬇ Download CSV",
    csv,
    "stock_data.csv",
    "text/csv"
)

# ---------------------------
# CANDLESTICK CHART
# ---------------------------
st.subheader("📈 Candlestick Analysis")

fig = make_subplots(
    rows=2,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.05,
    row_heights=[0.7, 0.3]
)

fig.add_trace(
    go.Candlestick(
        x=stock_data.index,
        open=stock_data["Open"],
        high=stock_data["High"],
        low=stock_data["Low"],
        close=stock_data["Close"],
        name="Price"
    ),
    row=1,
    col=1
)

fig.add_trace(
    go.Scatter(
        x=stock_data.index,
        y=stock_data["MA20"],
        name="MA20"
    ),
    row=1,
    col=1
)

fig.add_trace(
    go.Scatter(
        x=stock_data.index,
        y=stock_data["MA50"],
        name="MA50"
    ),
    row=1,
    col=1
)

fig.add_trace(
    go.Scatter(
        x=stock_data.index,
        y=stock_data["MA100"],
        name="MA100"
    ),
    row=1,
    col=1
)

fig.add_trace(
    go.Bar(
        x=stock_data.index,
        y=stock_data["Volume"],
        name="Volume"
    ),
    row=2,
    col=1
)

fig.update_layout(
    height=800,
    title=f"{company_names[stock]} Stock Analysis",
    xaxis_rangeslider_visible=False
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ---------------------------
# DAILY RETURN CHART
# ---------------------------
st.subheader("📉 Daily Returns")

st.line_chart(
    stock_data["Daily Return %"]
)

# ---------------------------
# COMPANY INFORMATION
# ---------------------------
st.subheader("🏢 Company Information")

try:
    ticker = yf.Ticker(stock)
    info = ticker.info

    col1, col2 = st.columns(2)

    with col1:
        st.write(
            "**Sector:**",
            info.get("sector", "N/A")
        )

        st.write(
            "**Industry:**",
            info.get("industry", "N/A")
        )

    with col2:
        st.write(
            "**Market Cap:**",
            info.get("marketCap", "N/A")
        )

        st.write(
            "**Country:**",
            info.get("country", "N/A")
        )

except:
    st.warning(
        "Company information unavailable."
    )

# ---------------------------
# PORTFOLIO CALCULATOR
# ---------------------------
st.subheader("💰 Portfolio Simulator")

investment = st.number_input(
    "Investment Amount",
    min_value=1000,

    value=10000
)

current_price = stock_data["Close"].iloc[-1]

if hasattr(current_price, "iloc"):
    current_price = float(current_price.iloc[0])
else:
    current_price = float(current_price)

shares = investment / current_price

st.write(
    f"Shares You Can Buy: {shares:.2f}"
)

future_value = shares * current_price

st.write(
    f"Current Portfolio Value: ₹{future_value:.2f}"
)

# ---------------------------
# MACHINE LEARNING PREDICTION
# ---------------------------
st.subheader("🤖 30-Day Price Prediction")

df_ml = stock_data[["Close"]].dropna()

df_ml["Day"] = np.arange(
    len(df_ml)
)

X = df_ml[["Day"]]
y = df_ml["Close"]

model = LinearRegression()
model.fit(X, y)

future_days = 30

future_x = np.arange(
    len(df_ml),
    len(df_ml) + future_days
).reshape(-1, 1)

predictions = model.predict(
    future_x
)

predictions = np.array(predictions).flatten()

future_dates = pd.date_range(
    start=df_ml.index[-1],
    periods=future_days + 1,
    freq="D"
)[1:]

pred_df = pd.DataFrame({
    "Date": future_dates,
    "Predicted Price": predictions
})

pred_fig = go.Figure()

pred_fig.add_trace(
    go.Scatter(
        x=df_ml.index,
        y=df_ml["Close"],
        name="Historical Price"
    )
)

pred_fig.add_trace(
    go.Scatter(
        x=pred_df["Date"],
        y=pred_df["Predicted Price"],
        name="Predicted Price"
    )
)

pred_fig.update_layout(
    title="30-Day Forecast"
)

st.plotly_chart(
    pred_fig,
    use_container_width=True
)

st.dataframe(pred_df)

# ---------------------------
# NEWS SECTION
# ---------------------------
st.subheader("📰 Latest News")

try:
    news = ticker.news

    for item in news[:5]:
        st.markdown(
            f"• {item['title']}"
        )

except:
    st.info(
        "News not available."
    )

# ---------------------------
# FOOTER
# ---------------------------
st.markdown("---")

st.write(
    "Developed by: "
    "1. Teja Shree E | "
    "2. Swetha K | "
    "3. Suriya Sree S | "
    "4. Ranjith Kumar K | "
    "5. Ramu S"
)