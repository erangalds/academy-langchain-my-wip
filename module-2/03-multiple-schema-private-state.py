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