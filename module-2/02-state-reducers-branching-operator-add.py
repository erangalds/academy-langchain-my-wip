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