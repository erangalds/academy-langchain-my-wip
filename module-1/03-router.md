# Router

In our earlier exercise, we built a graph that uses `messages` as state and a chat model with bount tools. We saw that the graph can:

+ Return a tool call
+ Return a natural language response 

This is a main behavior of a *router*, where the chat model routes between a direct response or a tool call based upon the user input. Below is a simple example of an agent, where the LLM is directing the control flow either by calling a tool or just responding directly. 

![Simple Routing Agent](./images/m3-router-agent.png)

Let us extend our graph to work with eitehr output. 

```python
from python_dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

def multiply(a: int, b: int) -> int:
    """Multiply a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

llm = ChatOpenAI(model="gpt-4o-mini")
llm_with_tools = llm.bind_tools([multiply])
```

<br>

`langgraph` library has a built in `ToolsNode`, where we can simply pass a list of our tools to initialize it. Similary we can use built-in `tools_condition` as our conditional edge. 

<br>

```python
from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition

# Node
def tool_calling_llm(state: MessagesState):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_node("tools", ToolNode([multiply]))
builder.add_edge(START, "tool_calling_llm")
builder.add_conditional_edges(
    "tool_calling_llm",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", END)
graph = builder.compile()

graph_png = graph.get_graph().draw_mermaid_png()

with open('images/m3-router-agent-graph.png', 'wb') as f:
    f.write(graph_png)
```

![Simple Routing Agent](./images/m3-router-agent-graph.png)

Let's run the graph now. 

```python
from langchain_core.messages import HumanMessage
messages = [HumanMessage(content="Hello, what is 2 multiplied by 2?")]
messages = graph.invoke({"messages": messages})
for m in messages['messages']:
    m.pretty_print()
```


