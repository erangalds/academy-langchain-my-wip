# State Schema

In this module we are going to build a deeper understanding of both state and memory. First, let's review a few different ways to define our state schema of the agent. 

## Schema

When we define a `LangGraph` `StateGraph`, we use a state schema. This state schema represents the structure and types of data that our graph will use. All nodes gets access to this state schema and they are expected to communicate with that schema. 

We have flexibility in LangGraph to define this state schema structure. 

## `TypedDict`

We can use `TypedDict` class from python's `typing` module. It allows us to specify keys and their corresponding value types. But these are type hints, therefore all we can do is use static type checkers like *mypy* to catch potential type-related errors before the code runs. They will not be enforced at runtime. 

Example

```python
from typing import TypedDict

class TypedDictState(TypedDict):
    name: str
    age: int
```

If we need we can use things like `Literal` type hint

```python
from typing import Literal

class TypedDictState(TypedDict):
    name: str
    mood: Literal['happy', 'sad']
```

Then we can use this in LangGraph by passing that into the `StateGraph` constructor. 

```python
import random
from langgraph.graph import StateGraph, START, END

def node_1(state):
    print('--- Node 1 ---')
    return {'name': state['name'] + ' is ....'}

def node_2(state):
    print('--- Node 2 ---')
    return {'mood': 'happy'}

def node_3(state):
    print('--- Node 3 ---')
    return {'mood': 'sad'}

def decide_mood(state) -> Literal['happy', 'sad']:
    if random.randon() < 0.5:
        return 'node_2'
    else:
        return 'node_3'

# Build Graph
builder = StateGraph(TypedDictState)
builder.add_node('node_1', node_1)
builder.add_node('node_2', node_2)
builder.add_node('node_3', node_3)

# Logic
builder.add_edge(START, 'node_1')
builder.add_conditional_edges('node_1', decide_mood)
builder.add_edge('node_2', END)
builder.add_edge('node_3', END)

# Compile Graph
graph = builder.compile()

with open('images/01-state-schema.png', 'wb') as file:
    file.write(graph.get_graph().draw_mermaid_png())
```

![State Schem Agent](images/01-state-schema.png)


We can now invoke the Agent as below. 

```python
graph.invoke(
    {'name': 'eranga'}
)
```


## Python Dataclass

We can use python's `dataclasses` as another way to define structured data. Python's `dataclasses` offer a concise syntax for creating classes that are primarily used to store data. 

```python
from dataclasses import dataclass

@dataclass
class DataclassState:
    name: str
    mood: Literal['happy', 'sad'] = 'sad' # Default value
```

To access the keys of a `dataclass`, we just need to modify the subscripting used in `node_1` as `state.name`. Since LangGraph stores each key of our state object separately, we can still use a dictionary object as the returned object in the nodes. The object returned by the node only needs to have keys of that match that of our in state schema. 

```python
import random
from langgraph.graph import StateGraph, START, END

def node_1(state):
    print('--- Node 1 ---')
    return {'name': state['name'] + ' is ....'}

def node_2(state):
    print('--- Node 2 ---')
    return {'mood': 'happy'}

def node_3(state):
    print('--- Node 3 ---')
    return {'mood': 'sad'}

def decide_mood(state) -> Literal['node_2', 'node_3']:
    if random.random() < 0.5:
        return 'node_2'
    else:
        return 'node_3'

# Build Graph
builder = StateGraph(DataclassState)
builder.add_node('node_1', node_1)
builder.add_node('node_2', node_2)
builder.add_node('node_3', node_3)

# Logic
builder.add_edge(START, 'node_1')
builder.add_conditional_edges('node_1', decide_mood)
builder.add_edge('node_2', END)
builder.add_edge('node_3', END)

# Compile Graph
graph = builder.compile()

with open('images/01-state-schema-dataclasses.png', 'wb') as file:
    file.write(graph.get_graph().draw_mermaid_png())
```

Let's see the graph. 

![State Schema Agent with Dataclass](images/01-state-schema-dataclasses.png)

Let us now invoke the agent. 

```python
result = graph.invoke(
    {'name': 'eranga', 'mood': 'happy'}
)
```

## Pydantic

Both `TypedDict` and `dataclasses` provdie type hints but they don't enforce types at runtime. This means we can assign invalid values without raising an error. 

Pydantic is a data validation and settings management library using python type annotations. It's the best way for defining state schemas in LangGraph due to its validation capabilities. Pydantic can perform validation to check whether data conforms to the specified types and constraints at the runtime. 

Let us see an example now. 


```python
from pydantic import BaseModel, field_validator, ValidationError

class PydanticState(BaseModel):
    name: str
    mood: str # "happy" or "sad" 

    @field_validator('mood')
    @classmethod
    def validate_mood(cls, value):
        # Ensure the mood is either "happy" or "sad"
        if value not in ["happy", "sad"]:
            raise ValueError("Each mood must be either 'happy' or 'sad'")
        return value

```

Now we can use `PydanticState` in our graph seamlessly. 

```python
# Build Graph
import random
from langgraph.graph import StateGraph, START, END
from typing import Literal

def node_1(state):
    print('--- Node 1 ---')
    return {'name': state.name + ' is ....'}

def node_2(state):
    print('--- Node 2 ---')
    return {'mood': 'happy'}

def node_3(state):
    print('--- Node 3 ---')
    return {'mood': 'sad'}

def decide_mood(state) -> Literal['node_2', 'node_3']:
    if random.random() < 0.5:
        return 'node_2'
    else:
        return 'node_3'

# Build Graph
builder = StateGraph(PydanticState)
builder.add_node('node_1', node_1)
builder.add_node('node_2', node_2)
builder.add_node('node_3', node_3)

# Logic
builder.add_edge(START, 'node_1')
builder.add_conditional_edges('node_1', decide_mood)
builder.add_edge('node_2', END)
builder.add_edge('node_3', END)

# Compile Graph
graph = builder.compile()

with open('images/01-state-schema-pydantic.png', 'wb') as file:
    file.write(graph.get_graph().draw_mermaid_png())
```

![State Schema Agent with Pydantic](images/01-state-schema-pydantic.png)

Now we can invoke the graph. 

```python
graph.invoke(PydanticState(name="Lance",mood="sad"))
```





