import streamlit as st
import yfinance as yf
from datetime import datetime, timedelta
from phi.agent import Agent
from phi.model.groq import Groq
from phi.tools.duckduckgo import DuckDuckGo
from phi.tools.yfinance import YFinanceTools
from dotenv import load_dotenv
import time

load_dotenv()

# === Agents Initialization ===
web_agent = Agent(
    name="Web Agent",
    role="Search the web",
    model=Groq(id="meta-llama/llama-4-maverick-17b-128e-instruct"),
    tools=[DuckDuckGo()],
    instructions=["Always include sources."],
    show_tool_calls=False,
    markdown=True,
)

finance_agent = Agent(
    name="Finance Agent",
    role="Process financial queries",
    model=Groq(id="meta-llama/llama-4-maverick-17b-128e-instruct"),
    tools=[YFinanceTools(stock_price=True, analyst_recommendations=True, stock_fundamentals=True)],
    show_tool_calls=False,
    markdown=True,
    instructions=["Use tables to display data."],
)

agent_team = Agent(
    team=[web_agent, finance_agent],
    model=Groq(id="meta-llama/llama-4-maverick-17b-128e-instruct"),
    instructions=["Always include sources.", "Use tables to display data."],
    show_tool_calls=False,
    markdown=True,
)

# === Streamlit UI ===
st.set_page_config(page_title="Finance Dashboard", layout="wide")

st.markdown("""
    <style>
        .big-font {
            font-size:36px !important;
            font-weight: bold;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="big-font">📈 Finance Agent Dashboard</p>', unsafe_allow_html=True)

# === Sidebar: Auto-refresh and Multi-stock selection ===
with st.sidebar:
    st.header("⚙️ Settings")
    st.markdown("**🔔 Auto-refresh** (every X seconds)")
    refresh_interval = st.slider("Refresh Interval (seconds)", 0, 300, 0, step=10)
    if refresh_interval > 0:
        time.sleep(refresh_interval)
        st.rerun()

    tickers = st.multiselect(
        "🧺 Compare Stocks (Charts only)", ["AAPL", "TSLA", "MSFT", "GOOGL", "AMZN", "NVDA"],
        default=["AAPL", "MSFT"]
    )

# === Main Ticker Input ===
ticker = st.text_input("Enter a stock symbol (e.g., AAPL, TSLA, MSFT):", value="AAPL").strip().upper()

# === Tabs ===
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Stock Info", 
    "🧠 Analyst Recommendations", 
    "📰 News", 
    "📈 Charts & Comparison", 
    "🌐 General Search"
])


with tab1:
    st.subheader("📊 Stock Information")
    if st.button("Get Stock Info", key="info"):
        with st.spinner("Fetching stock data..."):
            query = f"Show stock price and financial fundamentals of {ticker}."
            try:
                response = agent_team.run(query)
                if response and response.content:
                    st.markdown(response.content, unsafe_allow_html=True)
                else:
                    st.warning("No meaningful response returned.")
            except Exception as e:
                st.error(f"⚠️ There was a problem reaching the AI service:\n\n{str(e)}")

with tab2:
    st.subheader("🧠 Analyst Recommendations")
    if st.button("Get Analyst Ratings", key="ratings"):
        with st.spinner("Getting analyst views..."):
            query = f"Summarize analyst recommendations for {ticker}."
            try:
                response = agent_team.run(query)
                if response and response.content:
                    st.markdown(response.content, unsafe_allow_html=True)
                else:
                    st.warning("No meaningful response returned.")
            except Exception as e:
                st.error(f"⚠️ There was a problem reaching the AI service:\n\n{str(e)}")

with tab3:
    st.subheader("📰 Latest News")
    if st.button("Get News", key="news"):
        with st.spinner("Searching for latest news..."):
            query = f"Get the latest financial news about {ticker}."
            try:
                response = agent_team.run(query)
                if response and response.content:
                    st.markdown(response.content, unsafe_allow_html=True)
                else:
                    st.warning("No meaningful response returned.")
            except Exception as e:
                st.error(f"⚠️ There was a problem reaching the AI service:\n\n{str(e)}")

with tab4:
    st.subheader("📈 Stock Comparison Chart")
    date_range = st.slider("Select Date Range (days back)", 30, 365, 90)
    end = datetime.today()
    start = end - timedelta(days=date_range)

    if tickers:
        data = yf.download(tickers, start=start, end=end)
        if "Adj Close" in data.columns:
            chart_data = data["Adj Close"]
        else:
            chart_data = data["Close"]
        st.line_chart(chart_data)
    else:
        st.info("Select at least one ticker from the sidebar to view comparison chart.")

with tab5:
    st.subheader("🌐 Ask Anything (Web & Finance Search)")
    user_question = st.text_area("Enter your question:", placeholder="E.g., What are the key sectors to invest in 2025?")

    if st.button("Search", key="general_search"):
        if user_question.strip():
            with st.spinner("Searching..."):
                try:
                    response = agent_team.run(user_question)
                    if response and response.content:
                        st.markdown(response.content, unsafe_allow_html=True)
                    else:
                        st.warning("No meaningful response returned.")
                except Exception as e:
                    st.error(f"⚠️ There was a problem reaching the AI service:\n\n{str(e)}")
        else:
            st.warning("Please enter a valid question.")
