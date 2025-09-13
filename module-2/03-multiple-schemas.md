# Multiple Schemas

Typically all graph nodes communicate with a single schema. Also, this single schemas contains the graph's input and output keys / channels. 

But there could be cases where we may want a bit more control over this:

+ Internal nodes may pass information that is not required in the graph's input / output. 

+ We may also want to use different input / output schemas for the graph. The output might, for example, only contain a single relevant output key. 

Let's see how to use handle these different usecases now. 

## Private State

This is useful for anything needed as part of the intermediate working logic of the graph, but not relevant for the overall graph input or output. 

Let's see an example now. 

```python
from typing_extensions import TypedDict
from IPython.display import Image, display
from langgraph.graph import StateGraph, START, END

class OverallState(TypedDict):
    overall_value: int

class PrivateState(TypedDict):
    private_value: int

def node_1(state: OverallState) -> PrivateState:
    print("---Node 1---")
    return {"private_value": state['overall_value'] + 1}

def node_2(state: PrivateState) -> OverallState:
    print("---Node 2---")
    return {"overall_value": state['private_value'] + 1}

# Build graph
builder = StateGraph(OverallState)
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)

# Logic
builder.add_edge(START, "node_1")
builder.add_edge("node_1", "node_2")
builder.add_edge("node_2", END)

# Add
graph = builder.compile()

# View
with open('images/03-multiple-schema-private-state.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

result = graph.invoke({"overall_value" : 1})

print('Final State:', result)
```

## Input / Output Schema

By default, `StateGraph` takes in a single schema and all nodes are expected to communicate with that schema. However, it is also possible to define explicit input and output schemas for graph. In this case, we define an 'internal' schema that contains all keys relevant to graph operations, but we use specific `input` and `output` schemas to constrain the input and output. 

Let's see an example now. 

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END 

class OverallState(TypedDict):
    question: str
    answer: str
    notes: str

def thinking_node(state: OverallState):
    return {
        "answer": "bye", 
        "notes": "... his name is Lance"
    }

def answer_node(state: OverallState):
    return {"answer": "bye Lance"}

graph = StateGraph(OverallState)
graph.add_node("answer_node", answer_node)
graph.add_node("thinking_node", thinking_node)
graph.add_edge(START, "thinking_node")
graph.add_edge("thinking_node", "answer_node")
graph.add_edge("answer_node", END)

graph = graph.compile()

with open('images/03-multiple-state-input-output-states.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

result = graph.invoke(
    {"question":"hi"}
)

print('Result:', result)
```

![Single Overall State State](images/03-multiple-state-input-output-states.png)

Now let us use seperate `input` and `output` schema with our graph. The main reason to use such separate `input` and `output` schemas is to perform filtering on what keys are permitted on the input and output of the graph. We can use a type hint `state: InputState` to specify the input schemas of each of our `nodes`. 

Example is below. 

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END 

class InputState(TypedDict):
    question: str

class OutputState(TypedDict):
    answer: str

class OverallState(TypedDict):
    question: str
    answer: str
    notes: str

def thinking_node(state: InputState):
    return {
        "answer": "bye", 
        "notes": "... his is name is Eranga"
    }

def answer_node(state: OverallState) -> OutputState:
    return {"answer": "bye Eranga"}

graph = StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)
graph.add_node("answer_node", answer_node)
graph.add_node("thinking_node", thinking_node)
graph.add_edge(START, "thinking_node")
graph.add_edge("thinking_node", "answer_node")
graph.add_edge("answer_node", END)

graph = graph.compile()

with open('images/03-multiple-state-input-output-states.png', 'wb') as f:
    f.write(graph.get_graph().draw_mermaid_png())

result = graph.invoke(
    {"question":"hi"}
)

print('Result:', result)
```

We can see that the `output` schema constrains the output to only the `answer` key. 

