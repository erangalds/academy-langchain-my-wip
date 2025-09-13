from operator import add
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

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

result = graph.invoke(
    {'value': [1]}
)

print('Final State:', result)

