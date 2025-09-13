from typing import TypedDict

class State(TypedDict):
    graph_state: str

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

import random
from typing import Literal

def decide_mood(state) -> Literal['node_2', 'node_3']:
    user_input = state['graph_state']

    # For this simple demo we use a random variable to decide the next node.
    if random.random() < 0.5:
        return 'node_2'
    else:
        return 'node_3'

from langgraph.graph import StateGraph, START, END

# Build the Graph
builder = StateGraph(State)
builder.add_node('node_1', node_1)
builder.add_node('node_2', node_2)
builder.add_node('node_3', node_3)

# Graph Logic
builder.add_edge(START, 'node_1')
builder.add_conditional_edges('node_1', decide_mood)
builder.add_edge('node_2', END)
builder.add_edge('node_3', END)

# Compile the graph
graph = builder.compile()

graph_png = graph.get_graph().draw_mermaid_png() 

with open("images/01-simple_state_graph.png", "wb") as f:
    f.write(graph_png)

initial_input = {'graph_state': 'Hi, I am Eranga'}
result = graph.invoke(initial_input)

print('-----Final State-----')
print(result)