from phi.agent import Agent
from phi.model.groq import Groq
from phi.tools.duckduckgo import DuckDuckGo
from phi.tools.yfinance import YFinanceTools
from dotenv import load_dotenv

load_dotenv()

# Initialize Phi Agents

web_agent = Agent(
    name="Web Agent",
    role="Search the web",
    model=Groq(id="meta-llama/llama-4-maverick-17b-128e-instruct"),
    tools=[DuckDuckGo()],
    instructions=["Always include sources."],
    show_tool_calls=True,
    markdown=True,
)
finance_agent = Agent(
    name="Finance Agent",
    role="Process financial queries",
    model=Groq(id="meta-llama/llama-4-maverick-17b-128e-instruct"),
    tools=[YFinanceTools(stock_price=True, analyst_recommendations=True, stock_fundamentals=True)],
    show_tool_calls=True,
    markdown=True,
    instructions=["use tables to display data."]
)

agent_team = Agent(
    team=[web_agent, finance_agent],
    model=Groq(id="meta-llama/llama-4-maverick-17b-128e-instruct"),
    instructions=["Always include sources.", "use tables to display data"],
    show_tool_calls=True,
    markdown=True,
)
agent_team.print_response("summarize analyst recommendations and share latest news about MSFT")

