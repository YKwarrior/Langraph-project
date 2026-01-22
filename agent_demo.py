from typing import Annotated, Literal, TypedDict

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# 1. Define Tools
@tool
def get_weather(city: str):
    """Use this to get the weather for a specific city."""
    # Build a fake weather for demo purposes
    if "sf" in city.lower() or "francisco" in city.lower():
        return "It's sunny and 65 degrees in San Francisco."
    elif "ny" in city.lower() or "york" in city.lower():
        return "It's cloudy and 50 degrees in New York."
    return "Weather data not available for this city."

tools = [get_weather]

# 2. Define State
class State(TypedDict):
    messages: Annotated[list, add_messages]

# 3. Initialize LLM with Tools
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
llm_with_tools = llm.bind_tools(tools)

# 4. Define Nodes
def chatbot(state: State):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# ToolNode is a prebuilt node that runs tools
tool_node = ToolNode(tools=tools)

# 5. Build Graph
graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", tool_node)

graph_builder.add_edge(START, "chatbot")

# Conditional edge: checks if the last message has tool calls
# If yes -> "tools", Else -> END
graph_builder.add_conditional_edges(
    "chatbot",
    tools_condition,
)

# From tools, we always go back to chatbot to let the LLM generate a final answer
graph_builder.add_edge("tools", "chatbot")

graph = graph_builder.compile()

# 6. Run Graph
if __name__ == "__main__":
    print("Running Agent LangGraph Demo with Tools...")
    
    # Example 1: Simple query
    print("\n--- Example 1: General Chat ---")
    res1 = graph.invoke({"messages": [("user", "Hi, who are you?")]})
    print(res1["messages"][-1].content)
    
    # Example 2: Tool usage
    print("\n--- Example 2: Tool Usage (Weather) ---")
    res2 = graph.invoke({"messages": [("user", "What's the weather like in Delhi?")]})
    
    # Print exchange
    for m in res2["messages"]:
        # Simple content print
        if hasattr(m, "tool_calls") and m.tool_calls:
             print(f"AI (Tool Call): {m.tool_calls}")
        elif m.type == "tool":
             print(f"Tool Output: {m.content}")
        else:
             print(f"{m.type}: {m.content}")
