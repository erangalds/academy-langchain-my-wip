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