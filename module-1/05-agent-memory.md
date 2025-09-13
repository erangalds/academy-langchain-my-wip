# Agent Memory

Previously we built a simple generic agent architecture which

+ `act`: let the model call specific tools. 
+ `observe`: pass the tool output back to the model. 
+ `reason`: let the model reason about the tool output to decide what to do next (e.g. call another tool or just respond directly). 

![ReAct Agent](./images/m4-react-agent.png)

Now, we are going to add memory to the agent. 

```python
from langchain_openai import ChatOpenAI

def multiply(a: int, b: int) -> int:
    """Multiply a and b.

    Args:
        a: first int
        b: second int
    """
    return a * b

# This will be a tool
def add(a: int, b: int) -> int:
    """Adds a and b.

    Args:
        a: first int
        b: second int
    """
    return a + b

def divide(a: int, b: int) -> float:
    """Divide a and b.

    Args:
        a: first int
        b: second int
    """
    return a / b

tools = [add, multiply, divide]
llm = ChatOpenAI(model="gpt-4o")
llm_with_tools = llm.bind_tools(tools)

from langgraph.graph import MessagesState
from langchain_core.messages import HumanMessage, SystemMessage

# System message
sys_msg = SystemMessage(content="You are a helpful assistant tasked with performing arithmetic on a set of inputs.")

# Node
def assistant(state: MessagesState):
   return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}

from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode
from IPython.display import Image, display

# Graph
builder = StateGraph(MessagesState)

# Define nodes: these do the work
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Define edges: these determine how the control flow moves
builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    # If the latest message (result) from assistant is a tool call -> tools_condition routes to tools
    # If the latest message (result) from assistant is a not a tool call -> tools_condition routes to END
    tools_condition,
)
builder.add_edge("tools", "assistant")
react_graph = builder.compile()

# Show
display(Image(react_graph.get_graph(xray=True).draw_mermaid_png()))
```

## Memory

Before explaining what *memory* is and how to add that, let's run our agent as it is. 

```python
messages = [HumanMessage(content="Add 3 and 4.")]
messages = react_graph.invoke({"messages": messages})
for m in messages['messages']:
    m.pretty_print()
```

Now let us run it again but let's refer to the previous output. 

```python
messages = [HumanMessage(content="Multiply that by 2.")]
messages = react_graph.invoke({"messages": messages})
for m in messages['messages']:
    m.pretty_print()
```

We can see that, the agent was not able to understand. This is because *state* is *transient* to a single graph execution. This limits our ability to have multi-turn conversationss with interruptions. We can use *persistence* to address this. 

**LangGraph** can use something called a *checkpointer* to automatically save the graph state after each step. This built-in persistence layer gives us memory, allowing **LangGraph** to pick up from the last state update. One of the easiest checkpointers to use is the `MemorySaver`, an in-memory key-value store for Graph state. All we need to do it simply compile the graph with a checkpointer. 

```python
from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()
react_graph_memory = builder.compile(checkpointer=memory)
```

When we use memory, we need to specify a `thread_id`. This `thread_id` will store our collection of graph states. 

![Checkpointer](./images/m5-checkpointer.png)

Here is what's happenning. 

+ The `checkpointer` write the state at every step of the graph
+ These `checkpoints` are saved in a thread
+ We can access that thread in the future using the `thread_id`

Let's use it now. 

```python
# Specify a thread
config = {"configurable": {"thread_id": "1"}}

# Specify an input
messages = [HumanMessage(content="Add 3 and 4.")]

# Run
messages = react_graph_memory.invoke({"messages": messages},config)
for m in messages['messages']:
    m.pretty_print()
```

If we pass the same `thread_id`, then we can proceed from the previously logged state checkpoint. 

```python
messages = [HumanMessage(content="Multiply that by 2.")]
messages = react_graph_memory.invoke({"messages": messages}, config)
for m in messages['messages']:
    m.pretty_print()
```

