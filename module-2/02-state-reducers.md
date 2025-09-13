# State Reducers

Reducers, specify how state updates are performed on specific keys / channels in the state schema. 

## Default Overwriting State

Let's use `TypedDict` as our state schema. 

```python
from typing import TypedDict 
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    value : int

def node_1(state):
    print('---- node 1 ----')
    return {'value': state['value'] + 1}

# Build the graph.
builder = StateGraph(State)
builder.add_node('node_1', node_1)

# Logic
builder.add_edge(START, 'node_1')
builder.add_edge('node_1', END)

# Add
graph = builder.compile()

# View
with open('images/02-state-reducers-default-overwrite.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

result = graph.invoke(
    {'value': 1}
)

print('Final State:', result)
```

![Default Overwrite](images/02-state-reducers-default-overwrite.png)

By default, LangGraph doesn't know the preferred way to update the state. Therefore, it will just overwrite tthe value of `value` in `node_1`. 

## Branching

Now let's consider a scenario where our nodes branch out to process in parallel. 

```python
from typing import TypedDict 
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    value : int

def node_1(state):
    print("---Node 1---")
    return {"value": state['value'] + 1}

def node_2(state):
    print("---Node 2---")
    return {"value": state['value'] + 1}

def node_3(state):
    print("---Node 3---")
    return {"value": state['value'] + 1}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_1", "node_3")
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Add
graph = builder.compile()

# View
with open('images/02-state-reducers-default-overwrite.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())
```

![Branching](images/02-state-reducers-branching.png)

Let's invoke thee graph now. 

```python
result = graph.invoke(
    {'value': 1}
)

print('Final State:', result)
```

We get an error as below. 

![Branching Error](images/branching-error.png)

This is because when we use a branch, both `node_2` and `node_3` runs in parallel, which means they run in the same step of the graph. They both attempt to overwrite the state within the same step. This is ambiguours for the graph!, because it doesn't know which state is should keep. 

## Reducers

***Reducers*** give us a general way to address this problem. They specify how to perform updates. We can use the `Annotated` type to specify a reducer function. 

Let's consider a case where we need to append the new value returned from each node rather than overwriting them. In this case, we just need a reducer that can perform this: `operator.add`. This is a function from python's built-in operator module. When `operator.add` is applied to lists, it performs list concatenation. 

```python
from operator import add
from typing import Annotated

class State(TypedDict):
    value: Annotated[list[int], add]

def node_1(state):
    print("---Node 1---")
    return {"value": [state['value'][0] + 1]}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)

# Add
graph = builder.compile()

# View
with open('images/02-state-reducers-operator-add.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())
```

Let us now run the graph. 

```python
result = graph.invoke(
    {'value': [1]}
)

print('Final State:', result)
```

Let's now look at how to use the same with branching. 

```python
from operator import add
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    value: Annotated[list[int], add]

def node_1(state):
    print("---Node 1---")
    return {"value": [state['value'][-1] + 1]}

def node_2(state):
    print("---Node 2---")
    return {"value": [state['value'][-1] + 1]}

def node_3(state):
    print("---Node 3---")
    return {"value": [state['value'][-1] + 1]}

# Build graph
builder = StateGraph(State)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_1", "node_3")
builder.add_edge("node_2", END)
builder.add_edge("node_3", END)

# Add
graph = builder.compile()

# View
with open('images/02-state-reducers-branching-operator-add.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

result = graph.invoke(
    {'value': [1]}
)

print('Final State:', result)
```

## Custom Reducers

Let's assume we want to handle initial input coming as `None`. In that case then the default `operator.add` will fail. Therefore, to handle such cases we can write our own custom reducers. 

```python
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

def reduce_list(left: list | None, right: list | None) -> list:
    """Safely combine two lists, handling cases where either or both inputs might be None.

    Args:
        left (list | None): The first list to combine, or None.
        right (list | None): The second list to combine, or None.

    Returns:
        list: A new list containing all elements from both input lists.
               If an input is None, it's treated as an empty list.
    """
    if not left:
        left = []
    if not right:
        right = []
    return left + right

class CustomReducerState(TypedDict):
    value: Annotated[list[int], reduce_list]


def node_1(state):
    print("---Node 1---")
    return {"value": [2]}

# Build graph
builder = StateGraph(CustomReducerState)
builder.add_node("node_1", node_1)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", END)

# Add
graph = builder.compile()

# View
with open('images/02-state-reducers-custom-reducers.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

try:
    print(graph.invoke({"value" : None}))
except TypeError as e:
    print(f"TypeError occurred: {e}")
```

## Messages

When we use `messages` as a key in the State, we can use the built-in reducer, `add_messages`, to handle the messages in state. Additionally to keep things even easier, we can use `MessageState` built in class, which has the `add_messages` reducer built-in. 

Example below. 

```python
from typing import Annotated
from langgraph.graph import MessagesState
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

# Define a custom TypedDict that includes a list of messages with add_messages reducer
class CustomMessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    added_key_1: str
    added_key_2: str
    # etc

# Use MessagesState, which includes the messages key with add_messages reducer
class ExtendedMessagesState(MessagesState):
    # Add any keys needed beyond messages, which is pre-built 
    added_key_1: str
    added_key_2: str
    # etc
```

Let's see `add_messages` reducer in action. 

```python
from langgraph.graph.message import add_messages
from langchain_core.messages import AIMessage, HumanMessage

# Initial state
initial_messages = [AIMessage(content="Hello! How can I assist you?", name="Model"),
                    HumanMessage(content="I'm looking for information on marine biology.", name="Eranga")
                   ]

# New message to add
new_message = AIMessage(content="Sure, I can help with that. What specifically are you interested in?", name="Model")

# add messages with default behavior
print('Default Add Messages Reducer: ')
result = add_messages(initial_messages , new_message)
print(result)

print('\nUsing id field with the add_messages reducer:')
# Initial state
initial_messages = [AIMessage(content="Hello! How can I assist you?", name="Model", id="1"),
                    HumanMessage(content="I'm looking for information on marine biology.", name="Lance", id="2")
                   ]

# New message to add
new_message = HumanMessage(content="I'm looking for information on whales, specifically", name="Lance", id="2")

# Test
result = add_messages(initial_messages , new_message)
print(result)
```

### Removal 

`add_messages` also enable message removal. For this we need to use `RemoveMessage` from langchain_core. 

Below is an example

```python
print('\nUsing RemoveMessage function with the add_messages reducer:')

from langchain_core.messages import RemoveMessage

# Message list
messages = [AIMessage("Hi.", name="Bot", id="1")]
messages.append(HumanMessage("Hi.", name="Lance", id="2"))
messages.append(AIMessage("So you said you were researching ocean mammals?", name="Bot", id="3"))
messages.append(HumanMessage("Yes, I know about whales. But what others should I learn about?", name="Lance", id="4"))

print('Before removing messages:')
print(messages)

# Isolate messages to delete
delete_messages = [RemoveMessage(id=m.id) for m in messages[:-2]]
print('\nMessages to remove:')
print(delete_messages)

result = add_messages(messages , delete_messages)

print('\nAfter removing messages:')
print(result)
```








