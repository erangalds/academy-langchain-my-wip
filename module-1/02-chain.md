# Chain

## Goals

Now let's build a simple ***Chain*** that combines below 4 *concepts*. 

+ Using *chat messages* as our graph state

+ Using *chat models* in graph nodes

+ Binding tools to our chat model

+ Executing tool calls in graph nodes


![Chain](./images/m2-chain.png)

## Messages

Chat models can use `messages`, which capture different roles within a conversation. *LangChain* Supports various message types including `HumanMessage`, `AIMessage`, and `SystemMessage` and `ToolMessage`. These represent a message from a human user, from chat model, for the chat model as instruct behavior, and from a tool call.

Let's create a list of messages. Each message can be supplied with a few things:

+ `content`: content of the message

+ `name`: optionally, a message author

+ `response_metadata` - optionally, a dict of metadata (e.g., often populated by model provided for `AIMessages`)


```python
from pprint import pprint
from langchain_core.messages import AIMessage, HumanMessage

messages = [AIMessage(content=f"So you said you were researching ocean mammals?", name="Model")]
messages.append(HumanMessage(content=f"Yes, that's right.",name="Eranga"))
messages.append(AIMessage(content=f"Great, what would you like to learn about.", name="Model"))
messages.append(HumanMessage(content=f"I want to learn about the best place to see Orcas in the US.", name="Eranga"))

for message in messages:
    message.pretty_print()
```

## Chat Models

***Chat Models*** can use a sequence of message as input and support message types, as discussed above. 

```python
from python-dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Loading ENV variables
load_dotenv()

llm = ChatOpenAI(model='gpt-4o-mini')
result = llm.invoke(messages)

print(f'Type of result: {type(result)}\n\n') 

result.pretty_print()
```

## Tools

***Tools*** are useful whenever you want a model to interact with external systems. External systems (e.g. APIs) often require a particular input schema or payload, rather than natural language. When we bind an API, for example, as a tool we given the model awareness of the required input schema. The model will choose to call a tool based upon the natural language input from the user, and it will return an output that adheres to the tool's schema. 

Let's see a simple tool call in action. 

We are going to create a python function named `multiply` and use it as a tool. 

```python
print(f'\n\nTool Calling\n\n')

def multiply(a: int, b: int) -> int:
    """
    Multiply a and b

    Args: 
        a: first int
        b: second int
    """
    return a * b

llm_with_tools = llm.bind_tools([multiply])

tool_call_output = llm_with_tools.invoke(
    [HumanMessage(
        content=f'What is 2 multiplied by 3',
        name = 'Eranga'
    )]
)

print(f'Tool Call Output: {tool_call_output.tool_calls}\n\n')

print(f'Tool Call Messagae:\n\n')
tool_call_output.pretty_print()
```

## Using Messages as State

Let's use `messages` in our graph state. Let's define our state `MessageState`, as a `TypedDict` with a single key `messages`. `messages` is simply a list of `messages`, as we defined above. 

```python
from typing import TypedDict 
from langchain_core.messages import AnyMessage

class MessageState(TypedDict): 
    messages: list[AnyMessage]
```

## Reducers

Each node, when returning the new value of a state key, it will override the prior value. But if we are to append all the messages as the graph progresses, then we need to use a reducer function. ***Reducer Functions*** allow us to specify how state updates are performed. If no reducer function is specified, then it is aasumed that updates to the key should override it as we saw before. But to append messages, we can use the pre-built `add_messages` reducer. This ensures that any messages are appended to the existing list of messages. For this to work we need to annotate our `messages` key with the `add_messages` reducer function as metadata. 

```python
from typing import Annotated
from langgraph.graph.message import add_messages

class MessageState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

Since having a list of messages in graph state is so common, LangGraph has pre-built `MessageState`.

`MessageState` is defined:

+ with a pre-build single `messages` key
+ this is a list of `AnyMessage` objects
+ It uses the `add_messages` reducer

```python
from langgraph.graph import MessagesState

class MessagesState(MessagesState):
    pass
```

## Graph with Tool Calling

Now let's use `MessagesState` with a graph.

```python
from langgraph.graph import StateGraph, START, END

# Node
def tool_calling_llm(state: MessagesState):
    return {'messages': llm_with_tools.invoke(state['messages'])}

# Build graph
builder = StateGraph(MessagesState)
builder.add_node("tool_calling_llm", tool_calling_llm)
builder.add_edge(START, "tool_calling_llm")
builder.add_edge("tool_calling_llm", END)
graph = builder.compile()

graph_png = graph.get_graph().draw_mermaid_png()

with open('images/m2-chain-tool-calling.png', 'wb') as f:
    f.write(graph_png)
```

Let's see the graph. 

![Tool Calling Graph](./images/m2-chain-tool-calling.png)

```python
print(f'\n\nInvoking Graph with a normal message\n\n')
messages = graph.invoke({"messages": HumanMessage(content="Hello!")})
for m in messages['messages']:
    m.pretty_print()

print(f'\n\nInvoking Graph with a tool call message\n\n')
messages = graph.invoke({"messages": HumanMessage(content="Multiply 2 and 3")})
for m in messages['messages']:
    m.pretty_print()

```




