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
