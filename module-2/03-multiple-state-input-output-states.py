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