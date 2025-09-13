# Simple State Graph

Let us build a very simple graph with 3 nodes and one conditional edge in it as shown below. 

![simple-state-graph](./images/m1-simple-state-graph.png)

## State

First, we need to define the `State` of the graph. The `State` schema serves as the input schema for all Nodes and Edges in the graph. 

```python
from typing import TypedDict

class State(TypedDict):
    graph_state: str
```

## Nodes
`Nodes` are just python functions which defines what activity each node takes within the process. The first positional argument is the `state`, as defined above. Each node can access the key, `graph_state`, with `state['graph_state']`. Each node `return` a new value of the `state` key `graph_state`. 

By default, the new value returned by each node will override the prior state value. 

```python
def node_1(state: State) -> State:
    print('-----Node 1-----')
    state['graph_state'] = state['graph_state'] + 'I am'
    return state

def node_2(state: State) -> State:
    print('-----Node 2-----')
    state['graph_state'] = state['graph_state'] + ' happy'

    return state

def node_3(state: State) -> State:
    print('-----Node 3-----')
    state['graph_state'] = state['graph_state'] + ' sad'

    return state
```

## Edges

***Edges*** connec the nodes. Normal edges are used if we want to always go from node-1 to node-2. A ***Conditional Edge*** is used if we want to optionally route between nodes. 

**Conditional Edges** are implemented as functions that return the next node to visit based upon some logic. 

```python
import randon
from typing import Literal

def decide_mood(state) -> Literal['node_2', 'node_3']:
    user_input = state['graph_state']

    # For this simple demo we use a random variable to decide the next node.
    if random.random() < 0.5:
        return 'node_2'
    else:
        return 'node_3'
```

## Graph Construction

Now we have defined our ***State*** and ***Node Functions***. Next step is to define the ***Graph*** and built it. 

The `StateGraph` is the *graph class* that we can use. First we need to initialize the **StateGraph** instance with `State` class we defined above. After that, we can add our `nodes` and `edges`. The `START` and `END` nodes are special nodes that sends the user input to the graph, to indicate where to start and end the graph. Finally we compile our graph. After than if we want we can visualize the graph. 

```python
from langgraph.graph import StateGraph, START, END

# Build the Graph
builder = StateGraph(State)
builder.add_node('node_1', node_1)
builder.add_node('node_2', node_2)
builder.add_node('node_3', node_3)

# Graph Logic
builder.add_edge(START, 'node_1')
builder.add_conditional_edge('node_1', decide_mood)
builder.add_edge('node_2', END)
builder.add_edge('node_3', END)

# Compile the graph
graph = builder.compile()

graph_png = graph.get_graph().draw_mermaid_png() 

with open("images/01-simple_state_graph.png", "wb") as f:
    f.write(graph_png)
```

Below is the State Graph we just finished building. 

![simple-state-graph](./images/01-simple_state_graph.png)

## Graph Invocation

The compiled graph implements the ***runnable*** protocol of LangChain. This provides a standard way to execute LangChain components. `invoke` is one of the standard methods in this interface. 

```python
initial_input = {'graph_state': 'Hi, I am Eranga'}
result = graph.invoke(initial_input)

print('-----Final State-----')
print(result)
```





